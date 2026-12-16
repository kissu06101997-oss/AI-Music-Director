// Fixed lab hosts. No third-party paths or dynamic project-provided
// identifiers.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#else
#include <dlfcn.h>
#endif
#include "pluginterfaces/base/ibstream.h"
#include "pluginterfaces/vst/ivstaudioprocessor.h"
#include "pluginterfaces/vst/ivstevents.h"
#include "pluginterfaces/vst/ivstparameterchanges.h"
#include "src/clap/entry.h"
#include "src/clap/ext/params.h"
#include "src/clap/ext/state.h"
#include "src/clap/plugin-factory.h"
#ifdef __linux__
#include "src/lv2/atom.h"
#include "src/lv2/buf-size.h"
#include "src/lv2/lv2.h"
#include "src/lv2/midi.h"
#include "src/lv2/options.h"
#include "src/lv2/urid.h"
#endif
#ifdef __APPLE__
#include <AudioToolbox/AudioToolbox.h>
#endif
#define checkLab(x)                                                            \
  do {                                                                         \
    if (!(x)) {                                                                \
      fprintf(stderr, "probe line %d\n", __LINE__);                            \
      exit(12);                                                                \
    }                                                                          \
  } while (false)
using Byte = unsigned char;
std::string mode, format;
int rate, block;
std::vector<float> samples;
void stateFile(void *ptr, size_t size) {
  auto f = fopen("preset", "wb");
  checkLab(f && fwrite(ptr, 1, size, f) == size && fclose(f) == 0);
}
std::vector<Byte> readState() {
  auto f = fopen("preset", "rb");
  checkLab(f);
  std::vector<Byte> b(65537);
  b.resize(fread(b.data(), 1, b.size(), f));
  fclose(f);
  checkLab(!b.empty() && b.size() <= 65536);
  return b;
}
// One second of MIDI with controls separated in time for independent ablation.
struct Message {
  int op = 0, a = 0, b = 0;
  double value = 0;
};
Message message(int frame) {
  auto at = [](int part) { return (rate * part / 8 / block) * block; };
  if (frame == 0 && mode != "restore")
    return {1, 0, 0, .70};
  if (frame == block)
    return {144, 69, 94};
  if (frame == at(1) && mode != "mono")
    return {144, 76, 74};
  if (frame == at(2) && mode != "straight")
    return {224, 0, 96};
  if (frame == at(3) && mode != "full")
    return {176, 11, 50};
  if (frame == at(4) && mode != "static")
    return {1, 0, 0, .07};
  if (frame == at(5))
    return {128, 69, 0};
  if (frame == at(6))
    return {128, 76, 0};
  return {};
}
template <typename Draw, typename Save> void play(Draw draw, Save save) {
  if (mode == "crash")
    std::_Exit(77);
  if (mode == "hang")
    std::this_thread::sleep_for(std::chrono::seconds(25));
  for (int pos = 0; pos < rate * (format == "AU" ? 8 : 2); pos += block) {
    draw(message(pos), samples.data() + pos, pos);
    if (pos == 0 && mode == "print")
      save();
  }
}
namespace vst {
using namespace Steinberg;
using namespace Steinberg::Vst;
#define STATIC_REF                                                             \
  tresult PLUGIN_API queryInterface(const TUID, void **x) override {           \
    *x = nullptr;                                                              \
    return kNoInterface;                                                       \
  }                                                                            \
  uint32 PLUGIN_API addRef() override { return 1; }                            \
  uint32 PLUGIN_API release() override { return 1; }
struct Stream final : IBStream {
  STATIC_REF
  std::vector<Byte> data;
  int64 cursor = 0;
  tresult PLUGIN_API read(void *b, int32 n, int32 *actual) override {
    int32 size = std::min<int32>(n, int32(data.size() - cursor));
    if (size)
      memcpy(b, data.data() + cursor, size);
    cursor += size;
    if (actual)
      *actual = size;
    return size ? kResultOk : kResultFalse;
  }
  tresult PLUGIN_API write(void *b, int32 n, int32 *actual) override {
    checkLab(n >= 0 && cursor + n <= 65536);
    data.resize(std::max(data.size(), size_t(cursor + n)));
    memcpy(data.data() + cursor, b, n);
    cursor += n;
    if (actual)
      *actual = n;
    return kResultOk;
  }
  tresult PLUGIN_API seek(int64 p, int32 origin, int64 *actual) override {
    auto next = p + (origin == 0   ? 0
                     : origin == 1 ? cursor
                                   : int64(data.size()));
    if (next < 0 || next > int64(data.size()))
      return kInvalidArgument;
    cursor = next;
    if (actual)
      *actual = cursor;
    return kResultOk;
  }
  tresult PLUGIN_API tell(int64 *p) override {
    *p = cursor;
    return kResultOk;
  }
};
struct Messages final : IEventList, IParameterChanges, IParamValueQueue {
  STATIC_REF
  Message m;
  int32 PLUGIN_API getEventCount() override {
    return m.op == 144 || m.op == 128;
  }
  tresult PLUGIN_API getEvent(int32, Event &e) override {
    e = {};
    e.type = m.op == 144 ? Event::kNoteOnEvent : Event::kNoteOffEvent;
    if (m.op == 144) {
      e.noteOn.pitch = m.a;
      e.noteOn.velocity = m.b / 127.f;
      e.noteOn.noteId = m.a;
    } else {
      e.noteOff.pitch = m.a;
      e.noteOff.noteId = m.a;
    }
    return kResultOk;
  }
  tresult PLUGIN_API addEvent(Event &) override { return kNotImplemented; }
  int32 PLUGIN_API getParameterCount() override {
    return m.op == 1 || m.op == 224 || m.op == 176;
  }
  IParamValueQueue *PLUGIN_API getParameterData(int32) override { return this; }
  IParamValueQueue *PLUGIN_API addParameterData(const ParamID &,
                                                int32 &) override {
    return nullptr;
  }
  ParamID PLUGIN_API getParameterId() override {
    return m.op == 1 ? 2080 : m.op == 224 ? 129 : 11;
  }
  int32 PLUGIN_API getPointCount() override { return 1; }
  tresult PLUGIN_API getPoint(int32, int32 &offset, ParamValue &v) override {
    offset = 0;
    v = m.op == 1 ? m.value : m.op == 224 ? .75 : m.b / 127.;
    return kResultOk;
  }
  tresult PLUGIN_API addPoint(int32, ParamValue, int32 &) override {
    return kNotImplemented;
  }
};
void run(void *entry) {
  checkLab(entry);
  auto f = reinterpret_cast<IPluginFactory *(PLUGIN_API *)()>(entry)();
  PClassInfo info;
  checkLab(f && f->getClassInfo(0, &info) == kResultOk &&
           !strcmp(info.name, "Courtyard Keys"));
  for (auto x : info.cid)
    printf("%02x", unsigned(Byte(x)));
  puts("");
  if (mode == "scan")
    return;
  const TUID cid = INLINE_UID(0xE831FF31, 0xF2D54301, 0x928EBBEE, 0x25697802);
  const TUID iid = INLINE_UID(0x42043F99, 0xB7DA453C, 0xA569E79D, 0x9AAEC33D);
  IComponent *c = nullptr;
  IAudioProcessor *p = nullptr;
  checkLab(f->createInstance(info.cid, cid, (void **)&c) == kResultOk);
  checkLab(c->initialize(nullptr) == kResultOk);
  checkLab(c->queryInterface(iid, (void **)&p) == kResultOk);
  checkLab(c->getBusCount(kEvent, kInput) > 0);
  c->activateBus(kAudio, kOutput, 0, true);
  c->activateBus(kEvent, kInput, 0, true);
  ProcessSetup setup{kOffline, kSample32, block, double(rate)};
  checkLab(p->setupProcessing(setup) == kResultOk);
  Stream state;
  if (mode == "restore") {
    state.data = readState();
    checkLab(c->setState(&state) == kResultOk);
  }
  checkLab(c->setActive(true) == kResultOk);
  p->setProcessing(true);
  Messages messages;
  play(
      [&](Message m, float *out, int) {
        ProcessData d;
        AudioBusBuffers bus;
        bus.numChannels = 1;
        bus.channelBuffers32 = &out;
        d.outputs = &bus;
        d.numOutputs = 1;
        d.numSamples = block;
        d.processMode = kOffline;
        d.symbolicSampleSize = kSample32;
        messages.m = m;
        d.inputEvents = &messages;
        d.inputParameterChanges = &messages;
        Messages sink;
        d.outputParameterChanges = &sink;
        checkLab(p->process(d) == kResultOk);
      },
      [&] {
        checkLab(c->getState(&state) == kResultOk);
        stateFile(state.data.data(), state.data.size());
      });
  p->setProcessing(false);
  c->setActive(false);
  p->release();
  c->terminate();
  c->release();
  f->release();
}
} // namespace vst
void clapRun(void *entry) {
  auto e = (const clap_plugin_entry_t *)entry;
  checkLab(e && e->init("instrument.clap"));
  auto f =
      (const clap_plugin_factory_t *)e->get_factory(CLAP_PLUGIN_FACTORY_ID);
  auto desc = f->get_plugin_descriptor(f, 0);
  checkLab(!strcmp(desc->id, "studio.courtyard.keys"));
  puts(desc->id);
  if (mode == "scan")
    return;
  auto nop = [](const clap_host_t *) {};
  clap_host_t h{
      CLAP_VERSION,
      nullptr,
      "Studio",
      "Lab",
      "https://localhost",
      "1",
      [](const clap_host_t *, const char *) -> const void * { return nullptr; },
      nop,
      nop,
      nop};
  auto p = f->create_plugin(f, &h, desc->id);
  checkLab(p && p->init(p));
  auto ext = (const clap_plugin_state_t *)p->get_extension(p, CLAP_EXT_STATE);
  checkLab(ext);
  vst::Stream s;
  if (mode == "restore") {
    s.data = readState();
    clap_istream_t input{
        &s, [](const clap_istream_t *i, void *data, uint64_t n) -> int64_t {
          int32_t r;
          ((vst::Stream *)i->ctx)->read(data, int32_t(n), &r);
          return r;
        }};
    checkLab(ext->load(p, &input));
  }
  checkLab(p->activate(p, rate, block, block) && p->start_processing(p));
  play(
      [&](Message m, float *out, int pos) {
        clap_event_midi_t midi{{sizeof(midi), 0, 0, CLAP_EVENT_MIDI, 0},
                               0,
                               {Byte(m.op), Byte(m.a), Byte(m.b)}};
        clap_event_param_value_t param{};
        param.header = {sizeof(param), 0, 0, CLAP_EVENT_PARAM_VALUE, 0};
        param.note_id = param.port_index = param.channel = param.key = -1;
        param.value = m.value;
        clap_input_events_t events{
            m.op == 1 ? (void *)&param
            : m.op    ? (void *)&midi
                      : nullptr,
            [](const clap_input_events_t *x) -> uint32_t {
              return x->ctx ? 1 : 0;
            },
            [](const clap_input_events_t *x,
               uint32_t) -> const clap_event_header_t * {
              return (clap_event_header_t *)x->ctx;
            }};
        clap_output_events_t sink{
            nullptr, [](const clap_output_events_t *,
                        const clap_event_header_t *) { return true; }};
        clap_audio_buffer_t audio{};
        audio.data32 = &out;
        audio.channel_count = 1;
        clap_process_t d{};
        d.steady_time = pos;
        d.audio_outputs = &audio;
        d.audio_outputs_count = 1;
        d.frames_count = block;
        d.in_events = &events;
        d.out_events = &sink;
        checkLab(p->process(p, &d) != CLAP_PROCESS_ERROR);
      },
      [&] {
        clap_ostream_t stream{&s,
                              [](const clap_ostream_t *i, const void *data,
                                 uint64_t n) -> int64_t {
                                int32_t r;
                                ((vst::Stream *)i->ctx)
                                    ->write(const_cast<void *>(data),
                                            int32_t(n), &r);
                                return r;
                              }};
        checkLab(ext->save(p, &stream));
        stateFile(s.data.data(), s.data.size());
      });
  p->stop_processing(p);
  p->deactivate(p);
  p->destroy(p);
  e->deinit();
}
#ifdef __linux__
#include <map>
void lv2Run(void *entry) {
  auto d = reinterpret_cast<const LV2_Descriptor *(*)(uint32_t)>(entry)(0);
  checkLab(d && !strcmp(d->URI, "urn:studio:courtyard:keys"));
  puts(d->URI);
  if (mode == "scan")
    return;
  LV2_URID_Map map{nullptr,
                   [](LV2_URID_Map_Handle, const char *uri) -> LV2_URID {
                     static std::map<std::string, unsigned> names;
                     return names.emplace(uri, names.size() + 1).first->second;
                   }};
  LV2_Options_Option options[2]{};
  options[0].key = map.map(nullptr, LV2_BUF_SIZE__nominalBlockLength);
  options[0].size = 4;
  options[0].type = map.map(nullptr, LV2_ATOM__Int);
  options[0].value = &block;
  LV2_Feature opt{LV2_OPTIONS__options, options}, urids{LV2_URID__map, &map};
  const LV2_Feature *fs[] = {&opt, &urids, nullptr};
  auto h = d->instantiate(d, rate, "./", fs);
  checkLab(h);
  struct Sequence {
    LV2_Atom_Sequence seq;
    LV2_Atom_Event msg;
    Byte bytes[8];
  } seq{};
  seq.seq.atom.type = map.map(nullptr, LV2_ATOM__Sequence);
  seq.msg.body.type = map.map(nullptr, LV2_MIDI__MidiEvent);
  seq.msg.body.size = 3;
  float value = .25f;
  if (mode == "restore") {
    auto b = readState();
    checkLab(b.size() == 4);
    memcpy(&value, b.data(), 4);
  }
  d->connect_port(h, 0, samples.data());
  d->connect_port(h, 1, &seq);
  d->connect_port(h, 2, &value);
  if (d->activate)
    d->activate(h);
  play(
      [&](Message m, float *dst, int) {
        seq.seq.atom.size = sizeof(seq.seq.body);
        if (m.op == 1)
          value = m.value;
        else if (m.op) {
          seq.bytes[0] = m.op;
          seq.bytes[1] = m.a;
          seq.bytes[2] = m.b;
          seq.seq.atom.size += sizeof(seq.msg) + 8;
        }
        d->connect_port(h, 0, dst);
        d->run(h, block);
      },
      [&] { stateFile(&value, 4); });
  if (d->deactivate)
    d->deactivate(h);
  d->cleanup(h);
}
#endif
#ifdef __APPLE__
void apple() {
  AudioComponentDescription desc{kAudioUnitType_MusicDevice,
                                 kAudioUnitSubType_DLSSynth,
                                 kAudioUnitManufacturer_Apple, 0, 0};
  auto component = AudioComponentFindNext(nullptr, &desc);
  checkLab(component);
  UInt32 version = 0;
  AudioComponentGetVersion(component, &version);
  printf("aumu/dls /appl %u\n", version);
  if (mode == "scan")
    return;
  AudioUnit unit;
  checkLab(AudioComponentInstanceNew(component, &unit) == noErr);
  AudioStreamBasicDescription fmt{double(rate),
                                  kAudioFormatLinearPCM,
                                  kAudioFormatFlagsNativeFloatPacked |
                                      kAudioFormatFlagIsNonInterleaved,
                                  4,
                                  1,
                                  4,
                                  2,
                                  32,
                                  0};
  checkLab(AudioUnitSetProperty(unit, kAudioUnitProperty_StreamFormat,
                                kAudioUnitScope_Output, 0, &fmt,
                                sizeof(fmt)) == noErr);
  checkLab(AudioUnitInitialize(unit) == noErr);
  Byte program = 0;
  Byte gain = 88;
  if (mode == "restore") {
    auto saved = readState();
    checkLab(saved.size() == 2);
    program = saved[0];
    gain = saved[1];
  }
  checkLab(MusicDeviceMIDIEvent(unit, 192, program, 0, 0) == noErr);
  play(
      [&](Message m, float *dst, int pos) {
        if (m.op == 1) {
          m.op = 176;
          m.a = 7;
          m.b = int(127 * m.value);
        }
        if (mode == "restore" && pos == 0)
          m = {176, 7, gain};
        if (m.op)
          checkLab(MusicDeviceMIDIEvent(unit, m.op, m.a, m.b, 0) == noErr);
        AudioTimeStamp ts{};
        ts.mFlags = kAudioTimeStampSampleTimeValid;
        ts.mSampleTime = pos;
        struct Buffers {
          UInt32 count;
          AudioBuffer buf[2];
        } out{};
        float right[256]{};
        out.count = 2;
        out.buf[0] = {1, UInt32(block * 4), dst};
        out.buf[1] = {1, UInt32(block * 4), right};
        AudioUnitRenderActionFlags flags = 0;
        checkLab(AudioUnitRender(unit, &flags, &ts, 0, block,
                                 (AudioBufferList *)&out) == noErr);
      },
      [&] {
        Byte state[] = {program, gain};
        stateFile(state, 2);
      });
  AudioUnitUninitialize(unit);
  AudioComponentInstanceDispose(unit);
}
#endif
int main(int argc, char **argv) {
  checkLab(argc == 5);
  mode = argv[1];
  format = argv[2];
  rate = atoi(argv[3]);
  block = atoi(argv[4]);
  checkLab((rate == 44100 || rate == 48000) && (block == 128 || block == 256));
  samples.resize(rate * (format == "AU" ? 8 : 2) + block);
#ifdef __APPLE__
  if (format == "AU")
    apple();
  else
#endif
  {
#ifdef _WIN32
    auto module = LoadLibraryW(L".\\instrument.dll");
    auto sym = [&](const char *n) { return (void *)GetProcAddress(module, n); };
#else
    auto module = dlopen("./instrument.so", RTLD_NOW | RTLD_LOCAL);
    auto sym = [&](const char *n) { return dlsym(module, n); };
#endif
    checkLab(module);
    if (format == "VST3") {
#ifdef _WIN32
      checkLab(reinterpret_cast<bool (*)()>(sym("InitDll"))());
#elif defined(__APPLE__)
      auto bundle = CFBundleGetMainBundle();
      checkLab(reinterpret_cast<bool (*)(void *)>(sym("bundleEntry"))(
          (void *)bundle));
#else
      checkLab(reinterpret_cast<bool (*)(void *)>(sym("ModuleEntry"))(module));
#endif
      vst::run(sym("GetPluginFactory"));
    } else if (format == "CLAP")
      clapRun(sym("clap_entry"));
#ifdef __linux__
    else if (format == "LV2")
      lv2Run(sym("lv2_descriptor"));
#endif
    else
      return 11;
  }
  if (mode != "scan") {
    auto f = fopen("processed", "wb");
    checkLab(f &&
             fwrite(samples.data(), 4, rate * (format == "AU" ? 8 : 2), f) ==
                 size_t(rate * (format == "AU" ? 8 : 2)) &&
             !fclose(f));
  }
}
