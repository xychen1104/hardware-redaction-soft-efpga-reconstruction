#!/usr/bin/env python3
"""Open-source reconstruction of Mohan et al.'s soft-eFPGA redaction flow.

The input BENCH file represents a designer-marked critical module.  The tool
replaces every gate in that module with a K-LUT CLB and programmable routing
MUXes.  Configuration bits are emitted as primary inputs and the matching
bitstream is kept in a separate JSON file.
"""

import argparse
import json
import math
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple


SUPPORTED = {"BUF", "NOT", "AND", "NAND", "OR", "NOR", "XOR", "XNOR"}


@dataclass
class Gate:
    out: str
    op: str
    args: List[str]


@dataclass
class Circuit:
    inputs: List[str]
    outputs: List[str]
    gates: List[Gate]


def parse_bench(path: Path) -> Circuit:
    inputs, outputs, gates = [], [], []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"INPUT\(([^)]+)\)", line, re.I)
        if match:
            inputs.append(match.group(1).strip())
            continue
        match = re.fullmatch(r"OUTPUT\(([^)]+)\)", line, re.I)
        if match:
            outputs.append(match.group(1).strip())
            continue
        match = re.fullmatch(r"([A-Za-z_][\w.$]*)\s*=\s*([A-Za-z]+)\((.*)\)", line)
        if not match:
            raise ValueError("{}:{}: unsupported BENCH syntax: {}".format(path, line_no, raw))
        out, op, arg_text = match.groups()
        op = op.upper()
        args = [item.strip() for item in arg_text.split(",") if item.strip()]
        if op not in SUPPORTED:
            raise ValueError("{}:{}: unsupported gate {}".format(path, line_no, op))
        if op in {"BUF", "NOT"} and len(args) != 1:
            raise ValueError("{}:{}: {} needs one input".format(path, line_no, op))
        if op not in {"BUF", "NOT"} and len(args) < 2:
            raise ValueError("{}:{}: {} needs at least two inputs".format(path, line_no, op))
        gates.append(Gate(out, op, args))
    if not outputs or not gates:
        raise ValueError("BENCH must contain at least one output and one gate")
    return Circuit(inputs, outputs, topological_sort(inputs, gates))


def topological_sort(inputs: Sequence[str], gates: Sequence[Gate]) -> List[Gate]:
    available = set(inputs) | {"0", "1"}
    pending = list(gates)
    ordered = []
    while pending:
        ready = [gate for gate in pending if all(arg in available for arg in gate.args)]
        if not ready:
            missing = sorted({arg for gate in pending for arg in gate.args if arg not in available})
            raise ValueError("cycle or undefined nets: {}".format(", ".join(missing)))
        for gate in ready:
            ordered.append(gate)
            available.add(gate.out)
            pending.remove(gate)
    return ordered


def gate_value(op: str, values: Sequence[int]) -> int:
    if op == "BUF":
        return values[0]
    if op == "NOT":
        return 1 - values[0]
    if op in {"AND", "NAND"}:
        result = int(all(values))
        return result if op == "AND" else 1 - result
    if op in {"OR", "NOR"}:
        result = int(any(values))
        return result if op == "OR" else 1 - result
    result = sum(values) & 1
    return result if op == "XOR" else 1 - result


class Builder:
    def __init__(self):
        self.lines: List[str] = []
        self.counter = 0
        self.key: Dict[str, int] = {}

    def temp(self, prefix: str) -> str:
        self.counter += 1
        return "__{}_{}".format(prefix, self.counter)

    def const(self, value: int) -> str:
        name = "__const{}".format(value)
        if not any(line.startswith(name + " =") for line in self.lines):
            self.lines.append("{} = {}(cfg_const_anchor)".format(name, "BUF" if value else "XOR")) if value else self.lines.append("{} = XOR(cfg_const_anchor, cfg_const_anchor)".format(name))
        return name

    def mux(self, sel: str, low: str, high: str, label: str) -> str:
        inv = self.temp(label + "_nsel")
        a = self.temp(label + "_a")
        b = self.temp(label + "_b")
        out = self.temp(label + "_mux")
        self.lines.extend([
            "{} = NOT({})".format(inv, sel),
            "{} = AND({}, {})".format(a, inv, low),
            "{} = AND({}, {})".format(b, sel, high),
            "{} = OR({}, {})".format(out, a, b),
        ])
        return out

    def config_input(self, name: str, value: int) -> str:
        if name in self.key:
            raise ValueError("duplicate configuration bit " + name)
        self.key[name] = int(value)
        return name

    def select(self, sources: Sequence[str], wanted: str, prefix: str, rng: random.Random) -> str:
        choices = list(dict.fromkeys(sources))
        rng.shuffle(choices)
        wanted_index = choices.index(wanted)
        width = max(1, math.ceil(math.log(max(2, len(choices)), 2)))
        padded = choices + [choices[-1]] * ((1 << width) - len(choices))
        level = padded
        for bit in range(width):
            key_name = self.config_input("cfg_{}_r{}".format(prefix, bit), (wanted_index >> bit) & 1)
            level = [self.mux(key_name, level[i], level[i + 1], prefix) for i in range(0, len(level), 2)]
        return level[0]

    def lut(self, inputs: Sequence[str], gate: Gate, k: int, prefix: str) -> str:
        table = []
        real_arity = len(gate.args)
        for index in range(1 << k):
            values = [(index >> bit) & 1 for bit in range(real_arity)]
            table.append(gate_value(gate.op, values))
        level = [self.config_input("cfg_{}_lut{}".format(prefix, index), value) for index, value in enumerate(table)]
        for bit, sel in enumerate(inputs):
            level = [self.mux(sel, level[i], level[i + 1], prefix + "_lut") for i in range(0, len(level), 2)]
        return level[0]


