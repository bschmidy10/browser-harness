import os
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from browser_harness import memory


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.shared = self.root / "shared" / "domain-skills"
        self.private = self.root / "private" / "domain-skills"
        self.project = self.root / "project" / "domain-skills"
        self.drafts = self.root / "drafts"
        self.shared.mkdir(parents=True)
        os.environ["BROWSER_HARNESS_TODAY"] = "2026-04-24"
        os.environ["BROWSER_HARNESS_PRIVATE_MEMORY_DIR"] = str(self.root / "private")
        os.environ["BROWSER_HARNESS_MEMORY_DRAFTS_DIR"] = str(self.drafts)
        os.environ["BROWSER_HARNESS_PROJECT_MEMORY_DIR"] = str(self.root / "project")
        self.orig_root = memory.ROOT
        self.orig_domain_skills = memory.DOMAIN_SKILLS
        memory.ROOT = self.root / "shared"
        memory.DOMAIN_SKILLS = self.shared

    def tearDown(self):
        memory.ROOT = self.orig_root
        memory.DOMAIN_SKILLS = self.orig_domain_skills
        os.environ.pop("BROWSER_HARNESS_TODAY", None)
        os.environ.pop("BROWSER_HARNESS_PRIVATE_MEMORY_DIR", None)
        os.environ.pop("BROWSER_HARNESS_MEMORY_DRAFTS_DIR", None)
        os.environ.pop("BROWSER_HARNESS_PROJECT_MEMORY_DIR", None)
        self.tmp.cleanup()

    def write_skill(self, root, folder, name, text):
        path = root / folder
        path.mkdir(parents=True, exist_ok=True)
        (path / name).write_text(text)

    def test_recall_matches_explicit_subdomain_hosts(self):
        self.write_skill(
            self.shared,
            "github",
            "scraping.md",
            """---
hosts:
  - github.com
  - api.github.com
  - raw.githubusercontent.com
aliases:
  - repos
last_verified: 2026-04-18
summary: Use GitHub APIs.
---
# GitHub
""",
        )

        api = memory.recall("https://api.github.com/repos/o/r", skills_dir=self.shared)
        raw = memory.recall("https://raw.githubusercontent.com/o/r/main/README.md", skills_dir=self.shared)

        self.assertEqual(api[0]["path"], "domain-skills/github/scraping.md")
        self.assertEqual(raw[0]["path"], "domain-skills/github/scraping.md")
        self.assertEqual(api[0]["source"], "shared")
        self.assertFalse(api[0]["stale"])

    def test_common_host_aliases_recover_known_folders(self):
        self.write_skill(self.shared, "reddit", "scraping.md", "# Reddit\nPublic post extraction.")

        result = memory.recall("https://old.reddit.com/r/python", skills_dir=self.shared)

        self.assertEqual(result[0]["path"], "domain-skills/reddit/scraping.md")

    def test_private_memory_merges_and_can_outrank_shared(self):
        self.write_skill(
            self.shared,
            "github",
            "scraping.md",
            "---\nhosts:\n  - github.com\nsummary: Shared GitHub.\n---\n# GitHub\n",
        )
        self.write_skill(
            self.private,
            "github",
            "private.md",
            "---\nhosts:\n  - github.com\nsummary: Private GitHub.\n---\n# GitHub Private\n",
        )

        result = memory.recall("https://github.com/o/r", skills_dir=None, private_skills_dir=self.private)

        self.assertEqual(result[0]["source"], "private")
        self.assertEqual(result[0]["path"], "domain-skills/github/private.md")
        self.assertIn("private-boost", result[0]["reasons"])

    def test_project_memory_outranks_private_and_shared(self):
        self.write_skill(self.shared, "github", "shared.md", "---\nhosts:\n  - github.com\nsummary: Shared.\n---\n# Shared\n")
        self.write_skill(self.private, "github", "private.md", "---\nhosts:\n  - github.com\nsummary: Private.\n---\n# Private\n")
        self.write_skill(self.project, "github", "project.md", "---\nhosts:\n  - github.com\nsummary: Project.\n---\n# Project\n")

        result = memory.recall("https://github.com/o/r", private_skills_dir=self.private)

        self.assertEqual(result[0]["source"], "project")
        self.assertIn("project-boost", result[0]["reasons"])

    def test_stale_memory_is_flagged_and_warns_when_top(self):
        self.write_skill(
            self.shared,
            "amazon",
            "product-search.md",
            """---
hosts:
  - amazon.com
last_verified: 2025-04-18
summary: Amazon products.
---
# Amazon
""",
        )

        result = memory.recall("https://www.amazon.com/s?k=keyboard", skills_dir=self.shared)
        findings = memory.lint_memory(self.shared)

        self.assertTrue(result[0]["stale"])
        self.assertIn("warning", result[0])
        self.assertTrue(any(f["kind"] == "stale" for f in findings))

    def test_privacy_lint_flags_user_specific_account_names(self):
        self.write_skill(self.shared, "facebook", "groups.md", "Field-tested against a logged-in Jay account.\n")

        findings = memory.lint_memory(self.shared)

        self.assertTrue(any(f["level"] == "error" and f["kind"] == "privacy" for f in findings))

    def test_placeholder_tokens_are_not_privacy_errors(self):
        self.write_skill(
            self.shared,
            "atlas",
            "overview.md",
            "Send `cookie: __Secure-authjs.session-token=<jwe>` from a client.\n",
        )

        findings = memory.lint_memory(self.shared)

        self.assertFalse(any(f["level"] == "error" for f in findings))

    def test_learn_creates_reviewable_draft(self):
        draft = memory.learn(
            url="https://example.com/path",
            title="Example selector",
            finding="Use [data-testid=upload] for uploads.",
            evidence="The old selector returned 0 nodes.",
            drafts_dir=self.drafts,
        )

        text = Path(draft["path"]).read_text()
        self.assertIn("status: draft", text)
        self.assertIn("target_path: domain-skills/example/example-selector.md", text)
        self.assertIn("last_verified: 2026-04-24", text)
        self.assertEqual(draft["lint"], [])

    def test_learn_change_creates_change_draft(self):
        draft = memory.learn_change(
            site="example",
            title="Selector changed",
            old="#upload",
            symptom="0 nodes",
            new="input[type=file]",
            evidence="Upload succeeded.",
            drafts_dir=self.drafts,
        )

        text = Path(draft["path"]).read_text()
        self.assertIn("kind: change", text)
        self.assertIn("Old: #upload", text)
        self.assertIn("New: input[type=file]", text)

    def test_accept_blocks_privacy_errors(self):
        draft = memory.learn(
            site="facebook",
            title="Private account note",
            finding="Field-tested against a logged-in Jay account.",
            drafts_dir=self.drafts,
        )

        with self.assertRaises(RuntimeError):
            memory.accept_memory(draft["id"], drafts_dir=self.drafts)

    def test_accept_appends_to_existing_shared_skill(self):
        self.write_skill(self.shared, "github", "scraping.md", "# GitHub\n")
        draft = memory.learn(
            site="github",
            title="Rate limit note",
            finding="Check /rate_limit before loops.",
            evidence="Observed 60/hour.",
            target_path=str((self.shared / "github" / "scraping.md").relative_to(self.root / "shared")),
            drafts_dir=self.drafts,
        )

        result = memory.accept_memory(draft["id"], drafts_dir=self.drafts)
        published = Path(result["published_path"]).read_text()

        self.assertIn("## Learned notes", published)
        self.assertIn("Check /rate_limit before loops.", published)

    def test_accept_private_writes_to_private_store(self):
        draft = memory.learn(
            site="example",
            title="Private workflow",
            finding="Use the private dashboard filter.",
            visibility="private",
            drafts_dir=self.drafts,
        )

        result = memory.accept_memory(draft["id"], drafts_dir=self.drafts)

        self.assertIn(str(self.root / "private"), result["published_path"])
        self.assertTrue(Path(result["published_path"]).exists())

    def test_accept_project_writes_to_project_store(self):
        draft = memory.learn(
            site="example",
            title="Project workflow",
            finding="Use the project-specific route.",
            visibility="project",
            drafts_dir=self.drafts,
        )

        result = memory.accept_memory(draft["id"], drafts_dir=self.drafts)

        self.assertIn(str(self.root / "project"), result["published_path"])
        self.assertTrue(Path(result["published_path"]).exists())

    def test_reject_moves_draft(self):
        draft = memory.learn(site="example", title="Reject me", finding="Nope.", drafts_dir=self.drafts)

        result = memory.reject_memory(draft["id"], drafts_dir=self.drafts)

        self.assertTrue(Path(result["rejected_draft"]).exists())
        self.assertFalse(Path(draft["path"]).exists())

    def test_outcome_tracking_affects_recall_score(self):
        self.write_skill(self.shared, "github", "scraping.md", "---\nhosts:\n  - github.com\nsummary: Shared.\n---\n# GitHub\n")
        before = memory.recall("https://github.com/o/r")[0]["score"]

        memory.record_memory_outcome("domain-skills/github/scraping.md", "misleading", query="github")
        after = memory.recall("https://github.com/o/r")[0]

        self.assertLess(after["score"], before)
        self.assertIn("outcomes:-18", after["reasons"])

    def test_preferences_are_private_profile_memory(self):
        memory.set_preference("review.strictness", "high")

        self.assertEqual(memory.list_preferences()["review.strictness"], "high")

    def test_task_journal_distills_to_draft(self):
        journal = memory.write_task_journal(
            "Upload debug",
            summary="Fixed upload.",
            durable_lessons=["Use input[type=file] on this site."],
        )

        draft = memory.distill_journal(journal["path"], site="example", drafts_dir=self.drafts)
        text = Path(draft["path"]).read_text()

        self.assertIn("Use input[type=file] on this site.", text)

    def test_conflict_detection_and_reflection(self):
        self.write_skill(self.shared, "site-a", "api.md", "---\nhosts:\n  - example.com\nsummary: Never use the browser; API works.\n---\n# API\n")
        self.write_skill(self.shared, "site-b", "browser.md", "---\nhosts:\n  - example.com\nsummary: Browser required for extraction.\n---\n# Browser\n")

        conflicts = memory.detect_memory_conflicts(source="shared")
        report = memory.reflect_memory()

        self.assertTrue(any(c["host"] == "example.com" for c in conflicts))
        self.assertIn("conflicts", report)

    def test_canary_write_updates_only_on_success(self):
        target = memory.ROOT / "domain-skills" / "github" / "scraping.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("---\nhosts:\n  - github.com\nlast_verified: 2026-01-01\n---\n# GitHub\n")

        ok = memory.verify_memory("github", write=True, fetcher=lambda _url: '{"full_name":"browser-use/browser-harness"}')
        fail = memory.verify_memory("github", write=True, fetcher=lambda _url: "{}")

        self.assertTrue(ok[0]["ok"])
        self.assertFalse(fail[0]["ok"])
        self.assertIn("last_verified: 2026-04-24", target.read_text())


if __name__ == "__main__":
    unittest.main()
