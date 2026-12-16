# Instrument discovery and hosting proposal

## Discovery without execution

Enumerate approved roots only. Respect configured per-user and system locations. Inspect file type, architecture, signed identity where available, package manifest, version, dependency closure and hash before approval. Treat SFZ includes, samples, symlinks, compressed files and preset paths as untrusted. Bound depth, decoded sizes and path resolution. Never run an installer, activate software or allow the studio to download missing libraries. Separate local path locators from portable references.

| Result | Meaning and response |
|---|---|
| Missing | file or dependency absent, offer relink |
| Restricted | required permission unknown, expired or denied. Request proof for the specific use |
| Quarantined | binary or dependency crashed, timed out or violated policy. Prevent automatic retry |
| Incompatible | wrong ABI, OS, rate, layout or dependency version. Show tested alternatives |
| Unsupported | known feature gap such as missing meend range. Block or request labelled alternate |
| Unverified | present but unapproved, no trial, or changed hash. No execution |
| Available | authorized exact tuple passed required probes and isolated smoke render |

Retain all reasons and never clear a denial because another check succeeded. Availability is per actor, use and tuple. Version changes invalidate qualification. Do not infer bank rights from a plugin licence.

## Adapter matrix

| Target and evidence | Identity and execution | Specific qualification |
|---|---|---|
| [VST3](https://github.com/steinbergmedia/vst3sdk) W/M/L | package hash plus class ID, bus negotiation, event lists and parameter queues with sample offsets, component and controller state | test instruments and automation ramps, state restore, latency, tail and offline processing on each OS |
| [LV2](https://lv2plug.in/book/) Linux first | bundle URI and binary hash, RDF port symbols, required features, Atom sequences for MIDI where supported and state extension | verify URID mapping, worker services, mapped state paths and missing features. Ordinary control ports need explicit block policy |
| [Audio Units](https://developer.apple.com/documentation/audiotoolbox/debugging-out-of-process-audio-units-on-apple-silicon) macOS only | component type, subtype, manufacturer, version and architecture. Test event scheduling, parameter tree, state and [offline flag](https://developer.apple.com/documentation/audiotoolbox/auaudiounit/isrenderingoffline) per component | test AUv2 and AUv3 separately where claimed. System hosting behavior does not replace studio isolation |
| [CLAP](https://github.com/free-audio/clap) W/M/L candidate | descriptor ID and binary hash, negotiated note dialect, timestamped events, state, [latency](https://github.com/free-audio/clap/blob/main/include/clap/ext/latency.h) and render extensions | research priority after required formats. Check thread roles, restart requests and optional extensions. No R09 substitution |

## Worker lifecycle

After approval issue a short-lived CONTROL_PLUGINS grant for exact digest and workspace. Use one disposable scanner process per binary and a separate render worker per risk domain. Restrict filesystem, environment, inherited handles, network and subprocess access by OS policy. No arbitrary scripts, shell or automatic UI. If restrictions cannot be enforced, reject untrusted code. A separate process limits crash damage but cannot guarantee security.

Start with ten-second scan timeout and separate measured deadlines for load and render. Send typed, length-bounded IPC messages with protocol, job, revision, epoch, lease, hash and capabilities. Validate both directions. Use bounded shared audio slots with sequence counters, never raw process pointers. Keep controller and UI threads independent. Recheck grants before publishing. Stop the worker tree on timeout. Quarantine by binary and version, capture redacted diagnostics and require operator review to retest. Restore last verified state in a fresh worker. No automatic reload loop.

Inspect parameters by stable ID, units, steps, ranges and automation rate. Save preset ID, opaque versioned state digest, mapped controllers and sample dependencies. Restore at the same rate and layout and compare rendered output and parameter readback. Do not export proprietary state by default. If an instrument ignores offline mode or requires interaction label degraded and offer an authorized live print.

Compatibility rows require OS/build, CPU architecture, format, plugin class/version/hash, worker and driver build, patch and bank hashes, rate, block, channel layout, scan, load, MIDI, automation, state, render mode, timing, crash/timeout recovery and evidence. One pass cannot qualify an entire format.
