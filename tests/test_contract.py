import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gvmc import contract, inv11


class Piece:
    def examples(self):
        return []

    def verify(self, task, output):
        return True

    def train(self, recipe, dataset, out):
        return {}

    def serve_command(self, package):
        return ["serve"]


def full_type(**override):
    pieces = dict(data_source=Piece(), verifier=Piece(), trainer=Piece(), server=Piece())
    pieces.update(override)
    return contract.ModelType(name="demo", **pieces)


class TypeTests(unittest.TestCase):
    def test_a_complete_type_is_admitted(self):
        t = full_type()
        self.assertIs(contract.admit(t), t)

    def test_without_verifier_it_is_refused_for_inv12(self):
        errors = contract.validate_type(full_type(verifier=None))
        self.assertEqual(len(errors), 1)
        self.assertIn("INV-12", errors[0])
        with self.assertRaisesRegex(ValueError, "verificador: obligatorio"):
            contract.admit(full_type(verifier=None))

    def test_a_piece_without_its_method_is_refused(self):
        errors = contract.validate_type(full_type(trainer=object()))
        self.assertEqual(errors, ["entrenador: le falta el método train()"])

    def test_every_missing_piece_is_reported(self):
        errors = contract.validate_type(contract.ModelType(name=" "))
        self.assertEqual(len(errors), 5)


class CaseTests(unittest.TestCase):
    def case(self, **override):
        fields = dict(consumer="gvc", name="reviewer", type_name="demo", baseline="base+prompt", acceptance="gana")
        fields.update(override)
        return contract.Case(**fields)

    def test_valid_case(self):
        self.assertEqual(contract.validate_case(self.case(), {"demo": full_type()}), [])

    def test_unknown_type_and_empty_fields(self):
        errors = contract.validate_case(self.case(type_name="otro", baseline=""), {"demo": full_type()})
        self.assertEqual(errors, ["baseline: obligatorio", "tipo 'otro': no está admitido"])


class Inv11Tests(unittest.TestCase):
    def scan(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return inv11.violations(root)

    def test_core_importing_a_type_or_case_is_a_violation(self):
        for line in ("from gvmc.types import x", "import gvmc.cases.gvc", "from gvmc import types",
                     "from .types import x", "from . import cases"):
            with self.subTest(line=line):
                self.assertEqual([name for name, _ in self.scan({"core.py": line})], ["core.py"])

    def test_edges_may_import_the_core_and_the_core_may_import_the_core(self):
        files = {"core.py": "from gvmc import registry", "types/a.py": "from gvmc.types import b\nfrom gvmc import contract"}
        self.assertEqual(self.scan(files), [])

    def test_the_repo_itself_complies(self):
        result = subprocess.run([sys.executable, "-m", "gvmc.inv11"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
