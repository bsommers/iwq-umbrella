"""Unit tests validating JSON Schemas, OpenAPI contract paths, markdown links, and portability."""

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
FORBIDDEN_MARKERS = ("TBD", "TODO", "FIXME", "/home/" + "bill")


class SchemasAndContractsTest(unittest.TestCase):
    def test_json_schemas_valid_and_aligned(self) -> None:
        idea = json.loads((ROOT / "schemas/idea-item.schema.json").read_text(encoding="utf-8"))
        claim = json.loads((ROOT / "schemas/lease-claim.schema.json").read_text(encoding="utf-8"))
        plan = json.loads((ROOT / "schemas/dispatch-plan.schema.json").read_text(encoding="utf-8"))
        event = json.loads((ROOT / "schemas/idea-event.schema.json").read_text(encoding="utf-8"))

        for schema in (idea, claim, plan, event):
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertEqual(schema["type"], "object")
            self.assertIn("required", schema)

        expected_statuses = [
            "pending",
            "leased",
            "planning",
            "building",
            "verifying",
            "awaiting_approval",
            "completed",
            "failed",
            "dead_letter",
            "cancelled",
        ]
        self.assertEqual(idea["properties"]["status"]["enum"], expected_statuses)
        self.assertIn("om1-remote", idea["properties"]["target_profile"]["enum"])
        self.assertIn("om1-remote", plan["properties"]["profile"]["enum"])
        self.assertIn("om1-ssh", plan["properties"]["substrate"]["enum"])

    def test_openapi_endpoints_present(self) -> None:
        openapi_text = (ROOT / "contracts/iwq-openapi.yaml").read_text(encoding="utf-8")
        for path in (
            "/:",
            "/ui/app.css:",
            "/ui/app.js:",
            "/v1/events/stream:",
            "/health:",
            "/v1/ideas:",
            "/v1/ideas/{idea_id}:",
            "/v1/ideas/{idea_id}/events:",
            "/v1/ideas/claim:",
            "/v1/ideas/{idea_id}/heartbeat:",
            "/v1/ideas/{idea_id}/complete:",
            "/v1/ideas/{idea_id}/fail:",
            "/v1/ideas/{idea_id}/cancel:",
            "/v1/reap:",
            "/mcp:",
        ):
            self.assertIn(path, openapi_text, f"Missing OpenAPI endpoint {path}")

    def test_internal_markdown_links_and_hygiene(self) -> None:
        md_files = list(ROOT.glob("*.md")) + list((ROOT / "docs").rglob("*.md"))
        for md in md_files:
            text = md.read_text(encoding="utf-8")
            for marker in FORBIDDEN_MARKERS:
                self.assertNotIn(marker, text, f"Forbidden marker {marker!r} in {md}")
            for match in LINK_RE.finditer(text):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if target.startswith("../"):
                    # Sibling repository pointers are allowed by design
                    continue
                resolved = (md.parent / target).resolve()
                self.assertTrue(resolved.exists(), f"Broken link {target} in {md}")


if __name__ == "__main__":
    unittest.main()
