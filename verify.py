#!/usr/bin/env python3
"""Exhaustive/sampled behavioral checker for golden and redacted BENCH files."""

import argparse
import itertools
import json
import random
from pathlib import Path

from impl import gate_value, parse_bench


def evaluate(circuit, values):
    env = {name: int(values[name]) for name in circuit.inputs}
    env.update({"0": 0, "1": 1})
    for gate in circuit.gates:
        env[gate.out] = gate_value(gate.op, [env[arg] for arg in gate.args])
    return tuple(env[name] for name in circuit.outputs)


def patterns(names, samples, seed):
    if len(names) <= 12:
        for bits in itertools.product((0, 1), repeat=len(names)):
            yield dict(zip(names, bits))
    else:
        rng = random.Random(seed)
        for _ in range(samples):
            yield {name: rng.randrange(2) for name in names}


def compare(golden, redacted, key, samples, seed):
    checked, mismatches = 0, []
    cfg_names = [name for name in redacted.inputs if name.startswith("cfg_")]
    normal_inputs = list(golden.inputs)
    for vector in patterns(normal_inputs, samples, seed):
        checked += 1
        red_vector = dict(vector)
        red_vector.update({name: key[name] for name in cfg_names})
        expected, actual = evaluate(golden, vector), evaluate(redacted, red_vector)
        if expected != actual and len(mismatches) < 5:
            mismatches.append({"input": vector, "golden": expected, "redacted": actual})
    return {"vectors_checked": checked, "equivalent": not mismatches, "mismatches": mismatches}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--golden", required=True, type=Path)
    parser.add_argument("--redacted", required=True, type=Path)
    parser.add_argument("--key", required=True, type=Path)
    parser.add_argument("--samples", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--flip", type=int, help="flip one configuration bit by index")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    metadata = json.loads(args.key.read_text(encoding="utf-8"))
    key = dict(metadata["correct_key"])
    if args.flip is not None:
        names = metadata["bitstream_order"]
        if args.flip < 0 or args.flip >= len(names):
            raise SystemExit("--flip index out of range")
        key[names[args.flip]] ^= 1
    result = compare(parse_bench(args.golden), parse_bench(args.redacted), key, args.samples, args.seed)
    result["key_mode"] = "wrong-bitstream" if args.flip is not None else "correct-bitstream"
    text = json.dumps(result, indent=2, sort_keys=True)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if (result["equivalent"] if args.flip is None else not result["equivalent"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
