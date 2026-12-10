"""Build the portfolio and its read-only posts for GitHub Pages."""
import argparse
from datetime import date, datetime, time, timezone
from email.utils import format_datetime
from itertools import groupby
import json
from pathlib import Path
import re
from shutil import copy2, copytree
from xml.etree import ElementTree as ET

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
import mistune
import nbformat
from nbconvert import HTMLExporter

ROOT = Path(__file__).resolve().parent
TEMPLATES = Environment(
    loader=FileSystemLoader(ROOT / "templates"),
    autoescape=select_autoescape(),
)
MARKDOWN = mistune.create_markdown(escape=True, plugins=["table", "strikethrough"])


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def collect_posts():
    posts = []
    for folder in sorted((ROOT / "blog").iterdir()):
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", folder.name):
            raise ValueError(f"{folder.name}: use lowercase letters, digits and hyphens")
        metadata = read_json(folder / "post.json")
        sources = [path for path in (folder / "post.md", folder / "post.ipynb") if path.is_file()]
        if len(sources) != 1:
            raise ValueError(f"{folder.name}: expected exactly one post.md or post.ipynb")
        cover = metadata.get("cover", "")
        if cover:
            cover_path = (folder / cover).resolve()
            if not cover_path.is_relative_to(folder) or not cover_path.is_file():
                raise ValueError(f"{folder.name}: cover must be a file in the post folder")
        posts.append({
            **metadata,
            "title": metadata["title"],
            "date": date.fromisoformat(metadata["date"]),
            "url": f"/blog/{folder.name}/",
            "source": sources[0],
            "kind": "Notebook" if sources[0].suffix == ".ipynb" else "Markdown",
        })
    return sorted(posts, key=lambda post: post["date"], reverse=True)


def build(output):
    profile = read_json(ROOT / "content" / "profile.json")
    profile["work"].sort(key=lambda job: job["start"], reverse=True)
    for role in profile["teaching"]:
        notes = ROOT / "content" / "teaching" / f"{role['slug']}.md"
        role["notes"] = Markup(MARKDOWN(notes.read_text(encoding="utf-8")))
    posts = collect_posts()

    def render(path, template, title, section, **context):
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        page = TEMPLATES.get_template(template).render(
            title=title, section=section, profile=profile, **context,
        )
        target.write_text(page, encoding="utf-8")

    copytree(ROOT / "assets", output / "assets", dirs_exist_ok=True)
    (output / ".nojekyll").touch()
    render("index.html", "home.html", profile["name"], "home")
    render("404.html", "404.html", "Page not found", "")
    transcript = Markup(MARKDOWN((ROOT / "content" / "transcript.md").read_text(encoding="utf-8")))
    render("education/index.html", "education.html", "Education", "education", transcript=transcript)
    render("experience/index.html", "experience.html", "Experience", "experience")
    render("education/transcript/index.html", "transcript.html", "Transcript", "education",
           transcript=transcript)
    render("awards/index.html", "awards.html", "Awards", "awards")
    render("books/index.html", "books.html", "Books", "books",
           books=read_json(ROOT / "content" / "books.json"))
    archive = [(month, list(entries)) for month, entries in groupby(
        posts, key=lambda post: post["date"].strftime("%B %Y"),
    )]
    render("blog/index.html", "blog.html", "Blog", "blog", archive=archive)
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{profile['name']} · Blog"
    ET.SubElement(channel, "link").text = "https://mamadmr.github.io/blog/"
    ET.SubElement(channel, "description").text = "Technical notes and notebooks."
    for post in posts:
        item = ET.SubElement(channel, "item")
        url = "https://mamadmr.github.io" + post["url"]
        ET.SubElement(item, "title").text = post["title"]
        ET.SubElement(item, "link").text = url
        ET.SubElement(item, "guid").text = url
        ET.SubElement(item, "description").text = post.get("summary", "")
        published = datetime.combine(post["date"], time.min, tzinfo=timezone.utc)
        ET.SubElement(item, "pubDate").text = format_datetime(published, usegmt=True)
    ET.ElementTree(rss).write(output / "blog" / "feed.xml", encoding="utf-8", xml_declaration=True)
    exporter = HTMLExporter(
        template_name="basic", sanitize_html=True, exclude_input_prompt=True,
        exclude_output_prompt=True,
    )
    for post in posts:
        source = post["source"]
        relative_url = post["url"].strip("/")
        destination = output / relative_url
        destination.mkdir(parents=True, exist_ok=True)
        for asset in source.parent.iterdir():
            if asset.name.startswith(".") or asset.name in {"post.json", "index.html"}:
                continue
            if asset.is_dir():
                copytree(asset, destination / asset.name, dirs_exist_ok=True,
                         ignore=lambda _, names: [name for name in names if name.startswith(".")])
            else:
                copy2(asset, destination / asset.name)

        if source.suffix == ".ipynb":
            notebook = nbformat.read(source, as_version=4)
            body, _ = exporter.from_notebook_node(notebook)
        else:
            body = MARKDOWN(source.read_text(encoding="utf-8-sig"))
        render(f"{relative_url}/index.html", "post.html", post["title"], "blog",
               post=post, body=Markup(body),
               counter_url=f"https://hits.sh/mamadmr.github.io/{relative_url}.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error("output must be an empty directory")
    build(args.output)
    print(f"Built {args.output}")
