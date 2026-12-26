#!/usr/bin/env python3
"""
preview_github.py — GitHub-accurate README preview.

Downloads all external images once and embeds them as base64 data URIs
so the preview works fully offline after the first run.
Local SVG assets are also embedded.

Run from the repo root:
    python scripts/preview_github.py
"""
import base64, hashlib, pathlib, re, html as htmllib, urllib.request, time, sys

ROOT   = pathlib.Path(__file__).parent.parent
README = ROOT / "README.md"
DEST   = ROOT / "preview_github.html"
CACHE  = ROOT / "scripts" / ".img_cache"
CACHE.mkdir(exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
    "Referer": "https://github.com/",
}

MIME = {
    ".svg":  "image/svg+xml",
    ".png":  "image/png",
    ".gif":  "image/gif",
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}

def guess_mime(url: str, data: bytes) -> str:
    # SVG detection by content
    if data[:5] in (b"<?xml", b"<svg ") or b"<svg" in data[:64]:
        return "image/svg+xml"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:2] == b"\xff\xd8":
        return "image/jpeg"
    # fallback from URL extension
    ext = pathlib.Path(url.split("?")[0]).suffix.lower()
    return MIME.get(ext, "image/png")

def fetch(url: str) -> bytes | None:
    key  = hashlib.md5(url.encode()).hexdigest()
    cached = CACHE / key
    if cached.exists():
        return cached.read_bytes()
    print(f"  fetch {url[:80]}", end=" ", flush=True)
    for attempt in range(3):
        try:
            req  = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as r:
                data = r.read()
            cached.write_bytes(data)
            print(f"({len(data)//1024}KB)")
            return data
        except Exception as e:
            if attempt < 2:
                time.sleep(1.5)
            else:
                print(f"FAIL: {e}")
                return None

def to_data_uri(url: str) -> str:
    """Return a data: URI for the image, or the original URL on failure."""
    # local file?
    if not url.startswith("http"):
        p = ROOT / url
        if p.exists():
            data = p.read_bytes()
            mime = guess_mime(url, data)
            return f"data:{mime};base64,{base64.b64encode(data).decode()}"
        return url
    data = fetch(url)
    if data is None:
        return url
    mime = guess_mime(url, data)
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"

# ── GitHub-accurate CSS ───────────────────────────────────────────────────────
GITHUB_CSS = """
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  background: #0d1117;
  color: #c9d1d9;
  font-family: -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;
  font-size: 16px; line-height: 1.5;
  max-width: 860px; margin: 24px auto; padding: 0 16px 60px;
}
.notice {
  background: #161b22; border-left: 3px solid #7c3aed;
  color: #6e7681; font-size: 12px; padding: 8px 14px;
  margin-bottom: 16px; border-radius: 0 4px 4px 0;
}
.gh-card {
  background: #0d1117; border: 1px solid #30363d;
  border-radius: 6px; padding: 32px 36px 40px;
}
h1,h2,h3,h4 {
  color: #e6edf3; font-weight: 600;
  margin: 24px 0 12px; padding-bottom: 6px;
  border-bottom: 1px solid #30363d; line-height: 1.3;
}
h1{font-size:2em} h2{font-size:1.5em} h3{font-size:1.25em;border-bottom:none}
p  { margin: 10px 0; }
hr { border: none; border-top: 1px solid #30363d; margin: 24px 0; }
ul,ol { padding-left: 2em; margin: 8px 0; }
li { margin: 4px 0; }
strong { color: #e6edf3; font-weight: 600; }
em { font-style: italic; }
blockquote {
  border-left: 4px solid #30363d; color: #8b949e;
  padding: 4px 16px; margin: 12px 0;
}
code {
  background: #161b22; border: 1px solid #30363d; border-radius: 6px;
  font-family: ui-monospace,SFMono-Regular,Consolas,monospace;
  font-size: .85em; padding: 2px 6px; color: #c9d1d9;
}
pre {
  background: #161b22; border: 1px solid #30363d; border-radius: 6px;
  font-family: ui-monospace,SFMono-Regular,Consolas,monospace;
  font-size: 13px; line-height: 1.6; overflow-x: auto;
  padding: 16px; margin: 12px 0; color: #c9d1d9;
}
pre code { background:none; border:none; padding:0; font-size:inherit; }
a { color: #58a6ff; text-decoration: none; }
a:hover { text-decoration: underline; }
img { max-width: 100%; vertical-align: middle; }
table {
  border-collapse: collapse; width: 100%; margin: 12px 0;
  display: block; overflow-x: auto;
}
th,td {
  border: 1px solid #30363d; padding: 6px 13px;
  text-align: left; vertical-align: middle;
}
thead tr,tr:nth-child(even) { background: #161b22; }
[align="center"] { text-align: center; }
[align="left"]   { text-align: left; }
[align="right"]  { text-align: right; }
samp { font-family: ui-monospace,monospace; }
"""

# ── Markdown → HTML ───────────────────────────────────────────────────────────

