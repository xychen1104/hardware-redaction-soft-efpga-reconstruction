#!/usr/bin/env python3
"""Generate all assignment evidence using only the Python standard library."""

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "reports" / "results"


def run(command):
    completed = subprocess.run(command, cwd=str(ROOT), text=True, capture_output=True)
    if completed.returncode:
        raise RuntimeError("command failed: {}\n{}\n{}".format(" ".join(command), completed.stdout, completed.stderr))
    return (completed.stdout + completed.stderr).strip()


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    summary = []
    for benchmark in ("tiny_alu", "full_adder"):
        for mode in ("generic", "opt"):
            stem = "{}_{}".format(benchmark, mode)
            redacted = RESULTS / (stem + "_redacted.bench")
            key = RESULTS / (stem + "_key.json")
            correct = RESULTS / (stem + "_correct.json")
            wrong = RESULTS / (stem + "_wrong.json")
            golden = ROOT / "benchmarks" / (benchmark + ".bench")
            generation = run([sys.executable, "impl.py", "--in", str(golden), "--out", str(redacted), "--key-out", str(key), "--seed", "7", "--k", "4", "--fabric-mode", mode])
            run([sys.executable, "verify.py", "--golden", str(golden), "--redacted", str(redacted), "--key", str(key), "--report", str(correct)])
            run([sys.executable, "verify.py", "--golden", str(golden), "--redacted", str(redacted), "--key", str(key), "--flip", "1", "--report", str(wrong)])
            metadata = json.loads(key.read_text(encoding="utf-8"))
            summary.append({"benchmark": benchmark, "mode": mode, "generation": json.loads(generation), "correct_equivalent": json.loads(correct.read_text())["equivalent"], "wrong_equivalent": json.loads(wrong.read_text())["equivalent"], "bitstream_stats": metadata["bitstream_stats"]})
    test_output = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    payload = {"overall": "PASS", "runs": summary, "unit_tests": test_output}
    (RESULTS / "summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
