#!/usr/bin/env python3
"""
تبدیل مقالات مارکدان داخل blog/posts/*.md به صفحات استاتیک HTML:
  - blog/<slug>/index.html   (صفحه هر مقاله)
  - blog/index.html          (آرشیو کامل لاگ استودیو)
  - blog/posts.js            (داده خودکار برای صفحه اصلی دارینه)

بدون نیاز به نصب هیچ پکیج خارجی (فقط کتابخانه استاندارد پایتون ۳).
اجرا: python3 blog/build_blog.py
"""
import html
import json
import re
from pathlib import Path

BLOG_DIR = Path(__file__).resolve().parent
POSTS_DIR = BLOG_DIR / "posts"

SVG_MARK = (
    '<svg viewBox="0 0 100 96.76" width="22" height="21" fill="currentColor" aria-hidden="true">'
    '<path d="M94.47 47.33Q95.99 47.52 97.04 48.38Q98.09 49.24 98.47 50.19Q98.85 51.15 98.85 52.67Q98.85 54.2 90.94 73.57Q83.02 92.94 81.3 94.47Q79.58 95.99 77.48 96.37Q75.38 96.76 73.47 96.09Q71.56 95.42 64.6 91.98Q57.63 88.55 55.82 87.6Q54.01 86.64 53.15 85.59Q52.29 84.54 52.19 83.11Q52.1 81.68 52.48 79.39Q52.86 77.1 54.01 73.66Q55.15 70.23 56.58 67.46Q58.02 64.69 58.87 63.45Q59.73 62.21 62.31 59.73Q64.89 57.25 67.27 55.63Q69.66 54.01 73.66 52.19Q77.67 50.38 81.97 49.24Q86.26 48.09 89.5 47.71Q92.75 47.33 92.84 47.23Z"/>'
    '<path d="M10.11 47.9Q14.89 48.66 20.32 50.38Q25.76 52.1 28.91 53.82Q32.06 55.53 34.83 57.82Q37.6 60.11 39.31 62.4Q41.03 64.69 42.84 68.42Q44.66 72.14 45.8 76.62Q46.95 81.11 46.95 82.44Q46.95 83.78 46.37 84.83Q45.8 85.88 41.98 88.07Q38.17 90.27 31.68 93.42Q25.19 96.56 22.9 96.56Q20.61 96.56 19.18 95.71Q17.75 94.85 16.7 93.32Q15.65 91.79 8.49 73.66Q1.34 55.53 1.34 52.67Q1.34 49.81 2.1 48.95Q2.86 48.09 4.01 47.71Q5.15 47.33 5.25 47.23Z"/>'
    '<path d="M56.68 0Q58.4 0 60.31 0.86Q62.21 1.72 79.01 15.17Q95.8 28.63 97.14 30.06Q98.47 31.49 99.14 33.11Q99.81 34.73 99.9 36.35Q100 37.98 99.24 39.69Q98.47 41.41 97.42 42.08Q96.37 42.75 95.13 42.94Q93.89 43.13 84.64 43.03Q75.38 42.94 71.95 42.08Q68.51 41.22 65.27 39.22Q62.02 37.21 60.02 35.11Q58.02 33.02 56.87 30.73Q55.73 28.44 54.29 23.38Q52.86 18.32 52.29 10.69Q51.72 3.05 52.67 1.81Q53.63 0.57 54.2 0.38Q54.77 0.19 54.87 0.1Z"/>'
    '<path d="M42.65 0Q44.47 0 45.42 0.57Q46.37 1.15 46.95 2.19Q47.52 3.24 47.52 5.82Q47.52 8.4 46.95 13.17Q46.37 17.94 45.23 22.61Q44.08 27.29 42.37 30.44Q40.65 33.59 39.5 35.02Q38.36 36.45 35.4 38.45Q32.44 40.46 29.2 41.6Q25.95 42.75 15.55 42.94Q5.15 43.13 3.63 42.65Q2.1 42.18 1.43 41.51Q0.76 40.84 0.38 39.89Q0 38.93 0 37.12Q0 35.31 0.76 33.4Q1.53 31.49 3.05 29.77Q4.58 28.05 19.27 16.03Q33.97 4.01 37.31 2.1Q40.65 0.19 40.74 0.1Z"/>'
    '</svg>'
)


def parse_frontmatter(text: str):
    meta = {}
    body = text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            body = parts[2].strip()
    return meta, body


def render_inline(s: str) -> str:
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def md_to_html(md: str) -> str:
    lines = md.splitlines()
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue
        if not line.strip():
            i += 1
            continue
        if re.match(r"^[-*_]{3,}\s*$", line.strip()):
            out.append("<hr>")
            i += 1
            continue
        m = re.match(r"^(#{2,3})\s+(.*)$", line)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{render_inline(m.group(2).strip())}</h{lvl}>")
            i += 1
            continue
        if line.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].startswith(">"):
                q_lines.append(lines[i].lstrip(">").strip())
                i += 1
            out.append(f"<blockquote>{render_inline(' '.join(q_lines))}</blockquote>")
            continue
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i]):
                item_text = re.sub(r"^[-*]\s+", "", lines[i])
                items.append(f"<li>{render_inline(item_text)}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i])
                items.append(f"<li>{render_inline(item_text)}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        p_lines = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,3}\s+|```|>|[-*]\s+|\d+\.\s+|[-*_]{3,}$)", lines[i]):
            p_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(p_lines))}</p>")
    return "\n".join(out)


