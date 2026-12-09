#!/usr/bin/env python3
"""Render the restricted public Markdown handbook using only Python stdlib."""
from pathlib import Path
import html
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "handbook"
DEST = ROOT / "ui" / "public" / "handbook"
ASSETS = ROOT / "tools" / "handbook_assets"

def inline(text):
    # Escape user-authored text; allow only HTTP(S) links and inline code.
    pattern = re.compile(r'(\x60[^\x60]+\x60|\[[^\]]+\]\(https?://[^\s)]+\)|\*\*[^*]+\*\*)')
    out = []
    end = 0
    for m in pattern.finditer(text):
        out.append(html.escape(text[end:m.start()]))
        token = m.group()
        if token.startswith(chr(96)):
            out.append("<code>" + html.escape(token[1:-1]) + "</code>")
        elif token.startswith("**"):
            out.append("<strong>" + html.escape(token[2:-2]) + "</strong>")
        else:
            label, url = token[1:-1].split("](", 1)
            out.append('<a href="' + html.escape(url, quote=True) + '" target="_blank" rel="noopener noreferrer">' + html.escape(label) + "</a>")
        end = m.end()
    out.append(html.escape(text[end:]))
    return "".join(out)

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def render(source, prefix):
    lines = source.splitlines()
    result, headings = [], []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith(chr(96)*3):
            i += 1
            block = []
            while i < len(lines) and not lines[i].startswith(chr(96)*3):
                block.append(lines[i])
                i += 1
            if i == len(lines):
                raise ValueError("Unclosed code fence in " + prefix)
            result.append("<pre><code>" + html.escape("\n".join(block)) + "</code></pre>")
            i += 1
            continue
        heading = re.match(r"^(#{1,4}) (.+)$", line)
        if heading:
            level = min(4, len(heading[1])+1)
            title = heading[2]
            ident = prefix + "-" + slug(title)
            if any(h[0] == ident for h in headings):
                raise ValueError("Duplicate heading: " + ident)
            headings.append((ident,title))
            result.append(f'<h{level} id="{ident}">{inline(title)}</h{level}>')
            i += 1
            continue
        if line.startswith("|") and i+1 < len(lines) and re.fullmatch(r"[| :\-]+", lines[i+1]):
            def cells(row):
                return [inline(c.strip()) for c in row.strip().strip("|").split("|")]
            headers = cells(line)
            result.append("<div class='table-scroll'><table><thead><tr>"+"".join("<th scope='col'>"+c+"</th>" for c in headers)+"</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                row = cells(lines[i])
                if len(row) != len(headers):
                    raise ValueError("Invalid table row in " + prefix)
                result.append("<tr>"+"".join("<td>"+c+"</td>" for c in row)+"</tr>")
                i += 1
            result.append("</tbody></table></div>")
            continue
        bullet = re.match(r"^(- |\d+\. )", line)
        if bullet:
            ordered = bullet[1] != "- "
            tag = "ol" if ordered else "ul"
            result.append("<"+tag+">")
            while i < len(lines):
                m = re.match(r"^(- |\d+\. )(.*)$", lines[i])
                if not m or (m[1] != "- ") != ordered:
                    break
                result.append("<li>"+inline(m[2])+"</li>")
                i += 1
            result.append("</"+tag+">")
            continue
        paragraph = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|[-] |\d+\. |\|)", lines[i]) and not lines[i].startswith(chr(96)*3):
            paragraph.append(lines[i])
            i += 1
        result.append("<p>"+inline(" ".join(paragraph))+"</p>")
    return "\n".join(result), headings

def build():
    chapters = []
    for path in sorted(SOURCE.glob("[0-9][0-9]-*.md")):
        source = path.read_text(encoding="utf-8")
        first, _, body = source.partition("\n")
        if not first.startswith("# "):
            raise ValueError("Missing chapter title: " + str(path))
        title = first[2:].strip()
        ident = path.stem
        content, headings = render(body, ident)
        chapters.append((ident,title,content,headings))
    if not chapters:
        raise ValueError("No handbook chapters")
    DEST.mkdir(parents=True, exist_ok=True)
    nav = "\n".join(f'<li><a href="#{ident}">{html.escape(title)}</a></li>' for ident,title,_,_ in chapters)
    articles = "\n".join(f'<article id="{ident}"><h2>{html.escape(title)}</h2>{content}</article>' for ident,title,content,_ in chapters)
    template = (ASSETS/"index.html").read_text(encoding="utf-8")
    (DEST/"index.html").write_text(template.replace("<!--NAV-->",nav).replace("<!--ARTICLES-->",articles),encoding="utf-8")
    for name in ("style.css","search.js"):
        shutil.copyfile(ASSETS/name,DEST/name)
    print(f"Rendered {len(chapters)} chapters into {DEST}")

if __name__ == "__main__":
    build()
