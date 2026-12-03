"""Smoke tests for the site generated in public/."""

from html.parser import HTMLParser
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


SITE = Path("public")
ATOM = "{http://www.w3.org/2005/Atom}"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.links = []

    def handle_data(self, data):
        self.text.append(data)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs).get("href"))


def page(path):
    parser = PageParser()
    parser.feed((SITE / path).read_text(encoding="utf-8"))
    return parser


class SiteSmokeTests(unittest.TestCase):
    def test_home_and_navigation(self):
        home = page("index.html")
        self.assertIn("Reflections on Software Engineering", " ".join(home.text))
        self.assertNotIn("Relections on Software Engineering", " ".join(home.text))
        for target in ("blog/", "about/", "projects/", "static/resume.html"):
            self.assertIn(target, home.links)
            output = SITE / target
            if target.endswith("/"):
                output /= "index.html"
            self.assertTrue(output.is_file(), target)

    def test_resume_contains_current_and_previous_roles(self):
        resume = " ".join(page("static/resume.html").text)
        self.assertIn("Product Engineer at OneProject", resume)
        self.assertIn("August 2026 - Present", resume)
        self.assertIn("March 2015 - August 2026", resume)

    def test_feed_has_canonical_links_and_entries(self):
        feed = ET.parse(SITE / "feed.xml").getroot()
        self.assertEqual(feed.tag, ATOM + "feed")
        links = {link.get("rel"): link.get("href") for link in feed.findall(ATOM + "link")}
        self.assertEqual(links.get("self"), "https://www.iwillig.me/feed.xml")
        entries = feed.findall(ATOM + "entry")
        self.assertTrue(entries)
        for entry in entries:
            self.assertTrue(entry.findtext(ATOM + "title"))
            link = entry.find(ATOM + "link")
            self.assertIsNotNone(link)
            self.assertTrue(link.get("href", "").startswith("https://www.iwillig.me/blog/"))


if __name__ == "__main__":
    unittest.main()