def redact(circuit: Circuit, k: int, seed: int, mode: str) -> Tuple[List[str], Dict[str, object]]:
    if k < 2 or k > 6:
        raise ValueError("--k must be between 2 and 6")
    if any(len(gate.args) > k for gate in circuit.gates):
        raise ValueError("a gate exceeds K inputs; synthesize/decompose it before redaction")
    rng = random.Random(seed)
    builder = Builder()
    mapped: Dict[str, str] = {name: name for name in circuit.inputs}
    depths: Dict[str, int] = {name: 0 for name in circuit.inputs}
    builder.key["cfg_const_anchor"] = 1
    zero = builder.const(0)
    mapped["0"], mapped["1"] = zero, "cfg_const_anchor"
    depths["0"] = depths["1"] = 0
    prior = list(circuit.inputs) + ["0", "1"]
    clb_records = []

    for index, gate in enumerate(circuit.gates):
        depth = 1 + max(depths[arg] for arg in gate.args)
        routed = []
        route_records = []
        for port in range(k):
            wanted = gate.args[port] if port < len(gate.args) else "0"
            if mode == "generic":
                candidates = list(prior)
            else:
                near = [name for name in prior if abs(depths[name] - depths[wanted]) <= 1]
                candidates = list(dict.fromkeys([wanted, "0", "1"] + near))
            routed_net = builder.select([mapped[name] for name in candidates], mapped[wanted], "c{}_p{}".format(index, port), rng)
            routed.append(routed_net)
            route_records.append({"port": port, "target": wanted, "candidate_count": len(candidates)})
        clb_out = builder.lut(routed, gate, k, "c{}".format(index))
        mapped[gate.out] = clb_out
        depths[gate.out] = depth
        prior.append(gate.out)
        clb_records.append({"clb": index, "replaces": gate.out, "gate": gate.op, "depth": depth, "routes": route_records})

    for output in circuit.outputs:
        if output not in mapped:
            raise ValueError("undefined output " + output)
        builder.lines.append("{} = BUF({})".format(output, mapped[output]))

    lut_bits = len(circuit.gates) * (1 << k)
    route_bits = len(builder.key) - lut_bits - 1
    stats = {
        "raw_configuration_bits": len(builder.key),
        "constant_anchor_bits": 1,
        "lut_configuration_bits": lut_bits,
        "routing_configuration_bits": route_bits,
        "after_fabric_sizing": len(builder.key),
        "after_design_specific_timing_optimization": len(builder.key),
        "note": "Within this artifact, later timing-optimization stages do not rewrite its bitstream. Generic and opt artifacts may still differ because the documented proxy uses different routing candidate pools.",
    }
    metadata = {
        "schema": "soft-efpga-redaction-v1",
        "paper": "Mohan et al., DATE 2021, DOI 10.23919/DATE51398.2021.9473910",
        "seed": seed,
        "k": k,
        "fabric_mode": mode,
        "correct_key": builder.key,
        "bitstream": [builder.key[name] for name in builder.key],
        "bitstream_order": list(builder.key),
        "bitstream_stats": stats,
        "fabric": {"clb_count": len(circuit.gates), "switch_box_model": "per-CLB-input programmable MUX", "clbs": clb_records},
        "assumptions": [
            "The input BENCH file is the designer-marked critical module; module selection is performed before this tool.",
            "A compact Python K-LUT/programmable-MUX fabric substitutes for VTR/VPR, Chisel, OpenFPGA, and proprietary 22 nm physical design.",
            "Each source gate maps to one K-LUT CLB; this is deterministic functional mapping, not a claim of VPR-minimal placement.",
            "generic exposes every prior net as a route candidate; opt limits candidates by logic depth as an executable proxy for design-specific path optimization.",
        ],
    }
    header = ["# Soft eFPGA redaction reconstructed from Mohan et al. DATE 2021", "# Configuration is supplied only through cfg_* primary inputs"]
    io = ["INPUT({})".format(name) for name in circuit.inputs]
    cfg = ["INPUT({})".format(name) for name in builder.key]
    outputs = ["OUTPUT({})".format(name) for name in circuit.outputs]
    return header + io + cfg + outputs + [""] + builder.lines, metadata


def main(argv: Sequence[str] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="input_path", required=True, type=Path)
    parser.add_argument("--out", dest="output_path", required=True, type=Path)
    parser.add_argument("--key-out", required=True, type=Path)
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--k", type=int, default=4, help="LUT input count (paper examples use LUT4)")
    parser.add_argument("--fabric-mode", choices=("generic", "opt"), default="generic")
    args = parser.parse_args(argv)
    circuit = parse_bench(args.input_path)
    lines, metadata = redact(circuit, args.k, args.seed, args.fabric_mode)
    args.output_path.parent.mkdir(parents=True, exist_ok=True)
    args.key_out.parent.mkdir(parents=True, exist_ok=True)
    args.output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    args.key_out.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "clbs": metadata["fabric"]["clb_count"], "configuration_bits": metadata["bitstream_stats"]["raw_configuration_bits"], "mode": args.fabric_mode}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
