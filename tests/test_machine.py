"""El inventario de la máquina: lectura de /proc y vulkaninfo, y motores presentes o ausentes."""
import json
import tempfile
import unittest
from pathlib import Path

from gvmc import machine
from test_cli import run

CPUINFO = "processor\t: 0\nmodel name\t: AMD Custom APU 0405\n"
MEMINFO = "MemTotal:       16384000 kB\nMemAvailable:    8388608 kB\n"
VULKAN = """Vulkan Instance Version: 1.4.350

Devices:
========
GPU0:
\tapiVersion         = 1.4.350
\tdeviceType         = PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU
\tdeviceName         = AMD Custom GPU 0405 (RADV VANGOGH)
\tdriverName         = radv
\tdriverInfo         = Mesa 26.2.0-devel
"""


def fake_proc(tmp: str) -> Path:
    proc = Path(tmp)
    (proc / "cpuinfo").write_text(CPUINFO)
    (proc / "meminfo").write_text(MEMINFO)
    return proc


class ParseTest(unittest.TestCase):
    def test_cpu_and_memory(self):
        self.assertEqual(machine.parse_cpu_model(CPUINFO), "AMD Custom APU 0405")
        self.assertEqual(machine.parse_meminfo(MEMINFO), (15.6, 8.0))

    def test_vulkan_instance_and_gpu(self):
        instance, gpus = machine.parse_vulkan(VULKAN)
        self.assertEqual(instance, "1.4.350")
        self.assertEqual(len(gpus), 1)
        self.assertEqual((gpus[0].name, gpus[0].kind), ("AMD Custom GPU 0405 (RADV VANGOGH)", "integrated_gpu"))
        self.assertEqual(gpus[0].driver, "radv Mesa 26.2.0-devel")

    def test_engine_version(self):
        self.assertEqual(machine.parse_engine_version("ollama version is 0.12.3\n"), "0.12.3")
        self.assertEqual(machine.parse_engine_version("sin números"), "versión no reconocida")


class InspectTest(unittest.TestCase):
    def test_missing_tools_are_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as tmp:
            info = machine.inspect(run=lambda cmd: self.fail("no debe ejecutar nada"), which=lambda exe: None, proc=fake_proc(tmp))
        self.assertEqual(info.vulkan, "vulkaninfo no instalado")
        self.assertEqual(set(info.engines.values()), {"no instalado"})
        self.assertEqual(info.mem_available_gib, 8.0)

    def test_installed_tools_are_queried(self):
        outputs = {"vulkaninfo": VULKAN, "ollama": "ollama version is 0.12.3"}
        with tempfile.TemporaryDirectory() as tmp:
            info = machine.inspect(
                run=lambda cmd: outputs[cmd[0]],
                which=lambda exe: f"/bin/{exe}" if exe in outputs else None,
                proc=fake_proc(tmp),
            )
        self.assertEqual(info.vulkan, "1.4.350")
        self.assertEqual(info.engines["ollama"], "0.12.3")
        self.assertEqual(info.engines["llama-server"], "no instalado")


class CliTest(unittest.TestCase):
    def test_json_output_has_the_inventory_keys(self):
        code, out, _ = run("machine", "--json")
        self.assertEqual(code, 0)
        self.assertLessEqual({"cpu_model", "mem_total_gib", "gpus", "vulkan", "engines"}, set(json.loads(out)))

    def test_text_output_lists_every_engine(self):
        code, out, _ = run("machine")
        self.assertEqual(code, 0)
        for name in machine.ENGINES:
            self.assertIn(name, out)
