// Opt-in WASAPI loopback of this process only. No microphone or system capture.
#define NOMINMAX
#include <windows.h>

#include <algorithm>
#include <audioclient.h>
#include <audioclientactivationparams.h>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <mmdeviceapi.h>
#include <vector>
#include <wrl.h>
using namespace Microsoft::WRL;
#define OK(x)                                                                  \
  do {                                                                         \
    HRESULT hr_ = (x);                                                         \
    if (FAILED(hr_)) {                                                         \
      fprintf(stderr, "line %d HRESULT %08lx\n", __LINE__, hr_);               \
      return 2;                                                                \
    }                                                                          \
  } while (false)
struct Activation final
    : RuntimeClass<RuntimeClassFlags<ClassicCom>,
                   IActivateAudioInterfaceCompletionHandler, FtmBase> {
  HANDLE done = CreateEvent(nullptr, FALSE, FALSE, nullptr);
  ComPtr<IUnknown> result;
  HRESULT status = E_FAIL;
  ~Activation() { CloseHandle(done); }
  HRESULT STDMETHODCALLTYPE
  ActivateCompleted(IActivateAudioInterfaceAsyncOperation *op) override {
    HRESULT h = op->GetActivateResult(&status, &result);
    if (FAILED(h))
      status = h;
    SetEvent(done);
    return S_OK;
  }
};
constexpr unsigned hz = 48000;
float signalAt(unsigned i) {
  unsigned v = i + 1640531513u;
  v ^= v >> 16;
  v *= 0x7feb352du;
  v ^= v >> 15;
  v *= 0x846ca68bu;
  v ^= v >> 16;
  return (v & 1 ? 1.f : -1.f) * 0.00000762939453125f;
}
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  int seconds = atoi(argv[1]);
  if (seconds != 600 && seconds != 5)
    return 1;
  OK(CoInitializeEx(nullptr, COINIT_MULTITHREADED));
  ComPtr<IMMDeviceEnumerator> en;
  ComPtr<IMMDevice> dev;
  ComPtr<IAudioClient> out, in;
  OK(CoCreateInstance(__uuidof(MMDeviceEnumerator), nullptr, CLSCTX_ALL,
                      IID_PPV_ARGS(&en)));
  OK(en->GetDefaultAudioEndpoint(eRender, eConsole, &dev));
  OK(dev->Activate(__uuidof(IAudioClient), CLSCTX_ALL, nullptr, &out));
  AUDIOCLIENT_ACTIVATION_PARAMS config{};
  config.ActivationType = AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK;
  config.ProcessLoopbackParams.TargetProcessId = GetCurrentProcessId();
  config.ProcessLoopbackParams.ProcessLoopbackMode =
      PROCESS_LOOPBACK_MODE_INCLUDE_TARGET_PROCESS_TREE;
  PROPVARIANT params{};
  params.vt = VT_BLOB;
  params.blob.cbSize = sizeof(config);
  params.blob.pBlobData = (BYTE *)&config;
  auto cb = Make<Activation>();
  ComPtr<IActivateAudioInterfaceAsyncOperation> op;
  OK(ActivateAudioInterfaceAsync(VIRTUAL_AUDIO_DEVICE_PROCESS_LOOPBACK,
                                 __uuidof(IAudioClient), &params, cb.Get(),
                                 &op));
  if (WaitForSingleObject(cb->done, 5000) != WAIT_OBJECT_0)
    return 3;
  OK(cb->status);
  OK(cb->result.As(&in));
  WAVEFORMATEX fmt{WAVE_FORMAT_IEEE_FLOAT, 2, hz, hz * 8, 8, 32, 0};
  WAVEFORMATEX *mix = nullptr;
  OK(out->GetMixFormat(&mix));
  printf("endpoint %lu Hz %u channels\n", mix->nSamplesPerSec, mix->nChannels);
  CoTaskMemFree(mix);
  OK(out->Initialize(AUDCLNT_SHAREMODE_SHARED,
                     AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM |
                         AUDCLNT_STREAMFLAGS_SRC_DEFAULT_QUALITY,
                     2000000, 0, &fmt, nullptr));
  OK(in->Initialize(AUDCLNT_SHAREMODE_SHARED, AUDCLNT_STREAMFLAGS_LOOPBACK,
                    2000000, 0, &fmt, nullptr));
  ComPtr<IAudioRenderClient> writer;
  ComPtr<IAudioCaptureClient> reader;
  OK(out->GetService(IID_PPV_ARGS(&writer)));
  OK(in->GetService(IID_PPV_ARGS(&reader)));
  UINT32 size;
  OK(out->GetBufferSize(&size));
  REFERENCE_TIME period;
  OK(out->GetDevicePeriod(&period, nullptr));
  unsigned total = seconds * hz, limit = total + hz * 3, used = 0, written = 0,
           empty = 0;
  std::vector<float> take(limit * 2);
  struct Packet {
    unsigned offset, n, flags;
    UINT64 pos, qpc;
  };
  std::vector<Packet> packets;
  packets.reserve(200000);
  OK(in->Start());
  auto begin = GetTickCount64();
  while (used < total + hz * 2) {
    if (GetTickCount64() - begin > 1000ULL * (seconds + 8))
      return 4;
    UINT32 fill;
    OK(out->GetCurrentPadding(&fill));
    if (!fill && written)
      empty++;
    if (fill < size) {
      UINT32 n = size - fill;
      BYTE *buffer;
      OK(writer->GetBuffer(n, &buffer));
      for (unsigned i = 0; i < n; i++, written++) {
        for (unsigned c = 0; c < 2; c++)
          ((float *)buffer)[2 * i + c] = signalAt(written * 2 + c);
      }
      OK(writer->ReleaseBuffer(n, 0));
      if (written == n)
        OK(out->Start());
    }
    for (;;) {
      UINT32 n;
      OK(reader->GetNextPacketSize(&n));
      if (!n)
        break;
      BYTE *data;
      DWORD flags;
      UINT64 pos, qpc;
      OK(reader->GetBuffer(&data, &n, &flags, &pos, &qpc));
      if (used + n > limit || packets.size() >= 200000)
        return 5;
      if (!(flags & AUDCLNT_BUFFERFLAGS_SILENT))
        memcpy(take.data() + used * 2, data, n * 8);
      packets.push_back({used, n, flags, pos, qpc});
      used += n;
      OK(reader->ReleaseBuffer(n));
    }
    Sleep(2);
  }
  OK(out->Stop());
  OK(in->Stop());
  auto log = fopen("packets.csv", "wb");
  auto raw = fopen("capture.f32", "wb");
  if (!log || !raw)
    return 6;
  for (auto &p : packets)
    fprintf(log, "%u,%u,%u,%llu,%llu\n", p.offset, p.n, p.flags, p.pos, p.qpc);
  if (fclose(log) || fwrite(take.data(), 8, used, raw) != used || fclose(raw))
    return 7;
  // Calibrate using a 256-frame signature, then verify each sample.
  int lag = 0, best = -1;
  for (int d = -24000; d <= 24000; d++) {
    int score = 0;
    for (unsigned i = hz / 2; i < hz / 2 + 256; i++)
      score += take[2 * (i + d)] * signalAt(2 * i) > 0;
    if (score > best) {
      best = score;
      lag = d;
    }
  }
  unsigned bad[2]{}, invalid = 0, gaps = 0, errors = 0, silent = 0,
                     positionGaps = 0;
  double peak = 0;
  auto start = hz + lag;
  for (unsigned j = 0; j < total * 2; j++) {
    float x = take[2 * start + j];
    if (!std::isfinite(x) || std::abs(x) >= 1)
      invalid++;
    peak = std::max(peak, std::abs(double(x)));
    if (!(x * signalAt(2 * hz + j) > 0))
      bad[j % 2]++;
  }
  Packet first{}, last{};
  for (auto &p : packets)
    if (p.offset + p.n > start && p.offset < start + total) {
      if (!first.n)
        first = p;
      // Process loopback exposes a zero position. Verify continuity using QPC
      // and the full signal.
      if (last.n &&
          ((p.pos && last.pos && p.pos != last.pos + last.n) ||
           std::abs(double(p.qpc - last.qpc) - last.n * 1e7 / hz) > 1e7 / hz))
        positionGaps++;
      last = p;
      if (p.flags & 1)
        gaps++;
      if (p.flags & 2)
        silent++;
      if (p.flags & 4)
        errors++;
    }
  double measured =
      (last.offset - first.offset) * 1e7 / double(last.qpc - first.qpc);
  printf("frames %u lag %d calibration %d wrongLR %u %u invalid %u peak %.10g "
         "discontinuity %u silent %u timestampErrors %u positionGaps %u empty "
         "%u rate %.8f buffer %u period100ns %lld\n",
         total, lag, best, bad[0], bad[1], invalid, peak, gaps, silent, errors,
         positionGaps, empty, measured, size, period);
  return bad[0] || bad[1] || invalid || gaps || silent || errors ||
                 positionGaps || empty
             ? 8
             : 0;
}
