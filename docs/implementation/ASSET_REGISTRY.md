# Asset and rights ledger

Place a regular authorized file directly in the project inbox. Register by file name with explicit project permission. Files are copied to a unique partial, flushed, hashed and published under their SHA-256. Asset ID equals content digest. Store the original name, byte count, source, actor, operation, parent list and rights in the project snapshot. Identical content with matching rights reuses the first record. Conflicting terms fail. Import supports root sources only, so their provenance parents are empty. Derived-media tracking is a future producer responsibility.

Imports reject unauthorized use and linked input. Commercial and redistribution statuses default independently to unknown. A permission to use a file in a project does not approve commercial delivery or sharing. Archive refuses any historical asset without allowed redistribution. No commercial release command exists. The CLI records operator assertions, not legal clearance. Consult the [rights policy](../licensing/LICENSING.md) before release. No sample banks or user media ship.

Validation rereads blob content, checks size, digest, asset ID and provenance digest. Missing or corrupt content blocks validation. Restore a verified copy rather than silently substituting media. The demo synthesizes one impulse in a temporary or ignored project directory.
