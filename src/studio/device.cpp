// Standalone explicitly armed duplex lab. The default operation only lists
// devices.
#define MA_NO_ENGINE
#define MA_NO_RESOURCE_MANAGER
#define MA_NO_NODE_GRAPH
#define MA_NO_DECODING
#define MA_NO_ENCODING
#define MA_NO_GENERATION
#define MINIAUDIO_IMPLEMENTATION
#include "miniaudio.h"
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <thread>

using Clock = std::chrono::steady_clock;
constexpr unsigned hz = 48000, period = 256, count = 600 * hz, slots = 512;
struct Packet {
  float data[period * 2];
  unsigned size, start;
  long long ns, duration;
};
struct Capture {
  std::array<Packet, slots> ring{};
  std::atomic<unsigned> write{0}, read{0}, dropped{0}, pos{0};
  bool monitor = false;
};
static_assert(std::atomic<unsigned>::is_always_lock_free);
static Capture cap;
static void callback(ma_device *, void *output, const void *input,
                     ma_uint32 n) {
  const auto begin = Clock::now();
  auto in = static_cast<const float *>(input);
  auto out = static_cast<float *>(output);
  unsigned frame = cap.pos.load();
  if (out)
    std::memset(out, 0, sizeof(float) * 2 * n);
  if (frame >= count)
    return;
  auto index = cap.write.load();
  if (!out || !in || n > period || !n || index - cap.read.load() >= slots) {
    cap.dropped++;
    cap.pos += n;
    return;
  }
  Packet &p = cap.ring[index % slots];
  p.ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
             begin.time_since_epoch())
             .count();
  p.start = frame;
  p.size = n;
  for (unsigned i = 0; i < n; i++) {
    const float marker = (frame + i) % hz == hz / 2 ? .0625f : 0.f;
    for (unsigned c = 0; c < 2; c++) {
      float sample = in[i * 2 + c];
      p.data[i * 2 + c] = sample;
      out[i * 2 + c] = cap.monitor ? sample * .2f : marker;
    }
  }
  p.duration =
      std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - begin)
          .count();
  cap.write++;
  cap.pos += n;
}
int main(int argc, char **argv) {
  ma_context ctx;
  ma_device_info *outputs = nullptr;
  ma_device_info *inputs = nullptr;
  ma_uint32 no = 0, ni = 0;
  if (ma_context_init(nullptr, 0, nullptr, &ctx) != MA_SUCCESS)
    return 2;
  if (ma_context_get_devices(&ctx, &outputs, &no, &inputs, &ni) != MA_SUCCESS)
    return 3;
  std::printf("backend %s\n", ma_get_backend_name(ctx.backend));
  for (unsigned i = 0; i < no; i++)
    std::printf("out %u %s\n", i, outputs[i].name);
  for (unsigned i = 0; i < ni; i++)
    std::printf("in %u %s\n", i, inputs[i].name);
  if (argc == 1) {
    ma_context_uninit(&ctx);
    return 0;
  }
  if (argc != 4 || (strcmp(argv[1], "monitor") && strcmp(argv[1], "loopback")))
    return 4;
  cap.monitor = !strcmp(argv[1], "monitor");
  ma_device_config config = ma_device_config_init(ma_device_type_duplex);
  const ma_device_id *out = nullptr, *in = nullptr;
  for (unsigned i = 0; i < no; i++)
    if (!strcmp(argv[2], outputs[i].name)) {
      if (out)
        return 5;
      out = &outputs[i].id;
    }
  for (unsigned i = 0; i < ni; i++)
    if (!strcmp(argv[3], inputs[i].name)) {
      if (in)
        return 5;
      in = &inputs[i].id;
    }
  if (!out || !in)
    return 5;
  config.playback.pDeviceID = out;
  config.capture.pDeviceID = in;
  config.playback.format = config.capture.format = ma_format_f32;
  config.playback.channels = config.capture.channels = 2;
  config.sampleRate = hz;
  config.periodSizeInFrames = period;
  config.dataCallback = callback;
  ma_device device;
  if (ma_device_init(&ctx, &config, &device) != MA_SUCCESS)
    return 6;
  std::printf("period %u capture %u rates %u %u\n",
              device.playback.internalPeriodSizeInFrames,
              device.capture.internalPeriodSizeInFrames,
              device.playback.internalSampleRate,
              device.capture.internalSampleRate);
  std::ofstream raw("take.raw", std::ios::binary), log("timing.csv");
  if (!raw || !log || ma_device_start(&device) != MA_SUCCESS)
    return 7;
  while (cap.pos.load() < count || cap.read.load() < cap.write.load()) {
    if (cap.read.load() == cap.write.load()) {
      std::this_thread::sleep_for(std::chrono::milliseconds(1));
      continue;
    }
    auto &p = cap.ring[cap.read.load() % slots];
    raw.write((char *)p.data, p.size * 2 * sizeof(float));
    log << p.start << "," << p.size << "," << p.ns << "," << p.duration << "\n";
    if (!raw || !log) {
      cap.dropped++;
      break;
    }
    cap.read++;
  }
  ma_device_uninit(&device);
  ma_context_uninit(&ctx);
  raw.close();
  log.close();
  std::printf("dropped %u\n", cap.dropped.load());
  return cap.dropped || !raw || !log ? 8 : 0;
}
