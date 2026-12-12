# Five-minute OBS demo script

The required video is a screen recording that proves the repository runs and that its behavior matches the paper-level mechanism. A face camera is unnecessary unless the instructor separately requires it.

## Recording plan (target: 4:30–5:00)

**0:00–0:35 — Problem and paper.** Show the README title and citation. Say that the critical module is removed and replaced by a soft eFPGA; the bitstream restores function.

**0:35–1:15 — Architecture.** Open `impl.py` at `Builder.select`, `Builder.lut`, and `redact`. Point out programmable routing MUXes, 2^K LUT bits, and that each source gate becomes a CLB. Show `bcsrp.yaml` briefly.

**1:15–2:05 — Generate an artifact.** In PowerShell run:

```powershell
python impl.py --in benchmarks\tiny_alu.bench --out demo_redacted.bench --key-out demo_key.json --seed 7 --k 4 --fabric-mode generic
```

Open the first lines of `demo_redacted.bench` and show the `cfg_*` primary inputs. Open `demo_key.json` and show `bitstream_stats`, assumptions, and CLB records.

**2:05–3:05 — Correct and wrong bitstreams.** Run:

```powershell
python verify.py --golden benchmarks\tiny_alu.bench --redacted demo_redacted.bench --key demo_key.json
python verify.py --golden benchmarks\tiny_alu.bench --redacted demo_redacted.bench --key demo_key.json --flip 1
```

Explain that the first run exhaustively checks all eight inputs and is equivalent; the second reports a concrete mismatch and succeeds because corruption was expected.

**3:05–3:45 — Full evidence.** Run `python run_all.py`. Show `overall: PASS`, four benchmark/mode runs, and the unit-test result.

**3:45–4:30 — Scope and honesty.** Open the report’s substitutions section. Explain that the assignment permits a Python K-LUT/MUX model when OpenFPGA is out of reach; physical 22 nm PPA and CycSAT timing are paper reference results, not reproduced claims.

**4:30–5:00 — Submission map.** Show `reports/results`, `logs`, and the GitHub repository page/commit. End on the README quick-start commands.

## OBS checklist

1. Create a Display Capture or Window Capture source at 1920×1080; set output to 1080p/30 fps.
2. Add microphone input, verify the meter peaks around -12 to -6 dB, and disable desktop notifications.
3. Use large terminal/editor text (at least 18–20 px), light mouse movement, and no private tabs or API keys.
4. Record a 15-second test and verify voice, cursor, and terminal text.
5. Record to MKV for crash safety, then use **File → Remux Recordings** to make MP4.
6. Name the final file `Xinyue_Chen_Hardware_Redaction_Demo.mp4` and upload it using the course’s allowed method; if GitHub rejects the size, put a share link in the README.
