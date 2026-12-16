"""Offline acknowledgements and transport reducer. No renderer imports."""

from copy import deepcopy

from .contracts import check, make
from .score import ensure


def initial(instance, binding, revision, preset, epoch=0):
    return make(
        "instrumentState",
        instance=instance,
        binding=binding,
        revision=revision,
        preset=preset,
        epoch=epoch,
        frame="0",
        voices={},
        controllers={},
        bends={},
        parameters={},
        counters={},
        sequence=0,
        fidelity=["inferred-contact"],
    )


def present(anchor_ns, frame, now_ns, rate, queued=0):
    return max(0, frame - queued + round((now_ns - anchor_ns) * rate / 1_000_000_000))


def pose(rig, control, value):
    check("rigMap", rig)
    c = rig["controls"][control]
    for a, b in zip(c["curve"], c["curve"][1:]):
        if a["input"] <= value <= b["input"]:
            fraction = (value - a["input"]) / (b["input"] - a["input"])
            return c["target"], a["output"] + fraction * (b["output"] - a["output"])
    raise ValueError("rig limits")


class Transport:
    def __init__(self, snapshot, score, performance, rate):
        self.state = deepcopy(check("instrumentState", snapshot))
        self.identity = (score, performance, rate)
        self.paused = False
        self.connected = True

    def disconnect(self):
        self.connected = False
        self.state["voices"].clear()
        self.state["controllers"].clear()
        self.state["bends"].clear()

    def restore(self, snapshot):
        check("instrumentState", snapshot)
        for key in ("instance", "binding", "revision", "preset"):
            ensure(snapshot[key] == self.state[key], "stale snapshot")
        ensure(
            (snapshot["epoch"], snapshot["sequence"])
            >= (self.state["epoch"], self.state["sequence"]),
            "stale transport",
        )
        self.state = deepcopy(snapshot)
        self.connected = True

    def apply(self, batch, through=None):
        if self.paused or not self.connected:
            return
        check("performanceBatch", batch)
        s = deepcopy(self.state)
        if batch["epoch"] < s["epoch"]:
            return
        ensure(
            batch["epoch"] == s["epoch"]
            and s["instance"] == batch["instance"]
            and self.identity
            == tuple(batch[k] for k in ("score", "performance", "rate")),
            "transport mismatch",
        )
        for a in batch["actions"]:
            frame = int(batch["frame"]) + a["offset"]
            if through is not None and frame > through:
                break
            if a["ordinal"] < s["sequence"]:
                continue
            ensure(
                a["ordinal"] == s["sequence"] and frame >= int(s["frame"]),
                "resnapshot required",
            )
            s["sequence"] += 1
            s["frame"] = str(frame)
            if a["outcome"] != "applied":
                continue
            k, n, v, val = a["kind"], a["note"], a["voice"], a["value"]

            def release(v=v):
                for note, voice in list(s["voices"].items()):
                    if (
                        voice["voice"] == v
                        and not voice["down"]
                        and s["controllers"].get(f"{v}.cc64", 0) < 64
                    ):
                        del s["voices"][note]
                        s["bends"].pop(str(v), None)

            if k == "on":
                ensure(n not in s["voices"], "duplicate attack")
                s["voices"][n] = {
                    "voice": v,
                    "down": True,
                    "value": val,
                    "technique": a["technique"],
                }
                s["counters"]["attacks"] = s["counters"].get("attacks", 0) + 1
            elif k == "off":
                ensure(
                    n in s["voices"] and s["voices"][n]["voice"] == v, "unknown release"
                )
                s["voices"][n]["down"] = False
                release()
            elif k == "bend":
                s["bends"][str(v)] = val
            else:
                s["controllers"][f"{v}.{k}"] = val
                if k == "cc64":
                    release()
        self.state = s

    def seek(self, checkpoint, batches, target):
        epoch = self.state["epoch"] + 1
        ensure(int(checkpoint["frame"]) <= target, "late checkpoint")
        replay = Transport(checkpoint, *self.identity)
        for batch in batches:
            if int(batch["frame"]) > target:
                break
            replay.apply(batch, target)
        self.restore(dict(replay.state, epoch=epoch, frame=str(target)))
