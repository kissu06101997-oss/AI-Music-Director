# Local CLI

Run uv run studio --help or the installed studio command. Put --root PATH before the group. STUDIO_HOME overrides the default sessions directory. Use project open to obtain HEAD below. Replace uppercase placeholders with actual values. Use --help after a command to inspect arguments.

```text
studio doctor
studio demo NEW_NAME
studio project create P
studio project open P
studio project inspect P
studio project list
studio project validate P
studio project update P "New title" --base HEAD --request-id edit1
studio project archive P --base HEAD
studio asset register P FILE --authorized --base HEAD
studio asset list P
studio job submit P a --base HEAD
studio job submit P b --depends a --review --base HEAD
studio job approve P b --base HEAD
studio job run P
studio job cancel P KEY
studio job list P
studio job status P KEY
studio events list P --after 0 --kind job.done --correlation b
studio revision list P
studio revision inspect P REV
studio revision restore P REV --base HEAD
studio revision undo P --base HEAD
```

This is a command catalogue. Refresh HEAD after a save, registration or restore. Cancel only nonterminal jobs. FILE is a name in P/inbox. Specify --commercial and --redistribution individually with allowed, denied or unknown. Omission records unknown. The demo needs a fresh name and has no network or account requirement.

JSON stdout returns state, IDs or results. Exit 0 means command completion, so inspect job states for failed or pending work. Exit 2 covers usage, missing records and rejected values, 3 permission failures, 4 I/O, database or demo failures. Parser usage is text. Other handled errors emit a short JSON log on stderr without request contents. Do not expose this owner console to remote agents.

## Phase 4 musical commands

Use the same studio executable. In an unsourced environment prefix it with uv run --locked. The following PowerShell session creates a new project, changes the default note, exercises both formats and writes two files after explicit compatibility review.

```powershell
$base = (uv run studio project create trio | ConvertFrom-Json).head
$rev = uv run studio score create trio --base $base | ConvertFrom-Json
uv run studio score inspect trio
uv run studio score validate trio
uv run studio score revise trio Cello 1 1 accent --velocity 96 --base $rev
uv run studio performance compile trio
uv run studio patch dry-run trio Cello --patch extended
uv run studio score roundtrip trio
uv run studio score export-musicxml trio example.musicxml --accept-loss
uv run studio score export-midi trio example.mid --accept-loss
uv run studio tradition list
uv run studio tradition inspect hindustani
uv run studio events list trio
```

Write targets are exclusive names in PROJECT/exports. Use a fresh project name or file name when repeating. To review loss without writing, omit --accept-loss. This emits the JSON compatibility report and exits 2. The same flag is required to save MusicXML imports. roundtrip works in memory, compares projections, records events and returns reports ordered XML export, XML import, MIDI export, MIDI import.

For authorized local material place a single regular file in PROJECT/inbox. Use the current head for writes.

```text
studio score import-json P work.json --base HEAD
studio score import-musicxml P score.musicxml --base HEAD --accept-loss
studio score inspect-midi P track.mid
studio score revise P PART FIRST LAST TECHNIQUE --base HEAD
studio patch dry-run P PART --patch basic
```

import-json takes scoreIR/1.0 or the supported legacy score/1.0 subset. A replacement preserves the old revision. Source digests are recorded on import and do not constitute a rights grant. Asset registration remains separate. MIDI inspection imports a timed projection without manufacturing an editable notation score. Dry-run actions and missing techniques are returned without changing the revision. Symbolic operations emit events on the current project. A file publication and the following event commit are separate operations. Check for a completed file before retrying after interruption.
