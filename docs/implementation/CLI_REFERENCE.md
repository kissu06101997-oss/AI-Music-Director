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
