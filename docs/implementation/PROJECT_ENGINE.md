# Project lifecycle

Project(root, name, grant, create=True) creates one directory containing inbox, blobs and index.sqlite. Reopen without create and close using a context manager. Use a trusted local filesystem supporting hard links and SQLite locking. The trusted root comes from configuration. User names must be simple ASCII components. Reject separators, drive syntax, device names, symlinks and junctions. Do not grant hostile users concurrent filesystem access.

Build the initial database in a unique partial file, commit the initial revision, then publish by exclusive hard link. A retry can create a missing index without overwriting another project. New databases use WAL and FULL synchronization. SQLite handles transaction recovery on reopen. Never move a live index independently of its WAL. Project.save commits changes immediately. Project.validate checks SQLite, snapshot digests, parents, files, event order and references, job contracts and approvals. This detects inconsistencies, not malicious rewriting of the entire database.

## Failure handling

| Condition | Response |
|---|---|
| Interrupted before commit | reopen and validate prior head. Unreferenced content and partial files may remain. No automatic garbage collection |
| Interrupted after commit | inspect history and resume event cursor. Replay an identical keyed save or job submission |
| Missing or damaged blob | stop edits, restore the exact digest from trusted backup and revalidate |
| Lost worker | rerun queue after lease expiry |
| Stale revision | inspect and compare, then explicitly rebase the requested change |

Archive validates the project, checks redistribution across all historical assets, takes an online database backup under the writer lock, adds referenced blobs once and publishes a uniquely named ZIP. Treat this as private, including event, job and operator records. Restore a trusted backup into an isolated root with the same project name, recreate the empty inbox if needed and run project validate. Never extract an untrusted ZIP. No automatic migration of pre-release test databases or protection from media failure. Full-history validation rehashes repeated assets and is deliberately conservative.
