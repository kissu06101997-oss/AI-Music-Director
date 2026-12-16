# Recommended technology stack

Selection is for engineering evaluation. Only the [probe](../validation/probe.py) runs today. Pin supported patch versions, hashes and licences at each phase before adoption. See [decision records](../decisions/README.md) and [dependency evidence](../licensing/THIRD_PARTY_DEPENDENCIES.md).

| Layer | Default | Alternative and reason |
|---|---|---|
| Control, CLI, analysis | CPython 3.12+, typed JSON Schema 2020-12 contracts, jsonschema, SQLite and SHA-256 files | TypeScript service would share browser types but adds a second analysis runtime. Keep Python out of callbacks |
| Scheduling | transactional local queue and worker processes | distributed broker adds setup and recovery states. Consider only for measured multi-node demand |
| Agent transport | MCP Python SDK via stdio, CLI JSON, authenticated HTTP and WebSocket | host-specific APIs limited to packaging. HTTP framework deferred to security spike |
| Score | rational Score IR, SMF type 1 and MusicXML 4.0 | direct DAW project as source would weaken portability. Compare parsers on R03 before adoption |
| Render | FluidSynth CLI with cleared bank, then C++20 native workers and VST3/LV2/AU adapters | sfizz and Surge expand palettes. Carla and Ardour provide comparison. Defer JUCE and full native host until tests |
| Analysis | FFmpeg utilities, PySceneDetect cut proposals, independent calibrated meter | model-only scene inference lacks frame guarantees. Meter implementation awaits reference tests |
| Spatial | neutral scene, ADM/BW64, EAR reference, optional IEM and licensed external workflow | fixed speaker-only mix cannot retain movable objects |
| Clients | TypeScript, React, Three.js via React Three Fiber, WebGPU/WebGL2 | native-only UI limits browser reach. Keep audio native |
| Testing and release | Python unittest, native test executables, browser automation and OS runners | cloud CI only for cleared fixtures. Private hardware lab for licensed plugins and devices |

Deployment begins on Windows x64, macOS arm64 and Linux x64 as proposed qualification targets. Record exact OS releases and driver versions before support claims. Test macOS for AU and professional routing, Windows for commercial plugins and Linux for open stack parity. Keep content installation separate from executable updates.
