"""Test validation of the generated LLM index and Markdown exports.

The tests build temporary documentation source and site directories, then
exercise the validator directly. They cover selected and excluded sources,
link handling, generated exports, and source coverage failures.
"""

import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / ".github/scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import validate_llm_markdown as validator


class ValidateSiteTest(unittest.TestCase):
    """Verify validation behavior using isolated temporary site fixtures.

    Each test starts with one selected source and one excluded source, along
    with a generated export for the selected source.
    """

    def setUp(self):
        """Create a temporary source tree, site, export, and configuration."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.source = root / "docs"
        self.site = root / "site"
        self.source.mkdir()
        self.site.mkdir()
        (self.source / "guide name.md").write_text("# Guide\n")
        (self.source / "excluded.md").write_text("# Excluded\n")
        export = self.site / "guide name/index.md"
        export.parent.mkdir()
        export.write_text("# Guide\n")
        # Configure a selected page and an explicit exclusion for coverage checks.
        self.config = {
            "plugins": {"llmstxt": {"sections": {"Guide": ["guide name.md"]}}},
            "extra": {"llmstxt": {"excluded_sources": ["excluded.md"]}},
        }

    def validate(self, index):
        """Write an LLM index and validate it against the temporary site."""
        (self.site / "llms.txt").write_text(index)
        validator.validate_site(self.site, "https://example.org/docs/", self.config, self.source)

    def test_selected_reference_link_and_unrelated_missing_links(self):
        """Accept a valid reference link and ignore unrelated broken links.

        The selected export URL intentionally varies in its default port,
        path escaping, query string, and fragment to exercise URL normalization.
        """
        self.validate(
            "[Guide][guide]\n\n"
            "[guide]: https://example.org:443/docs/guide%20name/index.md?x=1#title\n\n"
            "[Missing](missing.md)\n\n![Missing image](missing.png)\n"
        )

    def test_selected_export_must_exist_and_be_linked(self):
        """Reject selected exports that are unlinked or missing from the site.

        Code-formatted text and an encoded slash do not count as links to the
        selected export.
        """
        with self.assertRaisesRegex(validator.ValidationError, "missing from llms.txt"):
            self.validate("`[Guide](guide%20name/index.md)`\n")
        with self.assertRaisesRegex(validator.ValidationError, "missing from llms.txt"):
            self.validate("[Guide](guide%20name%2Findex.md)\n")
        (self.site / "guide name/index.md").unlink()
        with self.assertRaisesRegex(validator.ValidationError, "no generated Markdown export"):
            self.validate("[Guide](guide%20name/index.md)\n")

    def test_excluded_export_must_not_be_linked(self):
        """Reject an index that links to an explicitly excluded source."""
        with self.assertRaisesRegex(validator.ValidationError, "Excluded source is listed"):
            self.validate(
                "[Guide](guide%20name/index.md)\n"
                "[Excluded](excluded/index.md)\n"
            )

    def test_unclassified_source_is_rejected(self):
        """Reject Markdown sources that are neither selected nor excluded."""
        (self.source / "new.md").write_text("# New\n")
        with self.assertRaisesRegex(validator.ValidationError, "new.md"):
            self.validate("[Guide](guide%20name/index.md)\n")

    def test_selected_and_excluded_source_is_rejected(self):
        self.config["extra"]["llmstxt"]["excluded_sources"].append("guide name.md")
        with self.assertRaisesRegex(
            validator.ValidationError, "both selected and excluded: guide name.md"
        ):
            self.validate("[Guide](guide%20name/index.md)\n")

    def test_unmatched_selector_is_rejected(self):
        self.config["plugins"]["llmstxt"]["sections"]["Guide"].append(
            {"missing/*.md": "Missing pages"}
        )
        with self.assertRaisesRegex(validator.ValidationError, "matches no Markdown source"):
            self.validate("[Guide](guide%20name/index.md)\n")

    def test_empty_selected_export_is_rejected(self):
        (self.site / "guide name/index.md").write_text(" \n")
        with self.assertRaisesRegex(validator.ValidationError, "has an empty Markdown export"):
            self.validate("[Guide](guide%20name/index.md)\n")

    def test_full_export_is_rejected(self):
        (self.site / "llms-full.txt").write_text("# Full export\n")
        with self.assertRaisesRegex(validator.ValidationError, "must not contain llms-full.txt"):
            self.validate("[Guide](guide%20name/index.md)\n")


if __name__ == "__main__":
    unittest.main()
