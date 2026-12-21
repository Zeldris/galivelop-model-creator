"""Humo de `train.py`: una ejecución diminuta de punta a punta, con su registro en una carpeta de datos temporal."""
import contextlib
import io
import json
import os
import signal
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

from gvmc import registry
from gvmc.types.tiny import train
from test_sensors import fake_hwmon

TINY = ["--steps", "4", "--eval-every", "2", "--eval-batches", "1", "--batch", "2", "--context", "16", "--n-embd", "8",
        "--n-head", "2", "--n-layer", "1", "--vocab-size", "260", "--bpe-bytes", "4000", "--warmup", "2",
        "--sample-tokens", "20", "--threads", "1"]


class TrainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.hwmon = fake_hwmon(self.root / "hwmon", {"k10temp": {"temp1_input": "55000"}})

    def run_train(self, name: str, *extra: str):
        out = self.root / name
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = train.main([*TINY, *extra, "--out", str(out)], hwmon=self.hwmon)
        self.assertEqual(code, 0)
        [run] = registry.list_runs(out / "runs")
        return out, run, stdout.getvalue()

    def test_a_run_is_recorded_with_its_weights_and_measures(self):
        threads = torch.get_num_threads()
        out, run, printed = self.run_train("a")
        self.assertEqual(torch.get_num_threads(), threads)
        record = run["record"]
        self.assertEqual(run["errors"], [])
        self.assertEqual(record["status"], "ok")
        self.assertEqual(len(record["loss_curve"]), 2)
        self.assertEqual([p["step"] for p in record["curve"]], [0, 2, 4])
        self.assertNotEqual(record["base"], record["adapter"])
        weights = out / "weights" / f"{record['id']}.pt"
        self.assertEqual(record["adapter"], train.fingerprint(weights.read_bytes()))
        saved = torch.load(weights, weights_only=True)
        self.assertEqual(saved["config"]["n_embd"], 8)
        measures = {}
        for path in (out / "runs" / record["id"]).glob("measure-*.json"):
            kind, errors = registry.validate_file(path)
            self.assertEqual((kind, errors), ("measure", []), path.name)
            measure = json.loads(path.read_text())
            measures[measure["metric"]] = measure["value"]
        # No hay chip de potencia: ni medida ni cifra inventada.
        self.assertEqual(set(measures), {"wall-time", "step-time", "train-loss", "held-out-loss",
                                         "temperature-mean", "temperature-max"})
        self.assertEqual(measures["temperature-max"], 55.0)
        self.assertIsNone(record["sensors"]["power"])
        self.assertIn("power: sin medir", printed)
        self.assertIn("muestra", printed)

    def test_the_same_seed_gives_the_same_run(self):
        first, again = (self.run_train(name)[1]["record"] for name in ("a", "b"))
        other = self.run_train("c", "--seed", "1")[1]["record"]
        for key in ("recipe", "dataset", "base", "loss_curve", "sample"):
            self.assertEqual(first[key], again[key], key)
        self.assertNotEqual(first["loss_curve"], other["loss_curve"])

    def test_a_diverging_run_is_recorded_as_failed(self):
        out = self.root / "bad"
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(ArithmeticError, "dejó de ser un número"):
            train.main([*TINY, "--lr", "1e30", "--out", str(out)], hwmon=self.hwmon)
        [run] = registry.list_runs(out / "runs")
        self.assertEqual(run["errors"], [])
        self.assertEqual(run["record"]["status"], "failed")
        self.assertIn("ArithmeticError", run["record"]["failure"])

    def test_sigterm_and_sighup_leave_the_run_recorded_as_failed(self):
        for number in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(number.name):
                def unhandled(*_):  # sin el manejador de `train`, la señal se pierde en vez de matar los tests
                    pass

                self.addCleanup(signal.signal, number, signal.signal(number, unhandled))
                out = self.root / number.name

                def kill(*args, number=number):
                    os.kill(os.getpid(), number)
                    return 0.0

                with (mock.patch.object(train, "lr_at", kill), contextlib.redirect_stdout(io.StringIO()),
                      self.assertRaisesRegex(train.Terminated, number.name)):
                    train.main([*TINY, "--out", str(out)], hwmon=self.hwmon)
                self.assertIs(signal.getsignal(number), unhandled)
                [run] = registry.list_runs(out / "runs")
                self.assertEqual(run["errors"], [])
                self.assertEqual(run["record"]["status"], "failed")
                self.assertEqual(run["record"]["failure"], f"Terminated: {number.name}")

    def test_a_run_broken_before_the_model_exists_leaves_no_folder(self):
        cut = mock.patch.object(train, "read_files", side_effect=KeyboardInterrupt)
        for label, extra, patch, error in (
            ("ancho que no reparte entre cabezas", ["--n-embd", "9"], contextlib.nullcontext(), ValueError),
            ("Ctrl-C leyendo los datos", [], cut, KeyboardInterrupt),
        ):
            with self.subTest(label):
                out = self.root / label
                with patch, contextlib.redirect_stdout(io.StringIO()), self.assertRaises(error) as raised:
                    train.main([*TINY, *extra, "--out", str(out)], hwmon=self.hwmon)
                if error is ValueError:
                    self.assertIn("n_head", str(raised.exception))
                self.assertEqual(list((out / "runs").iterdir()), [])

    def test_a_data_dir_inside_a_repo_is_refused(self):
        (self.root / "repo" / ".git").mkdir(parents=True)
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = train.main([*TINY, "--out", str(self.root / "repo" / "data")], hwmon=self.hwmon)
        self.assertEqual(code, 2)
        self.assertIn("INV-1", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