def render_article_page(post: dict, body_html: str) -> str:
    summary_html = f'<p class="article-summary">{html.escape(post["summary"])}</p>' if post["summary"] else ""
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(post["title"])} — لاگ استودیو دارینه</title>
  <meta name="description" content="{html.escape(post["summary"])}">
  <link rel="icon" type="image/png" href="../../assets/favicon.png">
  <link rel="stylesheet" href="../blog.css">
</head>
<body>
  <div class="chassis">
    <header class="strip">
      <a href="../../" class="brand">
        {SVG_MARK}
        <span>دارینه</span>
        <span class="mono" style="color:var(--muted);font-weight:500">// LOG</span>
      </a>
      <a href="../" class="back-link">← بازگشت به آرشیو لاگ</a>
    </header>

    <div class="sec-bar">
      <span>یادداشت فنی استودیو</span>
      <span class="mono">{html.escape(post["date"])}</span>
    </div>

    <article>
      <header class="article-head">
        <div class="article-meta">
          <span class="log-tag">{html.escape(post["tag"])}</span>
          <span class="mono">{html.escape(post["date"])}</span>
        </div>
        <h1>{html.escape(post["title"])}</h1>
        {summary_html}
      </header>

      <div class="article-body">
        {body_html}
      </div>
    </article>

    <footer>
      <span>© ۱۴۰۵ شرکت توسعه و نوآوری دارینه</span>
      <div class="foot-links mono">
        <a href="../../">HOME</a>
        <a href="../">ARCHIVE</a>
        <a href="mailto:info@darineh.com">CONTACT</a>
      </div>
    </footer>
  </div>
</body>
</html>
"""


def render_archive_page(posts: list) -> str:
    rows = "\n".join(
        f"""      <a class="log-row" href="./{p["slug"]}/">
        <span class="log-date mono">{html.escape(p["date"])}</span>
        <span class="log-tag">{html.escape(p["tag"])}</span>
        <span class="log-title">{html.escape(p["title"])}</span>
        <span class="log-arrow">←</span>
      </a>"""
        for p in posts
    )
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>لاگ استودیو — دارینه</title>
  <meta name="description" content="یادداشت‌های فنی، معماری نرم‌افزار و گزارش‌های ساخت محصولات در استودیو دارینه.">
  <link rel="icon" type="image/png" href="../assets/favicon.png">
  <link rel="stylesheet" href="./blog.css">
</head>
<body>
  <div class="chassis">
    <header class="strip">
      <a href="../" class="brand">
        {SVG_MARK}
        <span>دارینه</span>
        <span class="mono" style="color:var(--muted);font-weight:500">// ENGINEERING LOG</span>
      </a>
      <a href="../" class="back-link">← بازگشت به صفحه اصلی</a>
    </header>

    <section class="archive-head">
      <h1>لاگ استودیو و یادداشت‌های فنی</h1>
      <p>گزارش‌های ساخت، تصمیم‌های معماری و یادداشت‌های تیم مهندسی دارینه.</p>
    </section>

    <div class="sec-bar">
      <span>همه یادداشت‌ها</span>
      <span class="mono">COUNT: {len(posts):02d}</span>
    </div>

    <div class="log-list">
{rows}
    </div>

    <footer>
      <span>© ۱۴۰۵ شرکت توسعه و نوآوری دارینه</span>
      <div class="foot-links mono">
        <a href="../">HOME</a>
        <a href="https://github.com/darinehgroup" target="_blank" rel="noopener">GITHUB</a>
        <a href="mailto:info@darineh.com">CONTACT</a>
      </div>
    </footer>
  </div>
</body>
</html>
"""


def main():
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    posts = []

    for md_file in sorted(POSTS_DIR.glob("*.md")):
        meta, body = parse_frontmatter(md_file.read_text(encoding="utf-8"))
        slug = meta.get("slug") or md_file.stem
        post = {
            "slug": slug,
            "title": meta.get("title", slug),
            "date": meta.get("date", "1405/01/01"),
            "tag": meta.get("tag", "استودیو"),
            "summary": meta.get("summary", ""),
            "url": f"/blog/{slug}/",
        }
        posts.append(post)

        out_dir = BLOG_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            render_article_page(post, md_to_html(body)), encoding="utf-8"
        )

    posts.sort(key=lambda p: p["date"], reverse=True)
    (BLOG_DIR / "index.html").write_text(render_archive_page(posts), encoding="utf-8")

    js_payload = "window.DARINEH_POSTS = " + json.dumps(posts, ensure_ascii=False, indent=2) + ";\n"
    (BLOG_DIR / "posts.js").write_text(js_payload, encoding="utf-8")

    print(f"Built {len(posts)} post(s) -> blog/index.html, blog/posts.js, blog/<slug>/index.html")


if __name__ == "__main__":
    main()
