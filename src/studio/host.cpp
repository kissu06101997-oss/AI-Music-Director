// Exact test adapters only. The host has no command for arbitrary module paths.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#define EXPORT extern "C" __declspec(dllexport)
#else
#include <dlfcn.h>
#define EXPORT extern "C" __attribute__((visibility("default")))
#endif
#include "pluginterfaces/vst/ivstaudioprocessor.h"
#include "pluginterfaces/vst/ivstparameterchanges.h"
#ifdef __APPLE__
#include <AudioToolbox/AudioToolbox.h>
#endif
static void expect(bool v) {
  if (!v)
    std::exit(12);
}
static void fault(const std::string &mode) {
  if (mode == "crash")
    std::_Exit(77);
  if (mode == "hang")
    std::this_thread::sleep_for(std::chrono::seconds(25));
}
namespace testvst {
using namespace Steinberg;
using namespace Steinberg::Vst;
static const TUID cid =
    INLINE_UID(0x181D0149, 0x20F54649, 0xAB440423, 0x3A7512BC);
static const TUID procId =
    INLINE_UID(0x42043F99, 0xB7DA453C, 0xA569E79D, 0x9AAEC33D);
#define STATIC_OBJECT                                                          \
  tresult PLUGIN_API queryInterface(const TUID, void **ptr) override {         \
    *ptr = nullptr;                                                            \
    return kNoInterface;                                                       \
  }                                                                            \
  uint32 PLUGIN_API addRef() override { return 1; }                            \
  uint32 PLUGIN_API release() override { return 1; }
#ifdef FIXTURE
class Processor final : public IAudioProcessor {
public:
  STATIC_OBJECT
  tresult PLUGIN_API setBusArrangements(SpeakerArrangement *in, int32 n,
                                        SpeakerArrangement *out,
                                        int32 m) override {
    return n == 1 && m == 1 && *in == 3 && *out == 3 ? kResultOk : kResultFalse;
  }
  tresult PLUGIN_API getBusArrangement(BusDirection, int32,
                                       SpeakerArrangement &a) override {
    a = 3;
    return kResultOk;
  }
  tresult PLUGIN_API canProcessSampleSize(int32 n) override {
    return n == kSample32 ? kResultOk : kResultFalse;
  }
  uint32 PLUGIN_API getLatencySamples() override { return 0; }
  uint32 PLUGIN_API getTailSamples() override { return 0; }
  tresult PLUGIN_API setupProcessing(ProcessSetup &s) override {
    return (s.sampleRate == 44100 || s.sampleRate == 48000) &&
                   s.processMode == kOffline
               ? kResultOk
               : kResultFalse;
  }
  tresult PLUGIN_API setProcessing(TBool) override { return kResultOk; }
  tresult PLUGIN_API process(ProcessData &d) override {
    auto q = d.inputParameterChanges->getParameterData(0);
    int32 offset;
    double gain;
    if (q->getParameterId() != 42 || q->getPoint(0, offset, gain) != kResultOk)
      return kResultFalse;
    for (int c = 0; c < 2; c++)
      for (int j = 0; j < d.numSamples; j++)
        d.outputs[0].channelBuffers32[c][j] =
            d.inputs[0].channelBuffers32[c][j] *
            (j >= offset ? float(gain) : 1.f);
    return kResultOk;
  }
};
class Factory final : public IPluginFactory {
  Processor p;

public:
  STATIC_OBJECT
  tresult PLUGIN_API getFactoryInfo(PFactoryInfo *) override {
    return kNotImplemented;
  }
  int32 PLUGIN_API countClasses() override { return 1; }
  tresult PLUGIN_API getClassInfo(int32 i, PClassInfo *dst) override {
    if (i)
      return kInvalidArgument;
    *dst = PClassInfo(cid, 1, "Audio Module Class", "Studio gain test");
    return kResultOk;
  }
  tresult PLUGIN_API createInstance(FIDString id, FIDString iid,
                                    void **ptr) override {
    if (memcmp(id, cid, 16) || memcmp(iid, procId, 16))
      return kNoInterface;
    *ptr = static_cast<IAudioProcessor *>(&p);
    return kResultOk;
  }
};
EXPORT IPluginFactory *PLUGIN_API GetPluginFactory() {
  static Factory f;
  return &f;
}
#else
struct Automation final : IParameterChanges, IParamValueQueue {
  STATIC_OBJECT
  int32 PLUGIN_API getParameterCount() override { return 1; }
  IParamValueQueue *PLUGIN_API getParameterData(int32 index) override {
    return index ? nullptr : this;
  }
  IParamValueQueue *PLUGIN_API addParameterData(const ParamID &,
                                                int32 &) override {
    return nullptr;
  }
  ParamID PLUGIN_API getParameterId() override { return 42; }
  int32 PLUGIN_API getPointCount() override { return 1; }
  tresult PLUGIN_API getPoint(int32 i, int32 &at, ParamValue &value) override {
    at = 137;
    value = .5;
    return i ? kInvalidArgument : kResultOk;
  }
  tresult PLUGIN_API addPoint(int32, ParamValue, int32 &) override {
    return kNotImplemented;
  }
};
void process(void *fn, double rate, const std::string &mode, float *result) {
  auto factory = reinterpret_cast<IPluginFactory *(PLUGIN_API *)()>(fn)();
  PClassInfo info;
  expect(factory && factory->countClasses() == 1 &&
         factory->getClassInfo(0, &info) == kResultOk &&
         !memcmp(info.cid, cid, 16));
  if (mode == "scan")
    return;
  void *handle = nullptr;
  expect(factory->createInstance(info.cid, procId, &handle) == kResultOk);
  auto p = static_cast<IAudioProcessor *>(handle);
  SpeakerArrangement stereo = 3;
  ProcessSetup s{kOffline, kSample32, 256, rate};
  expect(p->setBusArrangements(&stereo, 1, &stereo, 1) == kResultOk &&
         p->canProcessSampleSize(kSample32) == kResultOk &&
         p->setupProcessing(s) == kResultOk && p->getLatencySamples() == 0 &&
         p->getTailSamples() == 0 && p->setProcessing(1) == kResultOk);
  float a[256], b[256], other[256]{};
  std::fill_n(a, 256, .25f);
  std::fill_n(b, 256, .125f);
  float *src[] = {a, b};
  float *dst[] = {result, other};
  AudioBusBuffers in, out;
  in.numChannels = out.numChannels = 2;
  in.channelBuffers32 = src;
  out.channelBuffers32 = dst;
  ProcessData d;
  Automation queue;
  d.processMode = kOffline;
  d.symbolicSampleSize = kSample32;
  d.numSamples = 256;
  d.numInputs = d.numOutputs = 1;
  d.inputs = &in;
  d.outputs = &out;
  d.inputParameterChanges = &queue;
  fault(mode);
  expect(p->process(d) == kResultOk && result[136] == .25f &&
         result[137] == .125f && other[137] == .0625f);
  p->setProcessing(0);
  p->release();
  factory->release();
}
#endif
} // namespace testvst
#ifdef __linux__
struct Descriptor {
  const char *uri;
  void *(*instantiate)(const Descriptor *, double, const char *,
                       const void *const *);
  void (*connect)(void *, unsigned, void *);
  void (*activate)(void *);
  void (*run)(void *, unsigned);
  void (*deactivate)(void *);
  void (*cleanup)(void *);
  const void *(*extension)(const char *);
};
#ifdef FIXTURE
struct Gain {
  float *ports[3];
};
EXPORT const Descriptor *lv2_descriptor(unsigned index) {
  static Descriptor d{"urn:studio:test:gain",
                      [](const Descriptor *, double, const char *,
                         const void *const *) -> void * { return new Gain{}; },
                      [](void *g, unsigned i, void *data) {
                        static_cast<Gain *>(g)->ports[i] =
                            static_cast<float *>(data);
                      },
                      nullptr,
                      [](void *g, unsigned n) {
                        auto p = static_cast<Gain *>(g)->ports;
                        for (unsigned i = 0; i < n; i++)
                          p[1][i] = p[0][i] * (*p[2]);
                      },
                      nullptr,
                      [](void *g) { delete static_cast<Gain *>(g); },
                      nullptr};
  return index ? nullptr : &d;
}
#else
void lv2(void *fn, double rate, const std::string &mode, float *result) {
  auto d = reinterpret_cast<const Descriptor *(*)(unsigned)>(fn)(0);
  expect(d && std::string(d->uri) == "urn:studio:test:gain");
  if (mode == "scan")
    return;
  const void *features[] = {nullptr};
  auto h = d->instantiate(d, rate, "./", features);
  float in[256], gain = 1;
  std::fill_n(in, 256, .25f);
  d->connect(h, 0, in);
  d->connect(h, 1, result);
  d->connect(h, 2, &gain);
  fault(mode);
  d->run(h, 256);
  expect(result[0] == .25f);
  gain = .5;
  d->run(h, 256);
  expect(result[255] == .125f);
  d->cleanup(h);
}
#endif
#endif
#if defined(__APPLE__) && !defined(FIXTURE)
OSStatus feed(void *, AudioUnitRenderActionFlags *, const AudioTimeStamp *,
              UInt32, UInt32 n, AudioBufferList *out) {
  for (UInt32 k = 0; k < out->mNumberBuffers; k++) {
    auto samples = (float *)out->mBuffers[k].mData;
    if (!samples)
      return -1;
    for (UInt32 i = 0; i < n; i++)
      samples[i] = i == 0 ? .25f : 0.f;
  }
  return noErr;
}
void au(double rate, const std::string &mode, float *result) {
  AudioComponentDescription desc{kAudioUnitType_Effect,
                                 kAudioUnitSubType_LowPassFilter,
                                 kAudioUnitManufacturer_Apple, 0, 0};
  auto component = AudioComponentFindNext(nullptr, &desc);
  expect(component);
  if (mode == "scan")
    return;
  AudioUnit unit;
  expect(AudioComponentInstanceNew(component, &unit) == noErr);
  AudioStreamBasicDescription format{rate,
                                     kAudioFormatLinearPCM,
                                     kAudioFormatFlagsNativeFloatPacked |
                                         kAudioFormatFlagIsNonInterleaved,
                                     4,
                                     1,
                                     4,
                                     1,
                                     32,
                                     0};
  for (auto scope : {kAudioUnitScope_Input, kAudioUnitScope_Output})
    expect(AudioUnitSetProperty(unit, kAudioUnitProperty_StreamFormat, scope, 0,
                                &format, sizeof(format)) == noErr);
  AURenderCallbackStruct cb{feed, nullptr};
  expect(AudioUnitSetProperty(unit, kAudioUnitProperty_SetRenderCallback,
                              kAudioUnitScope_Input, 0, &cb,
                              sizeof(cb)) == noErr);
  expect(AudioUnitInitialize(unit) == noErr);
  expect(AudioUnitSetParameter(unit, 0, kAudioUnitScope_Global, 0, 1000, 0) ==
         noErr);
  Float32 gain = 0;
  expect(AudioUnitGetParameter(unit, 0, kAudioUnitScope_Global, 0, &gain) ==
             noErr &&
         std::abs(gain - 1000) < 1);
  AudioTimeStamp ts{};
  ts.mFlags = kAudioTimeStampSampleTimeValid;
  AudioBufferList output{};
  output.mNumberBuffers = 1;
  output.mBuffers[0] = {1, 1024, result};
  AudioUnitRenderActionFlags flags = 0;
  fault(mode);
  expect(AudioUnitRender(unit, &flags, &ts, 0, 256, &output) == noErr);
  AudioUnitUninitialize(unit);
  AudioComponentInstanceDispose(unit);
}
#endif
#ifndef FIXTURE
int main(int argc, char **argv) {
  expect(argc == 4);
  std::string mode = argv[1], format = argv[2];
  int rate = std::atoi(argv[3]);
  expect(rate == 44100 || rate == 48000);
  float output[256]{};
#ifdef _WIN32
  auto module =
      LoadLibraryExW(L".\\fixture.dll", nullptr, LOAD_WITH_ALTERED_SEARCH_PATH);
  auto symbol = [&](const char *name) {
    return (void *)GetProcAddress(module, name);
  };
#else
  auto module = dlopen("./fixture.so", RTLD_NOW | RTLD_LOCAL);
  auto symbol = [&](const char *name) { return dlsym(module, name); };
#endif
  expect(module);
  if (format == "VST3") {
    expect(symbol("GetPluginFactory"));
    testvst::process(symbol("GetPluginFactory"), rate, mode, output);
  }
#ifdef __linux__
  else if (format == "LV2") {
    expect(symbol("lv2_descriptor"));
    lv2(symbol("lv2_descriptor"), rate, mode, output);
  }
#elif defined(__APPLE__)
  else if (format == "AU")
    au(rate, mode, output);
#endif
  else
    return 13;
  if (mode != "scan") {
    float peak = 0;
    for (float x : output) {
      expect(std::isfinite(x));
      peak = std::max(peak, std::abs(x));
    }
    expect(peak > 0 && peak < 1);
    auto fp = std::fopen("processed", "wb");
    expect(fp && std::fwrite(output, 4, 256, fp) == 256 &&
           std::fclose(fp) == 0);
  }
  return 0;
}
#endif
