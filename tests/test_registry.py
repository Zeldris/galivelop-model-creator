"""El registro de ejecuciones y medidas: INV-5 (rehacer una ejecución) e INV-8 (cifra con su medida)."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gvmc import registry
from test_cli import run

FP = "sha256:" + "a" * 64


def good_run(**over):
    rec = {
        "id": "r1", "recipe": FP, "dataset": FP, "base": FP, "seed": 7,
        "versions": {"python": "3.12.1"}, "machine": "steamdeck", "started": "2026-12-20T10:00:00",
        "duration_s": 12.5, "status": "ok", "adapter": FP, "loss_curve": [2.0, 1.5],
    }
    rec.update(over)
    return rec


def good_measure(**over):
    rec = {
        "metric": "tok/s", "value": 8.4, "unit": "tok/s", "machine": "steamdeck",
        "date": "2026-12-20", "command": "gvmc bench", "repetitions": 5,
    }
    rec.update(over)
    return rec


class RunSchemaTest(unittest.TestCase):
    def test_a_complete_run_is_valid(self):
        self.assertEqual(registry.validate_run(good_run()), [])

    def test_each_missing_field_is_named(self):
        for name in registry.RUN_REQUIRED:
            rec = good_run()
            del rec[name]
            self.assertIn(f"falta el campo {name!r}", registry.validate_run(rec))

    def test_a_fingerprint_must_be_sha256_hex(self):
        errors = registry.validate_run(good_run(base="abc"))
        self.assertTrue(any("'base'" in e and "huella" in e for e in errors), errors)

    def test_seed_must_be_an_int_not_a_bool(self):
        self.assertTrue(any("'seed'" in e for e in registry.validate_run(good_run(seed=True))))

    def test_ok_run_needs_its_adapter(self):
        rec = good_run()
        del rec["adapter"]
        self.assertTrue(any("'adapter'" in e for e in registry.validate_run(rec)))

    def test_failed_run_needs_its_failure(self):
        rec = good_run(status="failed")
        del rec["adapter"]
        self.assertTrue(any("'failure'" in e for e in registry.validate_run(rec)))
        self.assertEqual(registry.validate_run({**rec, "failure": "sin memoria"}), [])

    def test_empty_versions_are_refused(self):
        self.assertTrue(any("'versions'" in e for e in registry.validate_run(good_run(versions={}))))


class MeasureSchemaTest(unittest.TestCase):
    def test_a_complete_measure_is_valid(self):
        self.assertEqual(registry.validate_measure(good_measure()), [])

    def test_each_missing_field_is_named(self):
        for name in registry.MEASURE_REQUIRED:
            rec = good_measure()
            del rec[name]
            self.assertIn(f"falta el campo {name!r}", registry.validate_measure(rec))

    def test_repetitions_below_one_are_refused(self):
        self.assertTrue(any("'repetitions'" in e for e in registry.validate_measure(good_measure(repetitions=0))))

    def test_a_bare_number_is_not_a_measure(self):
        self.assertEqual(registry.validate_measure(8.4), ["la medida tiene que ser un objeto JSON"])


class RunsCommandTest(unittest.TestCase):
    def test_check_accepts_and_rejects_with_the_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok, bad = Path(tmp) / "ok.json", Path(tmp) / "bad.json"
            ok.write_text(json.dumps({"kind": "measure", **good_measure()}))
            bad.write_text(json.dumps({"kind": "measure", **good_measure(repetitions=0)}))
            code, out, _ = run("runs", "--check", str(ok))
            self.assertEqual((code, "measure válido" in out), (0, True))
            code, _, err = run("runs", "--check", str(bad))
            self.assertEqual(code, 1)
            self.assertIn("'repetitions'", err)

    def test_check_without_kind_says_so(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "x.json"
            f.write_text(json.dumps(good_measure()))
            code, _, err = run("runs", "--check", str(f))
            self.assertEqual(code, 1)
            self.assertIn("kind", err)

    def test_lists_runs_in_the_data_folder_and_flags_the_invalid(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"GVMC_DATA": tmp}):
            runs = Path(tmp) / "runs"
            for name, rec in (("r1", good_run()), ("r2", good_run(seed="x"))):
                (runs / name).mkdir(parents=True)
                (runs / name / "run.json").write_text(json.dumps({"kind": "run", **rec}))
            code, out, _ = run("runs")
            self.assertEqual(code, 0)
            self.assertRegex(out, r"r1\s+ok")
            self.assertRegex(out, r"r2\s+INVÁLIDA")
            self.assertIn("'seed'", out)

    def test_a_run_file_that_is_not_an_object_does_not_crash(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"GVMC_DATA": tmp}):
            (Path(tmp) / "runs" / "a").mkdir(parents=True)
            (Path(tmp) / "runs" / "a" / "run.json").write_text("[]")
            code, out, _ = run("runs")
            self.assertEqual(code, 0)
            self.assertRegex(out, r"a\s+INVÁLIDA")

    def test_empty_data_folder_says_so(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"GVMC_DATA": tmp}):
            self.assertIn("sin ejecuciones", run("runs")[1])


if __name__ == "__main__":
    unittest.main()
