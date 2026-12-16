# Open immersive sound and optional Dolby Atmos

Store a listener-centred scene with +x right, +y forward and +z up, normalized room bounds −1 to 1. Each source binds a mono object or named bed channels to PCM, sample interval, gain, width, position keyframes and interpolation. Keep LFE routing explicit. Reject non-finite positions. Document axis, scale and channel permutation per adapter. For example, forward is zero azimuth and right is negative in a left-positive target.

## Open path

Monitor via speaker mapping, first-order ACN/SN3D Ambisonics or binaural decoding using a separately cleared HRTF. Log decoder, layout and calibration. Export ADM according to a declared target subset of BS.2076. Map programme → content → objects → packs/channels and track UIDs. Write audio, axml metadata and chna assignments using the target BWF/BW64 profile. Preflight size and reader support. Never silently drop incompatible blocks. Validate schema, time coverage, ID references, channel assignment and sample length. Read back and compare with a pinned EAR configuration for supported features.

## Licensed path

Disabled by default. Check installed DAW/Renderer, version, platform, user entitlement, routing and requested delivery profile. Test macOS bridge and Windows integrated or separate-machine paths independently. Do not assume identical routing. Transfer only supported beds, object audio, positions and metadata with mapping report. Audition speaker and headphone renders in the authorised environment. Export there and archive readback, QC receipt and version.

Authoring, monitoring, master creation, distribution encoding, certification and logo rights are distinct. Require evidence for each requested operation. Unsupported encoders remain an external handoff. No vendor binaries, certification claims or automatic relabelling of ADM. If unavailable offer explicitly labelled open output with user agreement.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R16, R17, R18 · [Decisions](../decisions/README.md)
