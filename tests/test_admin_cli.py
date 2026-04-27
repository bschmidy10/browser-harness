import io
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from browser_harness import admin, memory, run


class AdminCliTests(unittest.TestCase):
    def test_pyproject_exposes_long_and_short_commands(self):
        data = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())

        self.assertEqual(data["project"]["scripts"]["browser-harness"], "browser_harness.run:main")
        self.assertEqual(data["project"]["scripts"]["bh"], "browser_harness.run:main")

    def test_packaging_declares_runtime_assets(self):
        root = Path(__file__).resolve().parents[1]
        data = tomllib.loads((root / "pyproject.toml").read_text())
        package_data = data["tool"]["setuptools"]["package-data"]["browser_harness"]

        self.assertIn("SKILL.md", package_data)
        self.assertIn("install.md", package_data)
        self.assertIn("docs/*.png", package_data)
        self.assertIn("domain-skills/index.md", package_data)
        self.assertIn("domain-skills/*/*.md", package_data)
        self.assertIn("domain-skills/*/*/*.md", package_data)
        self.assertIn("interaction-skills/*.md", package_data)
        self.assertIn("domain-skills/salesforce/.gitkeep", package_data)
        self.assertIn("domain-skills/spreadshirt/.gitkeep", package_data)
        self.assertTrue((root / "browser_harness" / "domain-skills" / "github" / "scraping.md").exists())

    def test_ensure_daemon_starts_with_current_python(self):
        class Proc:
            def poll(self):
                return None

        with mock.patch.object(admin, "daemon_alive", side_effect=[False, True]):
            with mock.patch("subprocess.Popen", return_value=Proc()) as popen:
                admin.ensure_daemon(wait=0.1)

        args = popen.call_args.args[0]
        self.assertEqual(args[0], sys.executable)
        self.assertTrue(args[1].endswith("daemon.py"))

    def test_help_uses_installed_command_and_lists_skills(self):
        self.assertIn("browser-harness <<'PY'", run.HELP)
        self.assertNotIn("uv run bh", run.HELP)
        self.assertIn("browser-harness --skills [--write]", run.HELP)

    def test_skills_command_dispatches_write_flag(self):
        with mock.patch.object(sys, "argv", ["browser-harness", "--skills", "--write"]):
            with mock.patch.object(run, "run_skills", return_value=0) as run_skills:
                with self.assertRaises(SystemExit) as raised:
                    run.main()

        self.assertEqual(raised.exception.code, 0)
        run_skills.assert_called_once_with(write=True)

    def test_skill_index_skips_generated_index_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "domain-skills"
            (skills / "example").mkdir(parents=True)
            (skills / "example" / "scraping.md").write_text(
                "---\nhosts:\n  - example.com\nsummary: Example skill.\n---\n# Example\n"
            )
            (skills / "fresh" / "scraping.md").parent.mkdir(parents=True)
            (skills / "fresh" / "scraping.md").write_text(
                "---\nfreshness: unknown\nsummary: Known freshness state.\n---\n# Freshness\n"
            )
            (skills / "index.md").write_text("# old index\n")
            old_root, old_skills = memory.ROOT, memory.DOMAIN_SKILLS
            memory.ROOT, memory.DOMAIN_SKILLS = root, skills
            try:
                out = io.StringIO()
                code = memory.print_skill_index(write=True, out=out)
                text = (skills / "index.md").read_text()
            finally:
                memory.ROOT, memory.DOMAIN_SKILLS = old_root, old_skills

        self.assertEqual(code, 0)
        self.assertIn("wrote 2 skills", out.getvalue())
        self.assertIn("domain-skills/example/scraping.md", text)
        self.assertIn("| `domain-skills/fresh/scraping.md` | fresh | unknown | Known freshness state. |", text)
        self.assertNotIn("domain-skills/index.md", text)


if __name__ == "__main__":
    unittest.main()
