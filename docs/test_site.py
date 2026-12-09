"""Dependency-free smoke tests for the static NOEMA documentation site."""

from html.parser import HTMLParser
import json
import re
from pathlib import Path
import unittest

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
HTML_PATH = DOCS / "index.html"
CSS_PATH = DOCS / "styles.css"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.local_references = []
        self.titles = []
        self._in_title = False
        self.json_ld = []
        self._in_json_ld = False
        self._json_ld_buffer = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            value = attrs.get(attr)
            if value:
                self.local_references.append(value)
        if tag == "title":
            self._in_title = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_json_ld = True
            self._json_ld_buffer = []
        if tag == "script" and attrs.get("src"):
            raise AssertionError("The documentation site must not load remote scripts.")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_json_ld:
            self.json_ld.append("".join(self._json_ld_buffer))
            self._in_json_ld = False

    def handle_data(self, data):
        if self._in_title:
            self.titles.append(data)
        if self._in_json_ld:
            self._json_ld_buffer.append(data)


class DocumentationSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = HTML_PATH.read_text(encoding="utf-8")
        cls.css = CSS_PATH.read_text(encoding="utf-8")
        cls.parser = SiteParser()
        cls.parser.feed(cls.html)

    def test_document_has_title_and_landmarks(self):
        self.assertIn("NOEMA — An evolving language", "".join(self.parser.titles))
        for landmark in ('<main id="main">', '<nav aria-label="Main navigation">', '<a class="skip-link"'):
            self.assertIn(landmark, self.html)

    def test_required_sections_exist(self):
        for section in ("top", "language", "status", "explore"):
            self.assertIn(section, self.parser.ids)

    def test_local_assets_and_document_links_resolve(self):
        for reference in self.parser.local_references:
            if reference.startswith(("#", "https://", "http://", "mailto:", "data:")):
                continue
            path = reference.split("#", 1)[0].split("?", 1)[0]
            if not path:
                continue
            resolved = (DOCS / path).resolve()
            self.assertTrue(resolved.is_relative_to(ROOT), f"Reference escapes repository: {reference}")
            self.assertTrue(resolved.exists(), f"Missing local reference: {reference}")

    def test_fragment_links_resolve(self):
        for reference in self.parser.local_references:
            if reference.startswith("#"):
                self.assertIn(reference[1:], self.parser.ids, f"Missing fragment target: {reference}")

    def test_structured_metadata_is_valid_json(self):
        self.assertTrue(self.parser.json_ld, "Expected embedded JSON-LD metadata.")
        for block in self.parser.json_ld:
            json.loads(block)

    def test_accessibility_and_responsive_styles_are_present(self):
        self.assertIn('name="description"', self.html)
        self.assertIn('name="viewport"', self.html)
        self.assertIn("prefers-reduced-motion", self.css)
        self.assertIn("@media (max-width: 760px)", self.css)
        self.assertIn(":focus", self.css)

    def test_no_remote_script_or_font_dependencies(self):
        self.assertNotIn("<script src=", self.html.lower())
        self.assertNotIn("@import", self.css.lower())
        self.assertNotIn("fonts.googleapis.com", self.html.lower() + self.css.lower())

    def test_key_markdown_documents_have_valid_local_links(self):
        documents = (
            ROOT / "README.md",
            ROOT / "architecture" / "README.md",
            ROOT / "architecture" / "ECOSYSTEM_MODEL.md",
            ROOT / "research" / "README.md",
            DOCS / "README.md",
        )
        link_pattern = re.compile(r"!??\\[[^\\]]*\\]\\(([^)]+)\\)")
        for document in documents:
            markdown = document.read_text(encoding="utf-8")
            for target in link_pattern.findall(markdown):
                target = target.strip().split(" ", 1)[0].strip("<>")
                if target.startswith(("#", "https://", "http://", "mailto:")):
                    continue
                path = target.split("#", 1)[0].split("?", 1)[0]
                if not path:
                    continue
                resolved = (document.parent / path).resolve()
                self.assertTrue(
                    resolved.is_relative_to(ROOT),
                    f"Markdown link escapes repository in {document}: {target}",
                )
                self.assertTrue(
                    resolved.exists(),
                    f"Missing Markdown link in {document}: {target}",
                )



if __name__ == "__main__":
    unittest.main(verbosity=2)
