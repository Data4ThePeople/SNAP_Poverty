"""Pull the five 2025 pages from Prismic (published version) into posts/<slug>/POST.md, in the
slice notation of ~/.claude/d4tp-process/SLICES.md, with their images in posts/<slug>/images/.

Raw documents are saved in data/raw/prismic/<slug>.json. Each POST.md carries prismic_id so the
importer updates the same page. Tableau embeds have no slice notation; they are kept as a
`::: tableau <workbook/sheet>` line to mark where each one sat. Run from the project root.
"""
import json, re, sys, html
from pathlib import Path
import requests

sys.path.insert(0, str(Path.home() / ".claude/d4tp-process"))
from d4tp_env import load_env, get_key

UIDS = ["snap-poverty-initiation", "snap-state-map-viz", "snap-state-box-whisker",
        "snap-county-heat-map", "snap-county-box-whisker"]
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/prismic"; RAW.mkdir(parents=True, exist_ok=True)


def rich(blocks):
    """Prismic rich text -> Markdown."""
    out, prev = [], None
    for b in blocks:
        t, text = b["type"], b.get("text", "")
        opens, closes = {}, {}
        for s in sorted(b.get("spans", []), key=lambda s: (s["start"], -s["end"])):
            if s["type"] == "hyperlink":
                o, c = "[", f"]({s['data'].get('url', '')})"
            elif s["type"] == "strong":
                o = c = "**"
            elif s["type"] == "em":
                o = c = "*"
            else:
                continue
            opens.setdefault(s["start"], []).append(o)
            closes.setdefault(s["end"], []).insert(0, c)
        md = "".join("".join(closes.get(i, [])) + "".join(opens.get(i, [])) + ch for i, ch in enumerate(text))
        md += "".join(closes.get(len(text), []))
        prefix = {"heading1": "## ", "heading2": "## ", "heading3": "### ", "heading4": "#### ",
                  "list-item": "- ", "o-list-item": "1. "}.get(t, "")
        is_list = t in ("list-item", "o-list-item")
        if out and not (is_list and prev in ("list-item", "o-list-item")):
            out.append("")
        out.append(prefix + md)
        if t in ("heading1", "heading2"):
            out += ["", "::: spacer 5px"]
        prev = t
    return "\n".join(out)


def image(img, folder, caption=None):
    url = img["url"]
    name = re.sub(r"^[A-Za-z0-9_-]{16}_", "", url.split("/")[-1].split("?")[0])
    path = folder / "images" / name
    if not path.exists():
        r = requests.get(url.split("?")[0], timeout=120); r.raise_for_status(); path.write_bytes(r.content)
    md = f"![{img.get('alt') or ''}](images/{name})"
    return md + (f"\n*{caption}*" if caption else "")


def convert(doc):
    d, uid = doc["data"], doc["uid"]
    folder = ROOT / "posts" / f"2025-{uid}"; (folder / "images").mkdir(parents=True, exist_ok=True)
    fm = {"title": d.get("page_title"), "subtitle": d.get("page_subtitle"), "slug": uid,
          "prismic_id": doc["id"], "date": d.get("published_date"), "updated": d.get("updated_date"),
          "meta_title": d.get("meta_title"), "description": d.get("meta_description"),
          "keywords": d.get("meta_keywords")}
    if d.get("featured_image", {}).get("url"):
        fm["hero"] = image(d["featured_image"], folder).split("](")[1][:-1]
        fm["hero_alt"] = d["featured_image"].get("alt") or ""
    parts = []
    for s in d.get("slices", []):
        k, p, v = s["slice_type"], s["primary"], s.get("variation", "")
        if k == "paragarph_text":
            parts.append(rich(p["paragraph_text"]))
        elif k == "spacer":
            parts.append(f"::: spacer {p.get('spacer_value') or '20px'}")
        elif k == "divider_dots":
            parts.append("::: divider")
        elif k == "highlited_page_blurb":
            title = p.get("title") or ""
            title = title if isinstance(title, str) else rich(title).lstrip("# ")
            fence = "blurb-full" if "FullWidth" in v else "blurb"
            parts.append(f"::: {fence}{' ' + title if title else ''}\n{rich(p['content'])}\n:::")
        elif k == "blog_body_content_image":
            cap = " ".join(x["text"] for x in (p.get("source_text") or [])) or None
            parts.append(image(p["image"], folder, cap))
        elif k == "image_carousel":
            slides = [image(i["carousel_image"], folder, i.get("carousel_caption")) for i in s["items"]]
            parts.append("::: carousel\n" + "\n\n".join(slides) + "\n:::")
        elif k == "tableau_visualizer":
            raw = html.unescape(" ".join(x["text"] for x in p["tableau_content"]))
            m = re.search(r"name' value='([^']+)'", raw)
            parts.append(f"::: tableau {m.group(1) if m else p.get('tableau_id')}")
        else:
            parts.append(f"<!-- unconverted slice: {k} -->")
    head = "---\n" + "\n".join(f"{k}: {v}" for k, v in fm.items() if v not in (None, "None", "")) + "\n---\n\n"
    (folder / "POST.md").write_text(head + f"# {fm['title']}\n\n" + "\n\n".join(parts) + "\n")
    return folder


load_env()
tok, repo = get_key("PRISMIC_ACCESS_TOKEN"), get_key("PRISMIC_REPO")
base = f"https://{repo}.cdn.prismic.io/api/v2"
master = next(r["ref"] for r in requests.get(base, params={"access_token": tok}, timeout=60).json()["refs"]
              if r.get("isMasterRef"))
for uid in UIDS:
    r = requests.get(base + "/documents/search", timeout=60, params={
        "access_token": tok, "ref": master, "q": f'[[at(my.blog_post.uid,"{uid}")]]'})
    doc = r.json()["results"][0]
    (RAW / f"{uid}.json").write_text(json.dumps(doc, indent=1))
    f = convert(doc)
    print(uid, "->", f.relative_to(ROOT), len(list((f / "images").iterdir())), "images")
