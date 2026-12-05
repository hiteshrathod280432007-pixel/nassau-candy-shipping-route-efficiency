"""Convert the generated paper.html into an editable Markdown edition."""
import html, re
from html.parser import HTMLParser

VOID = {"br", "img", "hr", "meta", "link", "input"}

class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "text")
    def __init__(self, tag, attrs=None, parent=None, text=None):
        self.tag = tag; self.attrs = dict(attrs or {}); self.children = []
        self.parent = parent; self.text = text
    def add(self, n): self.children.append(n); n.parent = self
    def classes(self): return (self.attrs.get("class") or "").split()

class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root"); self.cur = self.root; self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "head"):
            self.skip += 1; return
        if self.skip: return
        n = Node(tag, attrs, self.cur)
        self.cur.add(n)
        if tag not in VOID: self.cur = n
    def handle_startendtag(self, tag, attrs):
        if self.skip: return
        self.cur.add(Node(tag, attrs, self.cur))
    def handle_endtag(self, tag):
        if tag in ("style", "script", "head"):
            self.skip = max(0, self.skip - 1); return
        if self.skip: return
        if tag in VOID: return
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root: self.cur = n.parent
    def handle_data(self, data):
        if self.skip: return
        if data.strip():
            self.cur.add(Node("#text", parent=self.cur, text=data))
        else:
            kids = self.cur.children
            if kids and not (kids[-1].tag == "#text" and kids[-1].text.endswith(" ")):
                self.cur.add(Node("#text", parent=self.cur, text=" "))

def inline(node):
    out = []
    def walk(n):
        if n.tag == "#text":
            out.append(n.text.replace("\n", " ")); return
        if n.tag == "br":
            out.append(" "); return
        if n.tag == "img":
            out.append(f"![]({n.attrs.get('src','')})"); return
        if n.tag in ("b", "strong"):
            out.append("**"); [walk(c) for c in n.children]; out.append("**"); return
        if n.tag in ("i", "em"):
            out.append("*"); [walk(c) for c in n.children]; out.append("*"); return
        if n.tag == "a":
            t = "".join(c.text or "" for c in n.children if c.tag == "#text")
            h = n.attrs.get("href", "")
            out.append(f"[{t}]({h})" if h else t); return
        if n.tag == "span" and "badge" in n.classes():
            out.append(f"`{''.join(c.text or '' for c in n.children)}`"); return
        [walk(c) for c in n.children]
    walk(node)
    return re.sub(r"\s+", " ", "".join(out)).strip()

def md_table(node):
    rows = []
    def collect(n):
        if n.tag == "tr":
            cells = []
            def cell(c):
                if c.tag in ("td", "th"):
                    cells.append(re.sub(r"\s+", " ", inline(c)).strip())
                else:
                    [cell(k) for k in c.children]
            [cell(c) for c in n.children]
            if cells: rows.append(cells)
            return
        [collect(c) for c in n.children]
    collect(node)
    if not rows: return []
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    esc = lambda s: s.replace("|", "\\|")
    out = ["| " + " | ".join(esc(c) for c in rows[0]) + " |",
           "|" + "|".join([" --- "] * width) + "|"]
    for r in rows[1:]:
        out.append("| " + " | ".join(esc(c) for c in r) + " |")
    return out

def emit(n, depth=0):
    L = []
    tag = n.tag
    if tag == "figure":
        img = next((c for c in n.children if c.tag == "img"), None)
        cap = next((c for c in n.children if c.tag == "figcaption"), None)
        if img:
            L.append(f"![{inline(cap) if cap else ''}]({img.attrs.get('src','')})")
        if cap:
            txt = inline(cap)
            txt = re.sub(r"^Figure (\d+)\.", r"**Figure \1.**", txt)
            L += ["", f"*{txt}*"]
        return L + [""]
    if tag in ("h1", "h2", "h3", "h4"):
        level = int(tag[1])
        return [("#" * level) + " " + inline(n), ""]
    if tag == "p":
        t = inline(n)
        return [t, ""] if t else []
    if tag in ("ul", "ol"):
        i = 0
        for c in n.children:
            if c.tag == "li":
                i += 1
                prefix = f"{i}. " if tag == "ol" else "- "
                L.append("  " * depth + prefix + inline(c))
        return L + [""]
    if tag == "table":
        return md_table(n) + [""]
    if tag == "div":
        cls = n.classes()
        if "cover" in cls:
            def find(node, tag=None, cls=None):
                for c in node.children:
                    if (tag is None or c.tag == tag) and (cls is None or cls in c.classes()):
                        return c
                    r = find(c, tag, cls)
                    if r is not None:
                        return r
                return None
            org = find(n, cls="org")
            h1 = find(n, tag="h1")
            sub = find(n, cls="sub")
            kpis = next((c for c in n.children if "kpis" in c.classes()), None)
            meta = next((c for c in n.children if "meta" in c.classes()), None)
            if org: L += [f"*{inline(org)}*", ""]
            if h1: L += ["# " + inline(h1), ""]
            if sub: L += [f"## {inline(sub)}", ""]
            if kpis:
                for k in kpis.children:
                    if "kpi" in k.classes():
                        num = next((x for x in k.children if "n" in x.classes()), None)
                        lab = next((x for x in k.children if "l" in x.classes()), None)
                        if num and lab:
                            L.append(f"- **{inline(num)}** — {inline(lab)}")
                L.append("")
            if meta:
                meta_md = re.sub(r"\s+", " ", inline(meta)).strip()
                L += [meta_md, ""]
            return L
        if "kpis" in cls:
            for k in n.children:
                if "kpi" in k.classes():
                    num = next((x for x in k.children if "n" in x.classes()), None)
                    lab = next((x for x in k.children if "l" in x.classes()), None)
                    if num and lab:
                        L.append(f"- **{inline(num)}** — {inline(lab)}")
            return L + [""]
        if "summary-box" in cls:
            for c in n.children:
                t = inline(c)
                if t: L.append("> " + t)
            return L + [""]
        if "kicker" in cls or "rule" in cls:
            return L
        body = []
        for c in n.children:
            if c.tag == "#text":
                t = (c.text or "").strip()
                if t: body += [t, ""]
            else:
                body += emit(c, depth)
        return body
    if tag in ("#text",):
        t = (n.text or "").strip()
        return [t] if t else []
    body = []
    for c in n.children:
        body += emit(c, depth)
    return body

src = open("paper.html", encoding="utf-8").read()
t = Tree(); t.feed(src)
# find <body>
body = None
stack = [t.root]
while stack:
    n = stack.pop()
    if n.tag == "body": body = n; break
    stack.extend(reversed(n.children))

lines = []
for c in body.children:
    lines += emit(c)
out = "\n".join(lines)
out = re.sub(r"[ \t]+\n", "\n", out)
out = re.sub(r"\n{3,}", "\n\n", out).strip() + "\n"
header = ("<!-- Editable Markdown edition of Nassau_Candy_Shipping_Route_Analysis.pdf. "
          "Figures live in charts/ and are referenced relatively. -->\n\n")
open("Research_Paper.md", "w", encoding="utf-8").write(header + out)
print("written", len(out), "chars,", out.count("\n"), "lines")
