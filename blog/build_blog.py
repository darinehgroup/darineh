#!/usr/bin/env python3
"""
تبدیل مقالات مارکدان داخل blog/posts/*.md به صفحات استاتیک HTML:
  - blog/<slug>/index.html   (صفحه هر مقاله)
  - blog/index.html          (آرشیو کامل یادداشت‌های فنی)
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
    '<svg class="mark" viewBox="0 0 100 96.76" fill="currentColor" aria-hidden="true">'
    '<path d="M94.47 47.33Q95.99 47.52 97.04 48.38Q98.09 49.24 98.47 50.19Q98.85 51.15 98.85 52.67Q98.85 54.2 90.94 73.57Q83.02 92.94 81.3 94.47Q79.58 95.99 77.48 96.37Q75.38 96.76 73.47 96.09Q71.56 95.42 64.6 91.98Q57.63 88.55 55.82 87.6Q54.01 86.64 53.15 85.59Q52.29 84.54 52.19 83.11Q52.1 81.68 52.48 79.39Q52.86 77.1 54.01 73.66Q55.15 70.23 56.58 67.46Q58.02 64.69 58.87 63.45Q59.73 62.21 62.31 59.73Q64.89 57.25 67.27 55.63Q69.66 54.01 73.66 52.19Q77.67 50.38 81.97 49.24Q86.26 48.09 89.5 47.71Q92.75 47.33 92.84 47.23Z"/>'
    '<path d="M10.11 47.9Q14.89 48.66 20.32 50.38Q25.76 52.1 28.91 53.82Q32.06 55.53 34.83 57.82Q37.6 60.11 39.31 62.4Q41.03 64.69 42.84 68.42Q44.66 72.14 45.8 76.62Q46.95 81.11 46.95 82.44Q46.95 83.78 46.37 84.83Q45.8 85.88 41.98 88.07Q38.17 90.27 31.68 93.42Q25.19 96.56 22.9 96.56Q20.61 96.56 19.18 95.71Q17.75 94.85 16.7 93.32Q15.65 91.79 8.49 73.66Q1.34 55.53 1.34 52.67Q1.34 49.81 2.1 48.95Q2.86 48.09 4.01 47.71Q5.15 47.33 5.25 47.23Z"/>'
    '<path d="M56.68 0Q58.4 0 60.31 0.86Q62.21 1.72 79.01 15.17Q95.8 28.63 97.14 30.06Q98.47 31.49 99.14 33.11Q99.81 34.73 99.9 36.35Q100 37.98 99.24 39.69Q98.47 41.41 97.42 42.08Q96.37 42.75 95.13 42.94Q93.89 43.13 84.64 43.03Q75.38 42.94 71.95 42.08Q68.51 41.22 65.27 39.22Q62.02 37.21 60.02 35.11Q58.02 33.02 56.87 30.73Q55.73 28.44 54.29 23.38Q52.86 18.32 52.29 10.69Q51.72 3.05 52.67 1.81Q53.63 0.57 54.2 0.38Q54.77 0.19 54.87 0.1Z"/>'
    '<path d="M42.65 0Q44.47 0 45.42 0.57Q46.37 1.15 46.95 2.19Q47.52 3.24 47.52 5.82Q47.52 8.4 46.95 13.17Q46.37 17.94 45.23 22.61Q44.08 27.29 42.37 30.44Q40.65 33.59 39.5 35.02Q38.36 36.45 35.4 38.45Q32.44 40.46 29.2 41.6Q25.95 42.75 15.55 42.94Q5.15 43.13 3.63 42.65Q2.1 42.18 1.43 41.51Q0.76 40.84 0.38 39.89Q0 38.93 0 37.12Q0 35.31 0.76 33.4Q1.53 31.49 3.05 29.77Q4.58 28.05 19.27 16.03Q33.97 4.01 37.31 2.1Q40.65 0.19 40.74 0.1Z"/>'
    '</svg>'
)

SVG_WORDMARK = (
    '<svg class="wordmark" viewBox="0 0 100 41.27" fill="currentColor" fill-rule="evenodd" aria-hidden="true">'
    '<path d="M71.98 0Q74.8 0 75.02 0.13Q75.24 0.26 75.33 0.56Q75.41 0.87 75.37 16.03Q75.33 31.19 75.24 31.28Q75.15 31.36 72.15 31.36Q69.16 31.36 69.03 31.28Q68.9 31.19 68.85 16.94Q68.81 2.69 68.85 1.43Q68.9 0.17 68.98 0.13Q69.07 0.09 69.11 0.04ZM34.36 7.3Q35.27 7.38 36.01 7.95Q36.75 8.51 37.05 9.25Q37.36 9.99 37.36 10.56Q37.36 11.12 37.14 11.77Q36.92 12.42 36.36 12.95Q35.79 13.47 35.1 13.68Q34.4 13.9 33.41 13.73Q32.41 13.55 31.75 12.99Q31.1 12.42 30.84 11.64Q30.58 10.86 30.67 10.12Q30.76 9.38 31.36 8.64Q31.97 7.91 32.67 7.6Q33.36 7.3 33.41 7.25ZM17.12 10.6Q21.63 10.69 21.72 16.03Q21.81 21.37 22.11 22.15Q22.42 22.94 22.89 23.5Q23.37 24.07 24.5 24.59Q25.63 25.11 26.67 24.98Q27.72 24.85 28.58 24.24Q29.45 23.63 29.8 23.11Q30.15 22.59 30.41 21.68Q30.67 20.76 30.67 18.94Q30.67 17.12 31.71 17.03Q32.75 16.94 34.93 16.94Q37.1 16.94 37.19 17.03Q37.27 17.12 37.4 19.55Q37.53 21.98 37.84 22.59Q38.14 23.2 38.84 23.85Q39.53 24.5 40.49 24.8Q41.44 25.11 42.14 25.07Q42.83 25.02 43.48 24.76Q44.14 24.5 44.87 23.76Q45.61 23.02 45.96 22.02Q46.31 21.03 46.35 16.29Q46.39 11.56 49.52 11.51Q52.65 11.47 52.74 11.51Q52.82 11.56 52.87 12.42Q52.91 13.29 52.87 17.68Q52.82 22.07 52.43 23.46Q52.04 24.85 51 26.46Q49.96 28.06 48.74 29.02Q47.52 29.97 46.7 30.36Q45.87 30.76 44.61 31.06Q43.35 31.36 41.96 31.36Q40.57 31.36 39.53 31.19Q38.49 31.02 37.1 30.36Q35.71 29.71 34.84 28.97Q33.97 28.24 33.23 28.84Q32.49 29.45 31.58 29.97Q30.67 30.5 29.11 30.93Q27.54 31.36 26.11 31.36Q24.67 31.36 23.76 31.19Q22.85 31.02 21.59 30.45Q20.33 29.89 19.33 29.15Q18.33 28.41 17.33 29.15Q16.33 29.89 14.55 30.58Q12.77 31.28 10.99 31.32Q9.21 31.36 7.69 30.93Q6.17 30.5 4.91 29.71Q3.65 28.93 3 28.28Q2.35 27.63 1.56 26.37Q0.78 25.11 0.39 23.59Q0 22.07 0 20.85Q0 19.64 0.13 18.9Q0.26 18.16 0.78 16.99Q1.3 15.81 1.78 15.12Q2.26 14.42 3.78 13.12Q5.3 11.82 6.86 11.25Q8.43 10.69 10.47 10.64Q12.51 10.6 12.55 10.56ZM87.84 10.51Q90.53 10.51 91.62 10.77Q92.7 11.03 94.22 11.82Q95.74 12.6 97 13.86Q98.26 15.12 98.74 15.94Q99.22 16.77 99.48 17.51Q99.74 18.25 99.87 18.9Q100 19.55 100 21.07Q100 22.59 99.61 24.02Q99.22 25.46 98.31 26.85Q97.39 28.24 96.31 29.11Q95.22 29.97 94.35 30.36Q93.48 30.76 92.31 31.06Q91.14 31.36 87.92 31.41Q84.71 31.45 81.89 31.32Q79.06 31.19 79.02 28.19Q78.97 25.2 84.54 25.15Q90.1 25.11 90.62 24.98Q91.14 24.85 91.75 24.46Q92.35 24.07 92.79 23.54Q93.22 23.02 93.35 22.68Q93.48 22.33 93.53 21.24Q93.57 20.16 93.44 19.77Q93.31 19.37 93.01 18.9Q92.7 18.42 92.14 17.94Q91.57 17.46 90.7 17.2Q89.83 16.94 85.32 16.9Q80.8 16.85 80.8 13.77Q80.8 10.69 82.93 10.64Q85.06 10.6 85.1 10.56ZM61.42 11.47Q64.21 11.47 64.38 11.56Q64.55 11.64 64.55 21.2Q64.55 30.76 64.16 32.23Q63.77 33.71 62.99 35.06Q62.21 36.4 61.64 36.97Q61.08 37.53 59.43 38.44Q57.78 39.36 54.43 40.14Q51.09 40.92 50.7 40.88Q50.3 40.83 50.3 38.01Q50.3 35.19 50.39 34.97Q50.48 34.75 53.13 33.93Q55.78 33.1 56.43 32.54Q57.08 31.97 57.47 31.15Q57.86 30.32 57.95 29.84Q58.04 29.37 58.08 20.5Q58.12 11.64 58.34 11.6Q58.56 11.56 58.6 11.51ZM42.35 35.01Q42.83 35.01 43.31 35.19Q43.79 35.36 44.27 35.75Q44.74 36.14 44.96 36.53Q45.18 36.92 45.22 38.01Q45.26 39.1 44.87 39.75Q44.48 40.4 43.74 40.79Q43.01 41.18 42.35 41.18Q41.7 41.18 41.14 40.92Q40.57 40.66 40.1 40.18Q39.62 39.7 39.44 38.88Q39.27 38.05 39.4 37.4Q39.53 36.75 39.97 36.19Q40.4 35.62 41.09 35.36Q41.79 35.1 41.83 35.06ZM35.71 35.19Q36.66 35.27 37.45 35.93Q38.23 36.58 38.4 37.1Q38.58 37.62 38.58 38.1Q38.58 38.58 38.14 39.44Q37.71 40.31 37.05 40.75Q36.4 41.18 35.71 41.23Q35.01 41.27 34.49 41.09Q33.97 40.92 33.45 40.44Q32.93 39.97 32.67 39.31Q32.41 38.66 32.49 37.84Q32.58 37.01 33.15 36.27Q33.71 35.53 34.19 35.36Q34.67 35.19 34.71 35.14ZM12.38 17.03Q14.77 17.03 14.9 17.12Q15.03 17.2 15.03 19.33Q15.03 21.46 14.64 22.42Q14.25 23.37 13.29 24.07Q12.34 24.76 11.12 24.89Q9.9 25.02 9.17 24.76Q8.43 24.5 7.78 23.85Q7.12 23.2 6.82 22.33Q6.52 21.46 6.65 20.42Q6.78 19.37 7.52 18.51Q8.25 17.64 9.08 17.38Q9.9 17.12 9.95 17.07Z"/>'
    '</svg>'
)

# تم ذخیره‌شده در صفحهٔ اصلی (یا تنظیم سیستم) پیش از رندر اعمال می‌شود
THEME_INIT = """<script>
    (function () {
      var saved = null;
      try { saved = localStorage.getItem("theme"); } catch (e) {}
      var dark = saved ? saved === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      document.documentElement.dataset.theme = dark ? "dark" : "light";
    })();
  </script>"""

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_digits(value: str) -> str:
    return value.translate(FA_DIGITS)


def render_shell(*, title: str, description: str, root: str, back_href: str, back_label: str, main: str, foot_links: str) -> str:
    """قاب مشترک همهٔ صفحات یادداشت‌ها: سربرگ، ستون محتوا و پانویس."""
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="icon" type="image/png" href="{root}assets/favicon.png">
  {THEME_INIT}
  <link rel="stylesheet" href="{root}blog/blog.css">
</head>
<body>
  <header class="site-head">
    <div class="wrap head-row">
      <a href="{root}" class="logo" aria-label="دارینه، صفحهٔ اصلی">
        {SVG_MARK}
        {SVG_WORDMARK}
      </a>
      <a href="{back_href}" class="back-link">{back_label}</a>
    </div>
  </header>

  <main class="page">
{main}
  </main>

  <footer class="site-foot">
    <div class="wrap foot-row">
      <span>© ۱۴۰۵ شرکت توسعه و نوآوری دارینه</span>
      <nav class="foot-links" aria-label="پیوندها">
{foot_links}
      </nav>
    </div>
  </footer>
</body>
</html>
"""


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
    main = f"""    <article>
      <header class="article-head">
        <p class="article-meta">
          <span>{fa_digits(html.escape(post["date"]))}</span>
          <span>{html.escape(post["tag"])}</span>
        </p>
        <h1>{html.escape(post["title"])}</h1>
        {summary_html}
      </header>

      <div class="article-body">
        {body_html}
      </div>
    </article>"""
    return render_shell(
        title=f'{html.escape(post["title"])} — یادداشت‌های فنی دارینه',
        description=html.escape(post["summary"]),
        root="../../",
        back_href="../",
        back_label="همهٔ یادداشت‌ها",
        main=main,
        foot_links="""        <a href="../../">صفحهٔ اصلی</a>
        <a href="../">یادداشت‌های فنی</a>
        <a href="mailto:info@darineh.com">تماس</a>""",
    )


