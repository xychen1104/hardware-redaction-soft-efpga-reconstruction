import json
import tempfile
import unittest
from pathlib import Path

from impl import parse_bench, redact
from verify import compare


ROOT = Path(__file__).resolve().parents[1]


class RedactionTests(unittest.TestCase):
    def build(self, name="tiny_alu.bench", mode="generic"):
        golden = parse_bench(ROOT / "benchmarks" / name)
        lines, meta = redact(golden, k=4, seed=7, mode=mode)
        with tempfile.NamedTemporaryFile("w", suffix=".bench", delete=False) as stream:
            stream.write("\n".join(lines))
            path = Path(stream.name)
        return golden, parse_bench(path), meta

    def test_correct_bitstream_equivalence(self):
        golden, redacted, meta = self.build()
        report = compare(golden, redacted, meta["correct_key"], 1024, 1)
        self.assertTrue(report["equivalent"], report)

    def test_wrong_lut_bit_corrupts_output(self):
        golden, redacted, meta = self.build()
        key = dict(meta["correct_key"])
        lut_bit = next(name for name in meta["bitstream_order"] if "_lut" in name)
        key[lut_bit] ^= 1
        report = compare(golden, redacted, key, 1024, 1)
        self.assertFalse(report["equivalent"], report)

    def test_structure_and_stats(self):
        golden, redacted, meta = self.build("full_adder.bench", "opt")
        self.assertEqual(meta["fabric"]["clb_count"], len(golden.gates))
        self.assertTrue(any(name.startswith("cfg_") for name in redacted.inputs))
        self.assertGreater(meta["bitstream_stats"]["lut_configuration_bits"], 0)
        self.assertGreater(meta["bitstream_stats"]["routing_configuration_bits"], 0)

    def test_deterministic_seed(self):
        circuit = parse_bench(ROOT / "benchmarks" / "tiny_alu.bench")
        first = redact(circuit, 4, 99, "generic")
        second = redact(circuit, 4, 99, "generic")
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
