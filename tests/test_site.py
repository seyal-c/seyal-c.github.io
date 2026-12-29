"""Static checks for the SEYAL website.

These tests guard the claims the page is allowed to make: the trust rule,
the proposed-not-secured pilot, the pricing hypothesis and the labelled
sample figures. They also check structure, anchors, embedded images and
that no secret-like strings ship in the page.
"""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
README = ROOT / "README.md"


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.anchors: list[str] = []
        self.images: list[str] = []
        self.title_parts: list[str] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if attr.get("id"):
            self.ids.add(attr["id"] or "")
        if tag == "a" and (attr.get("href") or "").startswith("#"):
            self.anchors.append((attr["href"] or "")[1:])
        if tag == "img":
            self.images.append(attr.get("src") or "")
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)


class SeyalSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = INDEX.read_text(encoding="utf-8")
        cls.readme = README.read_text(encoding="utf-8")
        cls.parser = PageParser()
        cls.parser.feed(cls.html)
        cls.text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", cls.html))

    def test_title_and_viewport(self) -> None:
        self.assertIn("SEYAL", "".join(self.parser.title_parts))
        self.assertIn('name="viewport"', self.html)
        self.assertIn('lang="en-GB"', self.html)

    def test_trust_rule_wording(self) -> None:
        self.assertIn("SEYAL never holds", self.text)
        self.assertIn("directly from company to NGO", self.text)
        for stage in ("Committed", "Transferred", "Received", "Spent", "Balance"):
            self.assertIn(stage, self.text)

    def test_pilot_is_proposed_not_secured(self) -> None:
        self.assertIn("Proposed targets - not secured yet", self.text)
        self.assertIn("No partners, customers or funding are claimed", self.text)

    def test_pricing_is_hypothesis(self) -> None:
        self.assertIn("Hypothesis", self.text)
        for price in ("£99", "£249", "£499"):
            self.assertIn(price, self.text)

    def test_sample_figures_labelled(self) -> None:
        self.assertIn("Sample project", self.text)
        self.assertIn("Fictional sample", self.text)

    def test_internal_anchors_resolve(self) -> None:
        missing = [a for a in self.parser.anchors if a and a not in self.parser.ids]
        self.assertEqual(missing, [], f"anchors without targets: {missing}")

    def test_images_embedded_no_external_assets(self) -> None:
        self.assertGreaterEqual(len(self.parser.images), 5)
        for src in self.parser.images:
            self.assertTrue(src.startswith("data:image/"), src[:60])
        self.assertNotIn("assets/", self.html)

    def test_no_secret_like_strings(self) -> None:
        patterns = [
            r"ghp_[A-Za-z0-9]{20,}",
            r"github_pat_[A-Za-z0-9_]{20,}",
            r"sk-[A-Za-z0-9]{20,}",
            r"AKIA[A-Z0-9]{16}",
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
            r"(?i)(api[_-]?key|client[_-]?secret|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
        ]
        for pattern in patterns:
            self.assertIsNone(re.search(pattern, self.html), pattern)
            self.assertIsNone(re.search(pattern, self.readme), pattern)

    def test_normal_hyphen_only(self) -> None:
        for name, content in (("index.html", self.html), ("README.md", self.readme)):
            self.assertNotIn("\u2014", content, name)
            self.assertNotIn("\u2013", content, name)

    def test_page_size_reasonable(self) -> None:
        self.assertLess(INDEX.stat().st_size, 2_000_000)

    def test_readme_honest_status(self) -> None:
        self.assertIn("proposed, not secured", self.readme)
        self.assertIn("pricing hypothesis", self.readme)
        self.assertIn("never holds", self.readme)


if __name__ == "__main__":
    unittest.main()
