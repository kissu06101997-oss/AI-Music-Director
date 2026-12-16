// Studio offline renderer. Only local numerical plans and prevalidated raw PCM.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numbers>
#include <stdexcept>
#include <thread>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>

#include <psapi.h>
#else
#include <sys/resource.h>
#endif
using namespace std;
constexpr int block = 256;
constexpr double tau = 2 * std::numbers::pi;
using Stereo = array<float, 2>;
static_assert(sizeof(Stereo) == 8 && endian::native == endian::little);

void require(bool ok) {
  if (!ok)
    throw runtime_error("invalid audio or exhausted storage");
}
int rate, frames;
struct Zone {
  vector<Stereo> data;
  void load(string name, int depth) {
    ifstream f(name, ios::binary | ios::ate);
    auto bytes = f.tellg();
    require(bytes > 0 && bytes % (2 * depth) == 0 && bytes < 128 * 1024 * 1024);
    f.seekg(0);
    vector<unsigned char> raw(static_cast<size_t>(bytes));
    require(bool(f.read((char *)raw.data(), bytes)));
    data.resize(raw.size() / (depth * 2));
    size_t j = 0;
    for (auto &frame : data)
      for (auto &x : frame) {
        uint32_t val = 0;
        for (int k = 0; k < depth; k++)
          val |= uint32_t(raw[j++]) << (8 * k);
        x = int32_t(val << (32 - 8 * depth)) / 2147483648.f;
      }
  }
  Stereo sample(double pos) const {
    auto i = size_t(pos);
    if (i + 1 >= data.size())
      return {};
    float frac = float(pos - i);
    Stereo result{};
    for (int k = 0; k < 2; k++)
      result[k] = data[i][k] + frac * (data[i + 1][k] - data[i][k]);
    return result;
  }
};
struct Point {
  int offset, control, value;
};
struct Voice {
  int start, stop, midi, velocity, action, zone, root, cents;
  vector<Point> points;
  double body1 = 0, body2 = 0;
  double phase = 0, position = 0, bayan = 0, low = 0, pressure = 0;
  uint32_t seed = 1;
  double control(int frame, int kind, double def) const {
    int last = 0;
    for (auto &p : points) {
      if (p.control != kind)
        continue;
      if (frame < p.offset)
        return def + (p.value - def) * double(frame - last) / (p.offset - last);
      def = p.value;
      last = p.offset;
    }
    return def;
  }
  Stereo tick(int frame, int model, const vector<Zone> &zones, double tuning,
              int drone, double color) {
    int at = frame - start;
    double t = double(at) / rate, release = double(max(0, frame - stop)) / rate;
    double bend = control(at, 0, 0) / 4096.;
    double freq = tuning * exp2((midi - 69 + cents * .01 + bend) / 12.);
    double gain = velocity / 100. * control(at, 1, 127) / 127.;
    double env = exp(-release * (model == 2 ? 10. : model == 3 ? 8. : 18.));
    // The soft D cello zone is markedly quieter than the A zone.
    if (model == 1 && root == 50 && action == 0)
      gain *= 1.85;
    if (action == 1)
      env *= (model == 1 ? .22 : 1.) * (1 + .65 * exp(-5 * t));
    double y = 0;
    phase += tau * freq / rate;
    if (model == 1) {
      auto data = zones[zone].sample(position);
      position +=
          44100. / rate * exp2((midi - root + cents * .01 + bend) / 12.);
      double fade =
          clamp((double(zones[zone].data.size()) - position) / 2205., 0., 1.);
      for (auto &x : data)
        x *= float(env * gain * fade * min(1., t * 300.));
      return data;
    }
    if (model == 2) {
      // Band-limited two-register oscillator through a continuously modulated
      // lowpass.
      double wave = sin(phase) + .37 * sin(phase * 2) + .21 * sin(phase * 3) +
                    .14 * sin(phase * 4);
      double cutoff = 200 + color * 24 * control(at, 2, 48);
      low += (1 - exp(-tau * cutoff / rate)) * (wave - low);
      y = low * (1 - exp(-155 * t)) * (.72 + .28 * exp(-8 * t));
    } else if (model == 3) {
      // Loaded treble membrane. Distinct rim / open modes and left-hand bass
      // pressure.
      // Action ids follow the locked stroke map in render.py.
      bool rim = action == 2 || action == 4;
      bool center = action == 6;
      bool closed = action == 7 || action == 8;
      bool left = action == 2 || action == 3 || action == 9 || action == 10;
      double energy = velocity / 127.;
      double decay = closed   ? (action == 8 ? 54. : 36.)
                     : rim    ? 12.
                     : center ? 3.6
                              : 5.;
      seed = 1664525u * seed + 1013904223u;
      double noise = int32_t(seed) / 2147483648.;
      double attack = noise * (.14 + .44 * energy) *
                      (closed || action == 10 ? 1.4 : 1.) * exp(-190 * t);
      double treble = action >= 9
                          ? 0
                          : ((center ? .91
                              : rim  ? .22
                                     : .62) *
                                 sin(phase) +
                             (center ? .23 : .55) * sin(phase * 2.008) +
                             (rim ? .46 : .17) * (.5 + energy) *
                                 sin(phase * 3.019) * exp(-3 * t) +
                             .21 * energy * sin(phase * 4.13) * exp(-20 * t)) *
                                exp(-decay * t);
      pressure = (action == 3 ? .24 : .10) * (1 - exp(-15 * t)) * exp(-3 * t) +
                 control(at, 2, 0) * .003;
      bayan += tau * freq * .36 * (1 + pressure + .22 * exp(-50 * t)) / rate;
      double bass = left ? (sin(bayan) + .34 * sin(2.12 * bayan)) *
                               exp(-(action == 10 ? 46. : 3.4) * t)
                         : 0;
      // Faster attenuation of the strike than of the hand-loaded bass modes.
      double rasp = noise * .018 * energy * exp(-42 * t);
      y = attack + rasp + treble + .9 * bass;
    } else if (model == 4) {
      // Plucked modes, dispersive decay and asymmetric bridge contact. Drone
      // coupling.
      // The pluck excites a triangular displacement. Strong strokes excite
      // more high modes. Stiffness splits the upper partials from exact
      // multiples.
      double energy = velocity / 127.;
      double stringMotion = 0;
      for (int h = 1; h <= 16 && h * freq < rate * .44; h++) {
        double drive = sin(.64 * h) / h;
        double decay = 1.0 + (.078 - .052 * energy) * h * h;
        stringMotion += drive * sin(phase * h * sqrt(1 + .000035 * h * h)) *
                        exp(-decay * t);
      }
      double contact = max(0., stringMotion - .22 + .13 * energy);
      double bridge =
          stringMotion + color * (.25 + .65 * energy) * contact * contact;
      // Damped soundboard response, provisional body frequency and loss.
      double pole = exp(-65. / rate), angle = tau * 315. / rate;
      double next = 2 * pole * cos(angle) * body1 - pole * pole * body2 +
                    (1 - pole) * sin(angle) * bridge;
      body2 = body1;
      body1 = next;
      double sympathetic = tau * tuning * exp2((drone - 69) / 12.) * t;
      y = bridge + .52 * next +
          .09 * sin(sympathetic) * (1 - exp(-17 * t)) * exp(-2.4 * t);
    } else
      throw runtime_error("unknown model");
    float v = float(y * gain * env);
    return {v, v};
  }
};
struct Print {
  ofstream raw{"audio.raw", ios::binary};
  ofstream events{"ack"};
  double peak = 0, squares = 0, lastPeak = 0;
  vector<double> times;
  void write(float (&buffer)[2][block], int n, int origin) {
    Stereo out[block];
    for (int i = 0; i < n; ++i)
      for (int k = 0; k < 2; k++) {
        float x = buffer[k][i];
        require(isfinite(x) && abs(x) < 1);
        out[i][k] = x;
        peak = max(peak, abs(double(x)));
        squares += double(x) * x;
        if (origin + i >= frames - rate * 2)
          lastPeak = max(lastPeak, abs(double(x)));
      }
    require(bool(raw.write((char *)out, n * sizeof(Stereo))));
  }
  void finish() {
    raw.close();
    events.close();
    require(bool(raw) && bool(events));
    sort(times.begin(), times.end());
    long long ram = 0, read = 0;
#ifdef _WIN32
    PROCESS_MEMORY_COUNTERS m{};
    IO_COUNTERS io{};
    // MSVC clock() measures wall time. Account for both CPU modes in 100 ns ticks.
    FILETIME creation{}, exitTime{}, kernel{}, user{};
    require(GetProcessTimes(GetCurrentProcess(), &creation, &exitTime, &kernel, &user));
    auto ticks = [](FILETIME t) {
      return (static_cast<unsigned long long>(t.dwHighDateTime) << 32) | t.dwLowDateTime;
    };
    double cpuMs = (ticks(kernel) + ticks(user)) / 10000.;
    if (GetProcessMemoryInfo(GetCurrentProcess(), &m, sizeof(m)))
      ram = m.PeakWorkingSetSize / 1024;
    if (GetProcessIoCounters(GetCurrentProcess(), &io))
      read = io.ReadTransferCount;
#else
    rusage r{};
    getrusage(RUSAGE_SELF, &r);
    ram = r.ru_maxrss;
#ifdef __APPLE__
    ram /= 1024;
#endif
    read = r.ru_inblock * 512;
    double cpuMs = 1000. * clock() / CLOCKS_PER_SEC;
#endif
    ofstream report("stats");
    report << setprecision(12) << peak << " " << sqrt(squares / (2. * frames))
           << " " << lastPeak << " " << times[times.size() * 99 / 100] << " "
           << times.back() << " " << ram << " " << read << " "
           << cpuMs;
    report.close();
    require(bool(report));
  }
};
int main() {
  try {
    ifstream f("plan");
    int version, model, nz, nv, drone;
    double gain, pan, tuning, color;
    require(bool(f >> version >> rate >> frames >> model >> gain >> pan >>
                 tuning >> drone >> color >> nz >> nv));
    require(version == 1 && (rate == 44100 || rate == 48000) && frames > 0 &&
            frames <= rate * 630 && nz >= 0 && nz <= 16 && nv >= 0 &&
            nv <= 100000 && abs(pan) <= 1);
    vector<Zone> zones(nz);
    for (int i = 0; i < nz; i++) {
      int depth;
      require(bool(f >> depth) && (depth == 2 || depth == 3));
      zones[i].load("zone" + to_string(i), depth);
    }
    vector<Voice> voices(nv);
    for (auto &v : voices) {
      int np;
      require(bool(f >> v.start >> v.stop >> v.midi >> v.velocity >> v.action >>
                   v.zone >> v.root >> v.cents >> np));
      require(v.start >= 0 && v.start < v.stop && v.stop <= frames && np >= 0 &&
              np <= 4096 && (model != 1 || (v.zone >= 0 && v.zone < nz)));
      v.seed = uint32_t(v.start) + 1;
      v.points.resize(np);
      for (auto &pt : v.points)
        require(bool(f >> pt.offset >> pt.control >> pt.value) &&
                pt.offset >= 0 && pt.offset <= v.stop - v.start);
    }
    vector<ifstream> inputs;
    vector<int> delay;
    if (model == 5) {
      int count;
      require(bool(f >> count) && count >= 1 && count <= 64);
      for (int i = 0; i < count; i++) {
        int skip;
        require(bool(f >> skip) && skip >= 0 && skip <= rate * 10);
        inputs.emplace_back("in" + to_string(i), ios::binary);
        inputs.back().seekg(8LL * skip);
        delay.push_back(skip);
      }
    }
    if (model == 0) {
      zones.resize(1);
      zones[0].load("piano.raw", 2);
      if (zones[0].data.size() > size_t(frames)) {
        for (size_t j = frames; j < zones[0].data.size(); j++)
          for (float x : zones[0].data[j])
            require(abs(x) <= .00003163f);
      }
    }
    Print print;
    using Clock = chrono::steady_clock;
    for (int origin = 0; origin < frames; origin += block) {
      auto before = Clock::now();
      float output[2][block]{};
      int n = min(block, frames - origin);
      if (model == 5) {
        double sum[2][block]{};
        for (auto &input : inputs) {
          Stereo data[block];
          require(bool(input.read((char *)data, n * 8)));
          for (int j = 0; j < n; j++)
            for (int k = 0; k < 2; k++)
              sum[k][j] += data[j][k];
        }
        for (int j = 0; j < n; j++)
          for (int k = 0; k < 2; k++)
            output[k][j] = float(sum[k][j]);
      } else if (model == 0) {
        for (int j = 0; j < n && origin + j < int(zones[0].data.size()); j++)
          for (int k = 0; k < 2; k++)
            output[k][j] = zones[0].data[origin + j][k];
      } else {
        for (int idx = 0; idx < nv; idx++) {
          auto &v = voices[idx];
          if (v.start >= origin + n || v.stop + rate * 2 <= origin)
            continue;
          for (int frame = max(origin, v.start);
               frame < min(origin + n, v.stop + rate * 2); frame++) {
            auto data = v.tick(frame, model, zones, tuning, drone, color);
            for (int k = 0; k < 2; k++)
              output[k][frame - origin] += data[k];
            if (frame == v.start)
              print.events << frame << " " << idx << " -1\n";
            if (frame <= v.stop)
              for (int j = 0; j < int(v.points.size()); j++)
                if (frame == v.start + v.points[j].offset)
                  print.events << frame << " " << idx << " " << j << "\n";
            if (frame == v.stop)
              print.events << frame << " " << idx << " -2\n";
          }
        }
      }
      for (int k = 0; k < 2; k++)
        for (int j = 0; j < n; j++)
          output[k][j] *= float(gain * sqrt(1 + (k ? pan : -pan)));
      print.times.push_back(
          chrono::duration<double, milli>(Clock::now() - before).count());
      print.write(output, n, origin);
    }
    print.finish();
    return 0;
  } catch (const exception &e) {
    cerr << e.what();
    return 2;
  }
}
