import html
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
CONTENT = ROOT / "content"
LAYOUT = (ROOT / "layout.html").read_text()


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    out = ["<div class=\"table-wrap\"><table><thead><tr>"]
    out += [f"<th>{inline(c)}</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def markdown(text):
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            lang = line[3:].strip()
            block = []
            i += 1
            while not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            body = html.escape("\n".join(block), quote=False)
            if lang == "mermaid":
                out.append(f"<figure class=\"diagram\"><pre class=\"mermaid\">{body}</pre></figure>")
            else:
                out.append(f"<pre><code>{body}</code></pre>")
        elif line.startswith("<"):
            block = []
            while i < len(lines) and lines[i].strip():
                block.append(lines[i])
                i += 1
            out.append("\n".join(block))
        elif m := re.match(r"(#{1,4}) (.*)", line):
            level = len(m.group(1))
            title = m.group(2)
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            out.append(f"<h{level} id=\"{slug}\">{inline(title)}</h{level}>")
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
        elif re.match(r"\s*[-*] ", line):
            out.append(list_block(lines, i))
            while i < len(lines) and (re.match(r"\s*[-*] ", lines[i]) or lines[i].startswith("  ")):
                i += 1
        elif re.match(r"\d+\. ", line):
            items = []
            while i < len(lines) and (re.match(r"\d+\. ", lines[i]) or re.match(r"\s{2,}[-*] ", lines[i])):
                if re.match(r"\d+\. ", lines[i]):
                    items.append([re.sub(r"^\d+\. ", "", lines[i]), []])
                else:
                    items[-1][1].append(re.sub(r"^\s*[-*] ", "", lines[i]))
                i += 1
            parts = []
            for text, sub in items:
                nested = "<ul>" + "".join(f"<li>{inline(s)}</li>" for s in sub) + "</ul>" if sub else ""
                parts.append(f"<li>{inline(text)}{nested}</li>")
            out.append("<ol>" + "".join(parts) + "</ol>")
        elif line.startswith("> "):
            block = []
            while i < len(lines) and lines[i].startswith(">"):
                block.append(lines[i][1:].strip())
                i += 1
            out.append(f"<blockquote>{markdown(chr(10).join(block))}</blockquote>")
        else:
            block = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||```|<|\s*[-*] |\d+\. |> )", lines[i]):
                block.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(block))}</p>")
    return "\n".join(out)


def list_block(lines, i):
    items = []
    while i < len(lines) and (re.match(r"\s*[-*] ", lines[i]) or lines[i].startswith("  ")):
        line = lines[i]
        if re.match(r"\s{2,}[-*] ", line):
            items[-1][1].append(re.sub(r"^\s*[-*] ", "", line))
        elif re.match(r"[-*] ", line):
            items.append([line[2:], []])
        else:
            items[-1][0] += " " + line.strip()
        i += 1
    parts = []
    for text, sub in items:
        nested = "<ul>" + "".join(f"<li>{inline(s)}</li>" for s in sub) + "</ul>" if sub else ""
        parts.append(f"<li>{inline(text)}{nested}</li>")
    return "<ul>" + "".join(parts) + "</ul>"


def front_matter(text):
    meta = {}
    if text.startswith("---\n"):
        head, text = text[4:].split("\n---\n", 1)
        for line in head.splitlines():
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, text


def build():
    for source in sorted(CONTENT.rglob("*.md")):
        meta, body = front_matter(source.read_text())
        relative = source.relative_to(CONTENT).with_suffix(".html")
        target = ROOT / meta.get("path", f"projects/{relative}")
        depth = len(target.relative_to(ROOT).parts) - 1
        page = (
            LAYOUT.replace("{{root}}", "../" * depth or "./")
            .replace("{{title}}", html.escape(meta.get("title", "")))
            .replace("{{description}}", html.escape(meta.get("description", "")))
            .replace("{{accent}}", meta.get("accent", "#1f3a5f"))
            .replace("{{body_class}}", meta.get("class", "page"))
            .replace("{{mermaid}}", MERMAID if "```mermaid" in body else "")
            .replace("{{content}}", markdown(body))
        )
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page)
        print(target.relative_to(ROOT))


MERMAID = (
    '<script type="module">import mermaid from '
    '"https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";'
    'mermaid.initialize({startOnLoad:true,theme:"neutral",securityLevel:"strict"});</script>'
)

if __name__ == "__main__":
    build()
