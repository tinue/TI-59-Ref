"""Shared helpers for the tools in this folder (standard library only)."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NON_TOPIC = {"tools", "skills", "sources", "node_modules"}
STATUSES = ("draft", "cited", "ROM-verified", "emulator-verified", "measured")
HEADER_KEYS = ("Summary", "Scope", "Sources", "Status")

def topics():
    """Topic folders: every top-level folder except tools/skills/sources and hidden ones."""
    out = []
    for n in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, n)
        if os.path.isdir(p) and n not in NON_TOPIC and not n.startswith("."):
            out.append(n)
    return out

def docs(topic):
    """Reference documents of a topic, as repo-relative paths (README.md excluded, subfolders included)."""
    res = []
    base = os.path.join(ROOT, topic)
    for dp, _, fs in os.walk(base):
        for f in sorted(fs):
            if f.endswith(".md") and f != "README.md":
                res.append(os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/"))
    return sorted(res)

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def header(text):
    """(title, {Summary, Scope, Sources, Status}) from the first lines of a document."""
    lines = text.split("\n")
    title = lines[0][2:].strip() if lines and lines[0].startswith("# ") else ""
    h = {}
    for ln in lines[1:14]:
        m = re.match(r"^(Summary|Scope|Sources|Status):\s*(.*)$", ln)
        if m:
            h[m.group(1)] = m.group(2).strip()
    return title, h

def machines(scope):
    """Model tag from a Scope line: 59, 58, 58C joined with '+', or 'all'."""
    s = scope.split("(")[0]          # ignore "(not TI-58C: ...)" remarks
    found = [m for m, pat in (("59", r"TI-59"), ("58", r"TI-58(?!C)"), ("58C", r"TI-58C")) if re.search(pat, s)]
    if not found or len(found) == 3 or re.search(r"\ball\b", s):
        return "all"
    return "+".join(found)

def kb(rel):
    return max(1, round(os.path.getsize(os.path.join(ROOT, rel)) / 1024))
