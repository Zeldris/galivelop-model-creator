"""La carpeta de datos: dónde cae, que nunca sea el repo y qué crea `gvmc paths`."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gvmc import paths
from test_cli import run

REPO = Path(__file__).resolve().parent.parent


class DataRootTest(unittest.TestCase):
    def test_gvmc_data_wins_over_xdg(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            root = paths.data_root({"GVMC_DATA": a, "XDG_DATA_HOME": b})
            self.assertEqual(root, Path(a).resolve())

    def test_xdg_data_home_gets_a_gvmc_folder(self):
        with tempfile.TemporaryDirectory() as b:
            self.assertEqual(paths.data_root({"XDG_DATA_HOME": b}), Path(b).resolve() / "gvmc")

    def test_default_is_under_the_home_local_share(self):
        with mock.patch.object(Path, "home", return_value=Path("/nonexistent-home")):
            self.assertEqual(paths.data_root({}), Path("/nonexistent-home/.local/share/gvmc"))

    def test_inside_the_repo_is_refused_with_the_reason(self):
        with self.assertRaisesRegex(paths.DataDirInRepoError, "INV-1"):
            paths.data_root({"GVMC_DATA": str(REPO / "data")})

    def test_a_git_repo_in_the_home_does_not_refuse_the_default(self):
        with tempfile.TemporaryDirectory() as h:
            (Path(h) / ".git").mkdir()
            with mock.patch.object(Path, "home", return_value=Path(h)):
                self.assertEqual(paths.data_root({}), Path(h).resolve() / ".local/share/gvmc")

    def test_a_git_repo_below_the_home_still_refuses(self):
        with tempfile.TemporaryDirectory() as h:
            (Path(h) / "proj" / ".git").mkdir(parents=True)
            with mock.patch.object(Path, "home", return_value=Path(h)):
                with self.assertRaisesRegex(paths.DataDirInRepoError, "INV-1"):
                    paths.data_root({"GVMC_DATA": str(Path(h) / "proj" / "data")})

    def test_relative_path_is_refused_with_the_reason(self):
        with self.assertRaisesRegex(ValueError, "absoluta"):
            paths.data_root({"GVMC_DATA": "datos"})


class PathsCommandTest(unittest.TestCase):
    def test_lists_the_layout_and_create_makes_it(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"GVMC_DATA": tmp}):
            code, out, _ = run("paths")
            self.assertEqual(code, 0)
            self.assertIn(str(Path(tmp).resolve()), out)
            self.assertIn("no existe", out)
            code, out, _ = run("paths", "--create")
            self.assertEqual(code, 0)
            self.assertNotIn("no existe", out)
            for name in paths.SUBDIRS:
                self.assertTrue((Path(tmp) / name).is_dir())

    def test_repo_location_fails_with_exit_2_and_the_reason(self):
        with mock.patch.dict(os.environ, {"GVMC_DATA": str(REPO / "data")}):
            code, _, err = run("paths")
        self.assertEqual(code, 2)
        self.assertIn("INV-1", err)


if __name__ == "__main__":
    unittest.main()
