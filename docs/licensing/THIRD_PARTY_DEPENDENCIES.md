# Third-party evidence register | 2026-12-16

Links identify upstream evidence checked during Phase 2. These are project-level findings from published terms, not a lockfile or permission to ship a particular binary. No dependencies are vendored. Only local Python and FFmpeg were used for experiments. All proposed packages require release-specific review including transitive dependencies.

| Candidate and evidence | Upstream finding | Integration and release constraint |
|---|---|---|
| [CPython](https://docs.python.org/3/license.html) | PSF licence agreement and included third-party terms | local runtime, retain notices and review bundled modules |
| [SQLite](https://www.sqlite.org/copyright.html) | upstream core public domain dedication | embedded local index, check extensions separately |
| [jsonschema](https://github.com/python-jsonschema/jsonschema/blob/main/pyproject.toml), [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk/blob/main/LICENSE) | MIT each | retain notices, audit dependency tree |
| [VST3 SDK](https://github.com/steinbergmedia/vst3sdk/blob/master/LICENSE.txt), [LV2 core header](https://github.com/lv2/lv2/blob/main/include/lv2/core/lv2.h) | MIT and ISC respectively | preserve notices, check exact SDK submodules, host libraries, marks and plugins separately |
| [Audio Units](https://developer.apple.com/documentation/audiotoolbox/debugging-out-of-process-audio-units-on-apple-silicon) | platform API, SDK redistribution rights unverified | macOS adapter only, hold for Apple agreement review |
| [FluidSynth](https://github.com/FluidSynth/fluidsynth/blob/master/LICENSE) | LGPL v2.1 text | external executable first, check file grants, source and relinking duties before packaging. No SoundFont rights implied |
| [sfizz](https://github.com/sfztools/sfizz/blob/develop/LICENSE) | BSD-2-Clause | retain notice and disclaimer, inspect subcomponents and sample paths |
| [Surge XT](https://github.com/surge-synthesizer/surge/blob/main/LICENSE) | GPL v3 text | externally installed synth, review patches and data separately |
| [Carla](https://github.com/falkTX/Carla), [Ardour](https://github.com/Ardour/ardour/blob/master/COPYING) | GPL v2 or later at project level | external rack and DAW, no copied code, check binary distribution terms |
| [JUCE](https://juce.com/get-juce/) | AGPLv3 or JUCE commercial terms | defer linking. Review network use and distribution before selection |
| [FFmpeg](https://ffmpeg.org/legal.html) | LGPL 2.1+ baseline, optional GPL components and nonfree build restrictions | local executable only. Record full configuration, codecs and patent review. Observed build enables GPL and version3 |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect/blob/main/LICENSE) | BSD-3-Clause | preserve notice, disclaimer and non-endorsement condition. Audit decoder and OpenCV build separately |
| [EAR renderer](https://github.com/ebu/ebu_adm_renderer) | BSD-3-Clause-Clear | reference only, preserve terms and review patent exposure |
| [EAR Production Suite](https://github.com/ebu/ear-production-suite), [IEM](https://plugins.iem.at/) | GPL v3 indicated for both | external optional spatial tools, verify each binary and dependency |
| [React](https://github.com/facebook/react/blob/main/LICENSE), [Three.js](https://github.com/mrdoob/three.js/blob/dev/LICENSE), [React Three Fiber](https://github.com/pmndrs/react-three-fiber) | MIT each | include licence notices in web distribution, independent review for models and textures |
| [TypeScript](https://github.com/microsoft/TypeScript) | Apache-2.0 | build tool, preserve applicable notices for redistributed material |
| [REAPER](https://www.reaper.fm/purchase.php), [Dolby](https://professional.dolby.com/en-gb/licensing/) | licensed workflows | user-provisioned only. No implied implementation, redistribution or brand rights |
| Kontakt, BBCSO, commercial synths, premium FX, additional DAWs | individual EULAs unresolved | blocked from bundling. Review usage, stem isolation and export restrictions by SKU |
| SF2/SFZ banks, HRTFs, fonts, rigs, datasets, models and native compiler runtimes | no specific payload selected | hold each until identified and reviewed |

Transitive dependencies, OS installers, protocol SDK versions, DAW scripts and assets are deliberately unapproved until pinned. A process boundary helps operational isolation. It cannot establish licence independence by itself.

The [Phase 3 lockfile review](PHASE_3_DEPENDENCIES.md) supersedes the proposal-only status for the installed foundation dependencies. All other candidates remain subject to review.

[Phase 4 review](PHASE_4_DEPENDENCIES.md) retains the locked Python graph and separates the optional XSD probe from the application.
