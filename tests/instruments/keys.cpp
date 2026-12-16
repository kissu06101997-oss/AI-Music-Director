// Original polyphonic electric keys instrument. No sample files or UI.
#include "DistrhoPlugin.hpp"
#include <cmath>
START_NAMESPACE_DISTRHO
class Keys final : public Plugin {
  struct Tone {
    double phase = 0, amp = 0;
    bool held = false;
  };
  Tone voices[128]{};
  double bend = 0, expression = 1;
  float brightness = .25f;

public:
  Keys() : Plugin(1, 0, 0) {}
  const char *getLabel() const override { return "CourtyardKeys"; }
  const char *getMaker() const override { return "Studio"; }
  const char *getLicense() const override {
    return "Undecided - local laboratory";
  }
  uint32_t getVersion() const override { return 0x000500; }
  int64_t getUniqueId() const override { return 0x436b3531; }
  void initParameter(uint32_t, Parameter &p) override {
    p.name = "Brightness";
    p.symbol = "brightness";
    p.hints = kParameterIsAutomatable;
    p.ranges.def = .25f;
  }
  float getParameterValue(uint32_t) const override { return brightness; }
  void setParameterValue(uint32_t, float value) override { brightness = value; }
  void activate() override {
    for (auto &v : voices)
      v = {};
    bend = 0;
    expression = 1;
  }
  void run(const float **, float **out, uint32_t frames, const MidiEvent *ev,
           uint32_t count) override {
    unsigned cursor = 0;
    for (unsigned i = 0; i < frames; i++) {
      while (cursor < count && ev[cursor].frame <= i) {
        const auto &msg = ev[cursor++];
        if (msg.size != 3)
          continue;
        const auto *m = msg.data;
        const auto op = m[0] & 240;
        auto &v = voices[m[1] & 127];
        if (op == 144 && m[2])
          v = {0, m[2] / 127., true};
        else if (op == 128 || op == 144)
          v.held = false;
        else if (op == 176 && m[1] == 11)
          expression = m[2] / 127.;
        else if (op == 224)
          bend = (128. * m[2] + m[1] - 8192) / 4096.;
      }
      double y = 0;
      for (int k = 0; k < 128; k++) {
        auto &v = voices[k];
        if (v.amp < 1e-6)
          continue;
        double w = 6.283185307179586 * 440 * std::exp2((k - 69 + bend) / 12.) /
                   getSampleRate();
        v.phase += w;
        y += v.amp * (std::sin(v.phase) +
                      brightness * v.amp *
                          std::sin(2 * v.phase + .4 * std::sin(v.phase)));
        v.amp *= std::exp(-(v.held ? .85 : 55.) / getSampleRate());
      }
      out[0][i] = float(.1 * y * expression);
    }
  }
};
Plugin *createPlugin() { return new Keys; }
END_NAMESPACE_DISTRHO
