"""Smoke checks for required iwq-umbrella documentation, schemas, and scripts."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]

REQUIRED_FILES = [
    "README.md",
    "SPEC.md",
    "AGENTS.md",
    "LICENSE",
    ".gitignore",
    "docs/ARCHITECTURE.md",
    "docs/RESEARCH_DURABLE_QUEUE.md",
    "docs/REPO_SURVEY.md",
    "docs/CONTRACTS.md",
    "docs/GETTING_STARTED.md",
    "docs/UPSTREAM_RECOMMENDATIONS.md",
    "docs/CHECKPOINT.md",
    "docs/CHANGELOG.md",
    "docs/adr/001-sqlite-wal-plus-temporal-adapter.md",
    "docs/adr/002-bilterm-cvm-darkos-dispatch-substrates.md",
    "docs/adr/003-hydradb-lineage-separation.md",
    "schemas/idea-item.schema.json",
    "schemas/lease-claim.schema.json",
    "schemas/dispatch-plan.schema.json",
    "schemas/idea-event.schema.json",
    "contracts/iwq-openapi.yaml",
    "scripts/verify.sh",
]


class RepoLayoutSmokeTest(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        missing = [rel for rel in REQUIRED_FILES if not (ROOT / rel).is_file()]
        self.assertEqual(missing, [], f"Missing required files: {missing}")

    def test_verify_script_executable(self) -> None:
        verify_path = ROOT / "scripts/verify.sh"
        self.assertTrue(verify_path.stat().st_mode & 0o111, "scripts/verify.sh must be executable")


if __name__ == "__main__":
    unittest.main()
