"""Check the shared navigation in the exact files GitHub Pages will deploy."""
from html.parser import HTMLParser
from pathlib import Path
import sys


class MainNavigation(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_navigation = False
        self.links = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "nav":
            self.in_navigation = attributes.get("aria-label") == "Main navigation"
        if tag == "a" and self.in_navigation:
            self.links.append((attributes.get("href"), attributes.get("aria-current")))

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_navigation = False


def check_navigation(output):
    routes = ("/", "/education/", "/experience/", "/blog/", "/books/", "/awards/")
    pages = {
        output / route.lstrip("/") / "index.html": (route, "page") for route in routes
    }
    pages[output / "404.html"] = (None, None)
    pages[output / "education/transcript/index.html"] = ("/education/", "location")
    pages.update({path: ("/blog/", "location") for path in output.glob("blog/*/index.html")})
    for path, (current, status) in pages.items():
        nav = MainNavigation()
        nav.feed(path.read_text(encoding="utf-8"))
        expected = [(route, status if route == current else None) for route in routes]
        if nav.links != expected:
            raise ValueError(f"{path}: expected navigation {expected}, found {nav.links}")
    print(f"Checked navigation on {len(pages)} pages")


if __name__ == "__main__":
    check_navigation(Path(sys.argv[1]))
