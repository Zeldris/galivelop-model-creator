"""`sensors.py` sobre un sysfs de mentira y, donde lo haya, sobre el de la máquina."""
import tempfile
import unittest
from pathlib import Path

from gvmc.types.tiny import sensors


def fake_hwmon(root: Path, chips: dict[str, dict[str, str]]) -> Path:
    for number, (name, files) in enumerate(chips.items()):
        chip = root / f"hwmon{number}"
        chip.mkdir(parents=True)
        (chip / "name").write_text(name + "\n")
        for file, content in files.items():
            (chip / file).write_text(content + "\n")
    return root


class RealSensorsTest(unittest.TestCase):
    """Humo contra el sysfs de la máquina. Los nombres de chip van escritos aquí, no sacados de `SENSORS`: así un nombre
    o un archivo equivocado en `sensors.py` falla en vez de saltarse la prueba."""

    def test_the_machine_chips_give_a_reading(self):
        names = {path.read_text().strip() for path in sensors.HWMON.glob("hwmon*/name")}
        for kind, chip in (("temperature", "k10temp"), ("power", "amdgpu")):
            with self.subTest(kind):
                if chip not in names:
                    self.skipTest(f"esta máquina no tiene el chip {chip}")
                value = sensors.read(sensors.HWMON, kind)
                self.assertIsNotNone(value)
                self.assertTrue(0 < value < 200, value)


class SensorsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_units_are_converted_and_the_chip_is_found_by_name(self):
        fake_hwmon(self.root, {
            "BAT1": {"curr1_input": "900"},
            "amdgpu": {"power1_average": "14599000", "power1_input": "15091000", "temp1_input": "70000"},
            "k10temp": {"temp1_input": "86625"},
        })
        self.assertEqual(sensors.read(self.root, "temperature"), 86.625)
        self.assertEqual(sensors.read(self.root, "power"), 14.599)

    def test_power_falls_back_to_the_instant_reading(self):
        fake_hwmon(self.root, {"amdgpu": {"power1_input": "15000000"}})
        self.assertEqual(sensors.read(self.root, "power"), 15.0)

    def test_missing_broken_or_zero_is_not_measured(self):
        for label, chips in (
            ("sin chips", {}),
            ("sin archivos", {"k10temp": {}, "amdgpu": {}}),
            ("basura", {"k10temp": {"temp1_input": "x"}, "amdgpu": {"power1_average": ""}}),
            ("cero", {"k10temp": {"temp1_input": "0"}, "amdgpu": {"power1_average": "0"}}),
        ):
            with self.subTest(label):
                root = fake_hwmon(self.root / label, chips)
                self.assertIsNone(sensors.read(root, "temperature"))
                self.assertIsNone(sensors.read(root, "power"))
                with sensors.Sampler(root, interval=60) as sampler:
                    pass
                self.assertEqual(sampler.summary(), {"temperature": None, "power": None})
        self.assertEqual(sensors.format_reading("power", None), "sin medir")

    def test_sampler_gives_mean_and_max(self):
        fake_hwmon(self.root, {"k10temp": {"temp1_input": "60000"}})
        with sensors.Sampler(self.root, interval=60) as sampler:
            (self.root / "hwmon0" / "temp1_input").write_text("80000")
        summary = sampler.summary()
        self.assertIsNone(summary["power"])
        self.assertEqual({k: summary["temperature"][k] for k in ("mean", "max", "samples", "unit")},
                         {"mean": 70.0, "max": 80.0, "samples": 2, "unit": "°C"})


if __name__ == "__main__":
    unittest.main()
