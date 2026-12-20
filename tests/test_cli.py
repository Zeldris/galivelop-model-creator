"""La orden `gvmc`: lo mínimo que el resto de la mesa cuelga de ella."""
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

import gvmc
from gvmc import cli


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = cli.main(list(args))
        except SystemExit as exc:  # argparse sale así con --version o con un error de uso
            code = exc.code
    return code, out.getvalue(), err.getvalue()


class VersionTest(unittest.TestCase):
    def test_version_prints_the_package_version(self):
        code, out, _ = run("--version")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), f"gvmc {gvmc.__version__}")

    def test_version_matches_the_installed_metadata(self):
        from importlib.metadata import version

        self.assertEqual(gvmc.__version__, version("gvmc"))


class UsageTest(unittest.TestCase):
    def test_no_arguments_shows_help_and_succeeds(self):
        code, out, _ = run()
        self.assertEqual(code, 0)
        self.assertIn("usage: gvmc", out)

    def test_unknown_option_fails_naming_it(self):
        code, _, err = run("--nope")
        self.assertEqual(code, 2)
        self.assertIn("--nope", err)


class EntryPointTest(unittest.TestCase):
    def test_module_runs_as_a_program(self):
        done = subprocess.run([sys.executable, "-m", "gvmc", "--version"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), f"gvmc {gvmc.__version__}")


if __name__ == "__main__":
    unittest.main()
