# Interactive virtual studio

Use React Three Fiber and Three.js as a projection of the console session. Navigate lobby, director room, composition suite, orchestral sections, Indian and regional room, synthesis lab, Foley stage, SFX and dialogue rooms, machine rack, mix and spatial theatres and mastering room. Selecting a musician opens the same part inspector. Moving an object proposes a spatial diff. Room geometry never changes audio by itself.

| Engine evidence | Mapping | Reset |
|---|---|---|
| Job state and review | station occupancy, named task, blocked or approved indicator | reconcile by job ID |
| Note on/off, sustain and articulation | key travel, strike, pluck, bow direction or breath intensity | rebuild active notes from snapshot |
| CC, fader and plugin change | expression or actual control value | snap to accepted value on rejection |
| Object keyframes and meters | speaker-relative location and measured level | suppress stale levels |

Schedule against the audible device sample clock corrected for latency. Tag frames with transport epoch. Drop old epochs on seek. During fast offline jobs show actual render state and offer timed replay separately. Approximate fingering must be labelled. High-fidelity motion requires reviewed rigs, instrument contact and cleared models. Never infer successful work from an idle animation.

Use WebGPU when qualified, then WebGL2, then the accessible console. Cut shadows, avatar detail and update rates before interfering with audio. Pause hidden scenes. Verify device loss and room changes preserve selection and transport.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R22, R23, R24 · [Decisions](../decisions/README.md)
