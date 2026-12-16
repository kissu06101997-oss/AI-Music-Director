"""Cancel an active native print only after observing partial PCM, reopen and retry."""

import json
from tempfile import TemporaryDirectory
from unittest.mock import patch

from studio import audio_service
from studio.audio_service import cancel, jobs, receipt, render
from studio.music_service import save_music
from studio.score import fingerprint
from studio.store import Project, owner

from .soak_lab import stress, trial


def measure():
    s = stress(8, 8)
    expected = trial(s)
    partial = []
    delegate = audio_service.print_part

    def observe(p, build, lab, stage, score, track, plan, job, interrupted):
        def poll():
            raw = stage / "audio.raw"
            if not partial and raw.exists():
                size = raw.stat().st_size
                if 0 < size < expected["frames"] * 8:
                    partial.append(size)
                    cancel(p, job)
            return interrupted()

        return delegate(p, build, lab, stage, score, track, plan, job, poll)

    with TemporaryDirectory() as root:
        with Project(root, "Stop", owner("Stop"), True) as p:
            base = save_music(p, p.head, s)
            before = fingerprint(p.snapshot())
            try:
                with patch.object(audio_service, "print_part", side_effect=observe):
                    render(p, base)
            except InterruptedError:
                assert partial and jobs(p)[-1]["status"] == "cancelled"
            else:
                raise AssertionError("missed active worker")
        with Project(root, "Stop", owner("Stop")) as p:
            assert p.validate()["head"] == base
            assert before == fingerprint(p.snapshot())
            assert "print" not in p.snapshot()["artifacts"]
            rev = render(p, base)
            assert p.validate()["head"] == rev
            result = receipt(p)["parts"]["Synth"]["qc"]
            assert result["pcm"] == expected["pcm"]
            return {
                "scope": "native worker cancellation after partial PCM, reopen and fresh retry",
                "score": fingerprint(s),
                "observedBytes": partial[0],
                "completeBytes": expected["frames"] * 8,
                "cancelled": True,
                "reopenedUnchangedSnapshot": before,
                "publishedPartial": False,
                "referencePCM": expected["pcm"],
                "retryPCM": result["pcm"],
                "worker": result["worker"],
            }


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