def inline(text: str) -> str:
    # images before links
    def repl_img(m):
        src = to_data_uri(m.group(2))
        alt = htmllib.escape(m.group(1))
        # preserve width attribute if present in surrounding context — not possible
        # from inline, so just emit the img
        return f'<img src="{src}" alt="{alt}">'
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', repl_img, text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
                  lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', text)
    text = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', text)
    text = re.sub(r'\*\*(.+?)\*\*',     r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*',         r'<em>\1</em>', text)
    text = re.sub(r'`([^`]+)`',         r'<code>\1</code>', text)
    return text


def rewrite_src(tag: str) -> str:
    """Replace src= and srcset= inside an HTML tag with data URIs."""
    def _src(m):
        url = m.group(1)
        if url.startswith("data:"):
            return m.group(0)
        return f'src="{to_data_uri(url)}"'

    def _srcset(m):
        # srcset may have multiple entries separated by comma; each entry is
        # "url [descriptor]". We only care about the url part.
        entries = m.group(1).split(",")
        new_entries = []
        for entry in entries:
            parts = entry.strip().split()
            if parts:
                parts[0] = to_data_uri(parts[0])
            new_entries.append(" ".join(parts))
        return f'srcset="{", ".join(new_entries)}"'

    tag = re.sub(r'src="([^"]+)"',    _src,    tag)
    tag = re.sub(r"src='([^']+)'",
                 lambda m: f'src="{to_data_uri(m.group(1))}"', tag)
    tag = re.sub(r'srcset="([^"]+)"', _srcset, tag)
    return tag


def clean_attrs(tag: str) -> str:
    """Remove class=, style=, id= (GitHub strips them)."""
    tag = re.sub(r'\s+(?:class|style|id)=["\'][^"\']*["\']', '', tag)
    return tag


def process_html_line(line: str) -> str:
    """Rewrite src/srcset in a raw HTML line, clean forbidden attrs."""
    line = clean_attrs(line)
    line = rewrite_src(line)
    return line


def md_to_html(md: str) -> str:
    lines    = md.split("\n")
    out      = []
    i        = 0
    in_table = False

    while i < len(lines):
        line = lines[i]
        raw  = line.rstrip()
        stripped = raw.strip()

        # fenced code block
        if raw.startswith("```"):
            lang = raw[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].rstrip().startswith("```"):
                code_lines.append(htmllib.escape(lines[i]))
                i += 1
            out.append(f'<pre><code class="language-{htmllib.escape(lang)}">' +
                       "\n".join(code_lines) + "</code></pre>")
            i += 1
            continue

        # hr
        if re.match(r'^-{3,}$', stripped) or re.match(r'^\*{3,}$', stripped):
            if in_table:
                out.append("</table>"); in_table = False
            out.append("<hr>")
            i += 1
            continue

        # heading
        m = re.match(r'^(#{1,4})\s+(.*)', raw)
        if m:
            level = len(m.group(1))
            text  = inline(m.group(2))
            out.append(f"<h{level}>{text}</h{level}>")
            i += 1
            continue

        # raw HTML line
        if stripped.startswith("<"):
            if in_table and not stripped.startswith("<tr") and not stripped.startswith("<td") and not stripped.startswith("<th"):
                out.append("</table>"); in_table = False
            out.append(process_html_line(stripped))
            i += 1
            continue

        # table row
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped[1:-1].split("|")]
            if all(re.match(r'^:?-+:?$', c) for c in cells if c):
                i += 1
                continue
            if not in_table:
                out.append('<table>'); in_table = True
            td_parts = "".join(f"<td>{inline(c)}</td>" for c in cells)
            out.append(f"<tr>{td_parts}</tr>")
            i += 1
            continue
        else:
            if in_table:
                out.append("</table>"); in_table = False

        # blockquote
        if stripped.startswith("> "):
            out.append(f"<blockquote><p>{inline(stripped[2:])}</p></blockquote>")
            i += 1
            continue

        # unordered list
        if re.match(r'^[-*]\s', stripped):
            items = []
            while i < len(lines) and re.match(r'^[-*]\s', lines[i].strip()):
                items.append(f"<li>{inline(lines[i].strip()[2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # blank
        if not stripped:
            i += 1
            continue

        # paragraph
        out.append(f"<p>{inline(stripped)}</p>")
        i += 1

    if in_table:
        out.append("</table>")
    return "\n".join(out)


# ── build ─────────────────────────────────────────────────────────────────────

print("Building GitHub-accurate preview (downloading images)...")
body = md_to_html(README.read_text(encoding="utf-8"))

PAGE = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="color-scheme" content="dark">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GitHub Preview — AngelJeremiasAvellaneda</title>
<style>{GITHUB_CSS}</style>
</head>
<body>
<div class="notice">
  <strong>GitHub-accurate preview</strong> — imágenes embebidas como base64.
  Sin CSS personalizado, solo lo que GitHub renderiza.
  Primera vez tarda ~30s descargando; las siguientes son instantáneas (caché local).
</div>
<div class="gh-card">
{body}
</div>
</body>
</html>
"""

DEST.write_text(PAGE, encoding="utf-8")
print(f"\nwrote {DEST}  ({DEST.stat().st_size//1024} KB)")
