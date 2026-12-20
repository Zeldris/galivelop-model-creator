"""Guarda de INV-1: lo generado no entra en git."""
import os
import subprocess
import sys
import unittest

from gvmc import inv1


def check(files, sizes=None):
    sizes = sizes or {}
    return inv1.violations(files, sizes.get)


class ViolationsTest(unittest.TestCase):
    def test_clean_files_pass(self):
        self.assertEqual(check(["src/gvmc/cli.py", "docs/ddd.md", "uv.lock"]), [])

    def test_weight_extension_is_rejected_with_its_reason(self):
        for name in ("model.safetensors", "a/b/q4.GGUF", "adapter.lora", "x.ckpt"):
            with self.subTest(name=name):
                found = check([name])
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0][0], name)
                self.assertIn("extensión", found[0][1])

    def test_top_level_generated_folder_is_rejected(self):
        found = check(["datasets/train.txt"])
        self.assertEqual(len(found), 1)
        self.assertIn("carpeta", found[0][1])
        self.assertIn("datasets/", found[0][1])

    def test_nested_folder_with_the_same_name_is_allowed(self):
        self.assertEqual(check(["docs/runs/notes.md"]), [])

    def test_big_file_is_rejected_and_the_limit_itself_passes(self):
        found = check(["data.jsonl"], {"data.jsonl": inv1.MAX_BYTES + 1})
        self.assertEqual(len(found), 1)
        self.assertIn("pesa", found[0][1])
        self.assertEqual(check(["data.jsonl"], {"data.jsonl": inv1.MAX_BYTES}), [])

    def test_missing_file_has_no_size_violation(self):
        self.assertEqual(check(["gone.txt"], {}), [])


class RepoTest(unittest.TestCase):
    def test_the_repo_itself_complies(self):
        proc = subprocess.run(
            [sys.executable, "-m", "gvmc.inv1"], capture_output=True, text=True
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_it_sees_the_whole_repo_from_a_subfolder(self):
        sub = os.path.join(inv1.repo_root(), "src")
        proc = subprocess.run(
            [sys.executable, "-c", "from gvmc import inv1; print(len(inv1.tracked_files()))"],
            capture_output=True, text=True, cwd=sub,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertGreater(int(proc.stdout), 20)


if __name__ == "__main__":
    unittest.main()
