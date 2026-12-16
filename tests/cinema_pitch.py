"""Screen only the source sustained roots. No tuning correction or L3 inference."""

from pathlib import Path

from studio.cine_dsp import np, preflight, sample
from studio.cine_voices import registry

from .cinema_lab import write


def screen():
    rows = []
    for c in registry().values():
        preflight(c)
        for z in c["zones"]:
            if z["art"] not in ("long", "key"):
                continue
            q, hz = sample(z["sha"], z["digest"], z["start"])
            f0 = 440 * 2 ** ((z["pitch"] - 69) / 12)
            a = q[hz // 4 : 3 * hz // 4]
            row = {
                "digest": z["digest"],
                "root": z["pitch"],
                "name": c["id"],
                "decision": "BLOCKED",
            }
            rows.append(row)
            if len(a) < hz // 2:
                continue
            size = 2**18
            y = np.abs(np.fft.rfft(a * np.hanning(len(a)), size))
            lo = int(size * f0 * 0.92 / hz)
            j = int(np.argmax(y[lo : int(size * f0 * 1.08 / hz)])) + lo
            if j == lo or y[j] < 0.025 * y.max():
                continue
            u, v, w = np.log(y[j - 1 : j + 2] + 1e-14)
            peak = (j + 0.5 * (u - w) / (u - 2 * v + w)) * hz / size
            cents = round(float(1200 * np.log2(peak / f0)), 2)
            row.update(
                cents=cents, decision="inside screen" if abs(cents) <= 5 else "review"
            )
    return rows


if __name__ == "__main__":
    rows = screen()
    write(
        Path("docs/validation/PHASE_6B_ROOTS.json"),
        {
            "method": "250-750 ms Hann after trim, local FFT peak within 8% of root, 2^18 bins with log interpolation, 2.5% peak floor. Not held-out takes.",
            "rows": rows,
        },
    )
    print(
        len(rows),
        sum(x["decision"] == "inside screen" for x in rows),
        sum(x["decision"] == "review" for x in rows),
    )
