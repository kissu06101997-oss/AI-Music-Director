# Extending style/1.0 without changing saved scores

Store an immutable style proposal as a separate artifact, referencing the existing research record by digest. Keep evidence, extracted statistics, hypotheses, decisions and licensed exemplars separate. Never store a command to imitate an artist. The following illustrative payload describes a new proposal contract. It has no registered production validator yet.

```json
{
  "schema":"styleProposal/1.0",
  "id":"entrance-a",
  "basis":"original-brief",
  "context":{"function":"entrance","locale":"te-IN","practice":"pending-player-review"},
  "observations":[{"id":"O1","type":"host-hypothesis","claim":"withhold the downbeat before the answer","confidence":"untested","source":"local-brief"}],
  "time":{"meter":[4,4],"bpm":[132,148],"groups":[3,3,2],"unit":"1/2","cycleOrigin":"0/1"},
  "melody":{"cellDegrees":[0,0,4,3],"transforms":["fragment","answer"],"cadence":"tonic"},
  "harmony":{"mode":"modal","support":"pedal","avoid":["parallel-lead-copy"]},
  "arc":[{"bars":[1,8],"role":"anticipate","intensity":0.3},{"bars":[9,16],"role":"answer","intensity":0.8}],
  "layers":[{"role":"call","family":"regional-frame","required":true},{"role":"reply","family":"brass","required":true},{"role":"crowd","family":"group-voice","required":false}],
  "production":{"space":"short","lowAnchor":"one-at-a-time","commonGain":true},
  "review":{"required":["locality","rights","originality","playability"],"decision":"pending"}
}
```

## Lifecycle

- The research job resolves immutable source ID, URL or private ledger key, observation date, permitted scope, attribution, excerpt coordinates, extraction version and confidence per observation. Distinguish practitioner testimony, measured descriptor, interview and host inference. For audio measurements record bandwidth, channel and segmentation. Forbid raw unapproved audio and identifying voice embeddings. Do not infer permission from a URL.
- Normalize onsets and tempo units explicitly. Preserve distribution, sample count and uncertainty for interval, scale-degree direction, harmonic rhythm, onset spacing, register occupancy, phrase lengths, texture, dynamics, orchestral doubles, transitions and effects. Median motion from one voice cannot establish a chord. Assign unknown instead of inventing it. Keep conflicting observations and the operator's rationale.
- Validate closed fields, numeric bounds, unique IDs, full arc coverage without overlaps, group duration against declared cycle, permitted transformation and available practice. Reject incomplete requirements before execution. A brief can mandate regional timing without requiring a specific key. Resolve compatible hard constraints first. User locks and cultural exclusions veto inferred preferences. Reject incompatible merges with a conflict list.
- Compile to two ranked plan candidates plus an explanation of role, timing and palette differences. Select by scope bound to project revision, profile digest, plan and rights. Pass only abstract constraints to the composer. Recheck R04 and short distinctive fragments with human review at each changed lineage. Expired permission invalidates downstream reuse even on a cache hit.
- Keep old style/1.0 readable unchanged. Import on a copy, preserve old units as unknown where tick resolution is missing, request confirmation before comparing durations. Migration must not grant rights or fabricate evidence. New practice packages contain signed data, validation fixtures and reviewers. No code loading. Locale, tradition, ensemble and scene function vary independently so the architecture can represent West African, East Asian or Latin American projects with their own experts and sources.

See [comparative evidence](../research/CINEMATIC_ORCHESTRATION_RESEARCH.md) and [proposal strategy](../research/ADVANCED_MUSICAL_INTELLIGENCE.md).
