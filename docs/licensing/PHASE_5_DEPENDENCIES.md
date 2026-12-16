# Candidate software and asset licensing

Research only. No package changes, no product licence decision. No third-party binaries or banks in Git. Retain the [Phase 3 graph](PHASE_3_DEPENDENCIES.md), [Phase 4 review](PHASE_4_DEPENDENCIES.md) and [upstream evidence register](THIRD_PARTY_DEPENDENCIES.md). The candidate labels below are upstream indicators. Review the exact binary, transitive libraries and legal terms before distributing or linking.

| Class | Candidates and evidence | Proposed treatment |
|---|---|---|
| Permissive source | [miniaudio](https://github.com/mackron/miniaudio/blob/master/LICENSE) public domain alternative or MIT-0, [PortAudio](https://files.portaudio.com/docs/v19-doxydocs-dev/) MIT Expat, [RtAudio](https://github.com/thestk/rtaudio/blob/master/LICENSE) MIT-like, [STK](https://github.com/thestk/stk/blob/master/src/Stk.cpp) permissive custom | Preserve upstream text and audit platform backends, codecs and rawwaves separately |
| Format or sampler source | [VST3 SDK](https://github.com/steinbergmedia/vst3sdk/blob/master/LICENSE.txt) MIT, [LV2 core](https://github.com/lv2/lv2/blob/main/include/lv2/core/lv2.h) ISC, [CLAP headers](https://github.com/free-audio/clap/blob/main/LICENSE) MIT, [sfizz](https://github.com/sfztools/sfizz/blob/develop/LICENSE) BSD-2-Clause | Check all submodules, discovery libraries and trademarks. No implied plugin rights |
| Open copyleft | [FluidSynth](https://github.com/FluidSynth/fluidsynth/blob/master/LICENSE) LGPL 2.1 text, [Csound](https://github.com/csound/csound/blob/develop/include/csound.h) LGPL 2.1+ header | Separate local programs first. Before bundling assess source, modifications, notices, reverse-engineering and relinking terms |
| Strong copyleft | [Surge](https://github.com/surge-synthesizer/surge/blob/main/LICENSE), [Vital source](https://github.com/mtytel/vital), [SuperCollider](https://github.com/supercollider/supercollider) GPLv3 family. Carla and Ardour GPLv2+ per prior register | User-installed optional tools. Review combined-work and script terms, assets and build options |
| Dual route | [JUCE](https://juce.com/get-juce/) AGPLv3 or commercial | Hold for owner and licence review including hosted use |
| No-cost proprietary and paid | Kontakt Player is proprietary freeware with qualifying libraries. Full Kontakt, commercial banks and [REAPER](https://www.reaper.fm/purchase.php) require appropriate licences. Vital Basic pricing does not grant factory content rights | No activation bypass, redistribution or mandatory account. AU uses Apple platform terms. Check each SKU |
| Future visual path | Three.js, React and React Three Fiber MIT per prior register | Preserve notices. No visual runtime added |

## Asset licensing matrix

| Asset | Candidate or condition | Gate |
|---|---|---|
| SF2 upright | [FreePats Upright Piano KW](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html) small 2019-07-03 archive readme confirms CC0. Gonzalo and Roberto recordings | Approved for isolated local experiment. Retain source and hashes. Separate any photo. Verify production manifest before inclusion |
| Strings, bass and percussion | [VSCO 2 CE](https://versilian-studios.com/vsco-community/) CC0 samples. Investigate official raw WAV or vanilla SFZ only | Check exact articulations, sample mappings, individual licences and file closure before admission. No package acquired |
| Tabla and veena | No verified complete bank found in reviewed materials | Commission or record with written performer and recording rights covering editing, isolated render and redistribution. Otherwise missing |
| Presets, impulse responses and embedded state | original settings or individually cleared | Inspect for embedded samples, paths and vendor restrictions. Exclude unapproved bytes from archives |
| 3D meshes, rigs, textures and mocap | original work or separately verified licences | Inventory material, animation, font and branding rights per file. Missing visual assets disable the corresponding rig only |
| Outputs | project use, commercial release, sync and stem sharing are separate | Follow the [ledger](LICENSING.md). Unknown blocks the affected use. Require attribution where applicable and check NC, ND and SA under [CC terms](https://creativecommons.org/cc-licenses/) |

Portable [FluidSynth 2.6.4 release](https://github.com/FluidSynth/fluidsynth/releases/tag/v2.6.4) was used locally without installation. The package supplies libfluidsynth-3.dll, SDL3.dll and sndfile.dll. [Exact binary hashes](../validation/PHASE_5_PIANO.json) identify this run. No inference of embedded dependency versions from DLL names. Exact build flags, linked versions, source offers and redistribution status remain release blockers. A separate process does not itself settle licensing. Do not ship these lab files.
