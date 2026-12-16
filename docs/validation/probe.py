"""Phase 2 feasibility only. Run with Python 3.12+ and a local FFmpeg."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import platform
import sqlite3
import subprocess
import tempfile
import wave

root = Path(__file__).resolve().parents[2]


def check(value, label):
    if not value:
        raise RuntimeError(label)
    print("PASS", label)


def ff(*args):
    return subprocess.run(["ffmpeg", "-nostdin", *args], capture_output=True,
                          text=True, check=True)


print(platform.system(), platform.machine(), platform.python_version(), sqlite3.sqlite_version)
source = root / "docs/research/PHASE_1_MASTER_RESEARCH.md"
check(sha256(source.read_bytes()).hexdigest() ==
      "505217a7e5a68d08c3e69b33c66af6e6be13c39730ef25b282a47e238170d0ac", "source integrity")
for fps in [Fraction(24000, 1001), Fraction(30000, 1001), Fraction(25)]:
    samples = [i * 48000 / fps for i in range(0, 216001, 37)]
    check(max(abs(round(s)-s) for s in samples) <= Fraction(1, 2), f"{fps} fps absolute positions")
    print("drift if frame length rounded first (samples)", 216000 * round(48000/fps)-216000 * 48000 / fps)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "test.sqlite"
    con = sqlite3.connect(db, autocommit=False)
    con.execute("CREATE TABLE rev(id INTEGER PRIMARY KEY, request TEXT UNIQUE, parts TEXT)")
    parts = {k: sha256(k.encode()).hexdigest() for k in ("piano", "cello", "tabla", "violin")}
    con.execute("INSERT INTO rev VALUES(1,'a',?)", (json.dumps(parts),))
    con.commit()
    revised = dict(parts, cello=sha256(b"other").hexdigest())
    con.execute("INSERT INTO rev VALUES(2,'b',?)", (json.dumps(revised),))
    con.rollback()
    con.close()
    con = sqlite3.connect(db, autocommit=False)
    check(con.execute("SELECT id FROM rev").fetchall() == [(1,)], "rollback and reopen")
    for _ in range(2):
        con.execute("INSERT INTO rev VALUES(2,'b',?) ON CONFLICT(request) DO NOTHING",
                    (json.dumps(revised),))
    con.commit()
    a, b = [json.loads(row[0]) for row in con.execute("SELECT parts FROM rev ORDER BY id")]
    check([k for k in a if a[k] != b[k]] == ["cello"], "duplicate request and scoped hash diff")
    con.close()

    print(ff("-version").stdout.splitlines()[0])
    wav = Path(tmp) / "tone.wav"
    for n in range(2):
        ff("-y", "-f", "lavfi", "-i", "sine=frequency=997:sample_rate=48000:duration=4",
           "-ac", "2", "-c:a", "pcm_s16le", str(wav))
        with wave.open(str(wav)) as f:
            check((f.getnframes(), f.getnchannels(), f.getframerate(), f.getsampwidth()) ==
                  (192000, 2, 48000, 2), "4s stereo PCM16 48k")
            digest = sha256(f.readframes(192000)).hexdigest()
        if n:
            check(digest == first, "identical tone PCM on repeat")
        first = digest
    result = ff("-i", str(wav), "-af", "loudnorm=I=-23:TP=-1:print_format=json",
                "-f", "null", "-").stderr
    stats = json.JSONDecoder().raw_decode(result[result.rindex("{"):])[0]
    print("input LUFS", stats["input_i"], "input dBTP", stats["input_tp"])
    check(-30 < float(stats["input_i"]) < -15 and -25 < float(stats["input_tp"]) < -12,
          "meter smoke range")