def render_archive_page(posts: list) -> str:
    rows = "\n".join(
        f"""        <li class="note">
          <a class="note-link" href="./{p["slug"]}/">
            <div class="note-meta">
              <span>{fa_digits(html.escape(p["date"]))}</span>
              <span>{html.escape(p["tag"])}</span>
            </div>
            <div>
              <h2 class="note-title">{html.escape(p["title"])}</h2>
              {f'<p class="note-summary">{html.escape(p["summary"])}</p>' if p["summary"] else ""}
            </div>
          </a>
        </li>"""
        for p in posts
    )
    listing = f"""      <ul class="notes">
{rows}
      </ul>""" if posts else '      <p class="notes-empty">هنوز یادداشتی منتشر نشده است.</p>'
    main = f"""    <header class="page-head">
      <h1>یادداشت‌های فنی</h1>
      <p>گزارش‌های ساخت، تصمیم‌های معماری و یادداشت‌های تیم مهندسی دارینه.</p>
    </header>

{listing}"""
    return render_shell(
        title="یادداشت‌های فنی — دارینه",
        description="یادداشت‌های فنی، معماری نرم‌افزار و گزارش‌های ساخت محصولات در استودیو دارینه.",
        root="../",
        back_href="../",
        back_label="صفحهٔ اصلی",
        main=main,
        foot_links="""        <a href="../">صفحهٔ اصلی</a>
        <a href="https://github.com/darinehgroup" target="_blank" rel="noopener">گیت‌هاب</a>
        <a href="mailto:info@darineh.com">تماس</a>""",
    )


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
