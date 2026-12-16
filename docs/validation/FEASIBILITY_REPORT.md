# Phase 2 feasibility review | 2026-12-16

**Conditional go for foundation design review.** Independent components support the proposed interfaces. There is no running integrated studio. Claims below distinguish a local experiment, published capability and untested engineering work. The original report’s internal citation IDs are preserved unchanged. Do not treat them as a source bibliography.

## Local evidence

Run `python docs/validation/probe.py` from the root with Python ≥3.12 and FFmpeg on PATH. Uses temporary files and a generated tone. See [observations](probe-results.txt). No user media, network or installed plugin is needed.

| Experiment | Result and implication | Limit |
|---|---|---|
| Source SHA-256 | matched original 65,569 bytes | integrity only |
| Absolute frame conversion at 24000/1001, 30000/1001 and 25 fps | sampled every 37 frames through frame 216000, ≤0.5 sample error. Rounding each 29.97 frame first accumulates 86400 samples or 1.8 s at 48 kHz over that interval | no VFR decoder or device measurement |
| SQLite rollback, reopen and duplicate key | two synthetic revisions with only cello hash changed after replay | explicit rollback, no process kill, blob transaction or rendered instrument |
| Two four-second 997 Hz stereo renders | identical 192000-frame PCM, −21.11 LUFS and −21.07 dBTP measured on this machine | same installed FFmpeg build. A sanity check only, no independent meter calibration |

## Published evidence and design consequences

| Phase 1 topic | Independent evidence | Finding and open test |
|---|---|---|
| State and interchange | [SQLite WAL](https://www.sqlite.org/wal.html), [MusicXML schema](https://www.w3.org/2021/06/musicxml40/listings/musicxml.xsd/), [SMF](https://midi.org/standard-midi-files) | local database and documented interchange are viable. Shared network WAL excluded. Neither format guarantees full internal intent. Test R03/26 |
| Plugin and session control | [VST3](https://github.com/steinbergmedia/vst3sdk), [LV2](https://lv2plug.in/book/), [Apple](https://developer.apple.com/documentation/audiotoolbox/debugging-out-of-process-audio-units-on-apple-silicon), [Ardour Lua](https://manual.ardour.org/lua-scripting/), [REAPER render settings](https://www.reaper.fm/sdk/reascript/reascripthelp.html) | interfaces exist. Apple process behavior varies by architecture. No universal session fidelity, isolation or deterministic bounce established. R08–11 |
| Film and sound | [PySceneDetect](https://github.com/Breakthrough/PySceneDetect), [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) | cuts and loudness utilities leave dramatic interpretation, restoration, sync and listening unproven. R05/12–14 |
| Mastering | [BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en), [EBU R128](https://tech.ebu.ch/publications/r128/) | measurement method and broadcast target serve different purposes. No universal music target. R15/19 |
| Spatial | [BS.2076-3](https://www.itu.int/rec/R-REC-BS.2076/en), [BW64 mapping](https://adm.ebu.io/guidelines/reference/excursions/bw64_and_adm.html), [EAR](https://github.com/ebu/ebu_adm_renderer) | metadata, carriage and rendering are separate. Verify supported subset and mappings independently. R16/18 |
| Atmos | [creator workflow](https://professional.dolby.com/content-creation/Dolby-Atmos-for-content-creators/), [licensing](https://professional.dolby.com/en-gb/licensing/) | partner workflows exist. Local entitlements, platform routing, accepted master profile, encoding and marks remain unresolved. R17 |
| Agent access | [MCP transports](https://ts.sdk.modelcontextprotocol.io/), [Codex](https://developers.openai.com/learn/docs-mcp), [Claude Code](https://code.claude.com/docs/en/how-claude-code-works), [Antigravity](https://antigravity.google/docs/marketplace/) | MCP ecosystem evidence cannot establish identical skill loading or account availability. Avoid relying on Phase 1’s dated protocol and quota claims. Negotiate and test each host. R27/28 |
| Graphics | [Three.js renderer](https://threejs.org/manual/pages/webgpurenderer) | WebGL2 fallback exists. Feature parity, audio skew and professional usability remain open. R21–24 |

## Qualifications to Phase 1

The open architecture is plausible. Full-film autonomy, convincing idiomatic performance and listening quality remain research questions. Do not infer readiness from the existence of a plugin format, free download, AI host subscription or visual API. Treat hardware profiles as experimental targets. Preserve project lineage locally even if C2PA interoperability is deferred. The [licence register](../licensing/THIRD_PARTY_DEPENDENCIES.md) qualifies the host framework and binary choices. The [risk register](../planning/RISK_REGISTER.md) assigns unresolved questions to tests and failure responses.
