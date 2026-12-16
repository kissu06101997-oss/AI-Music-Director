# Studio operation and human direction

A production moves through intake, spotting when applicable, creative approval, arrangement, performance, capture, editorial, premix, spatial mix, mastering, QC and delivery. Each stage consumes a named revision. States are draft → proposed → approved or changes requested → superseded. A human may edit any draft, freeze accepted parts, annotate a time span, compare alternatives or revoke a release. Creative recommendations never grant export authority.

## Worked revision

“Keep B, use A’s ending, soften cello in bars 17–24.” Resolve both versions and bar boundaries against their tempo maps. If keys, meter or hit anchors disagree, show a proposed transition and require a choice. Create a branch from B with A’s ending credited as a second parent. Preview the cello diff separately. Keep unaffected score nodes locked.

For the cello-only case, invalidate the affected performance range including notes crossing boundaries. Recompute from the last safe controller checkpoint through sustain and effect tails. Reprint the entire part when plugin state cannot be restored. Recompute dependent buses, sidechains, spatial objects, masters and QC. Other independent stems retain their original hashes. Show the reason for each additional invalidation. Compare loudness-matched versions and approve the resulting revision only.

## Delivery manifest

Include WAV/BWF masters and aligned stems, MIDI, MusicXML, automation, cue sheet, portable project and supported DAW session where requested. PROVENANCE.json links each file digest to graph, takes, patch versions, score, brief, human changes, AI roles, source permissions and approval records. Verify the reachable graph before release. Redact private paths and restricted references. A sidecar is traceability evidence, not proof of authenticity. Evaluate signed C2PA export separately.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R25 · [Decisions](../decisions/README.md)
