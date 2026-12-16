"""Executable foundation proof using original generated test data."""

import wave

from .contracts import digest, encode, make
from .jobs import Queue, spec
from .store import Project, owner


def demo(root, name):
    with Project(root, name, owner(name), True) as p:
        with wave.open(str(p.path / "inbox" / "pulse.wav"), "wb") as w:
            w.setparams((1, 2, 48000, 0, "NONE", "NONE"))
            w.writeframes(b"\x00\x20" + bytes(95998))
        key = p.register(
            p.head,
            "pulse.wav",
            make(
                "rights",
                source="generated impulse",
                commercial="allowed",
                redistribution="allowed",
                projectUse=True,
            ),
        )
        parts = []
        edits = {}
        for part, pitch in zip(
            ["cello", "tabla", "violin", "piano"], [48, 36, 67, 60], strict=True
        ):
            note = make(
                "note",
                id=part + "1",
                pitch=pitch,
                velocity=70,
                cents=0,
                articulation="test",
                onset="64/1",
                duration="1/1",
            )
            parts.append(make("part", id=part, notes=[note]))
            edits[part] = make(
                "performance", part=part, firstBar=17, lastBar=24, direction="medium"
            )
        edits["score"] = make(
            "score",
            parts=parts,
            tempo=make("tempoMap", changes=[make("tempo", beat="0/1", bpm="120/1")]),
            meters=[make("meter", beat="0/1", numerator=4, denominator=4)],
        )
        edits["cues"] = make(
            "cueSheet",
            cues=[make("cue", id="intro", theme="test", start=0, end=2304000)],
        )
        base = p.save(p.head, edits)
        p.validate()
        queue = Queue(p)
        queue.submit(
            base,
            [
                spec(k, input=make("jobInput", text=encode(edits[k])))
                for k in ["cello", "violin"]
            ]
            + [spec("combine", ["cello", "violin"])],
        )
        jobs = queue.run()
        if any(j["state"] != "done" for j in jobs.values()):
            raise RuntimeError("jobs")
        before = p.snapshot(base)
        changed = p.save(base, {"cello": dict(edits["cello"], direction="soft")})
        diff = p.compare(base, changed)
        if diff != ["cello"]:
            raise RuntimeError("scope")
        restored = p.restore(changed, base)
        events = list(p.events())
    with Project(root, name, owner(name)) as p:
        audit = p.validate()
        if (
            list(p.events()) != events
            or p.snapshot() != before
            or p.head != restored
            or p.snapshot()["assets"][key]["provenance"]["digest"] != key
        ):
            raise RuntimeError("reopen")
        return dict(
            project=name,
            asset=key,
            base=base,
            modified=changed,
            changed=diff,
            artifacts=before["artifacts"],
            reopened=True,
            restored=True,
            historyHash=digest(encode(events).encode()),
            outputs={k: v["output"] for k, v in jobs.items()},
            **audit,
        )
