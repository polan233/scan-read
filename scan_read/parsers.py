import re
import shutil
import subprocess
import tempfile
from pathlib import Path


class ParseError(RuntimeError):
    pass


def _paragraph_blocks(text):
    blocks = []
    for raw in re.split(r"\n\s*\n+", text.strip()):
        body = " ".join(line.strip() for line in raw.splitlines() if line.strip())
        if body:
            block_type = "quote" if body.startswith(">") else "p"
            body = body[1:].strip() if block_type == "quote" else body
            blocks.append({"type": block_type, "text": body})
    return blocks


def parse_text(text, title="正文"):
    return {
        "title": title,
        "chapters": [{"title": "正文", "blocks": _paragraph_blocks(text)}],
    }


def parse_markdown(text, title=None):
    book_title = title or "本地阅读器"
    chapters = []
    current = None
    para = []

    def flush_para():
        nonlocal para, current
        if para and current is not None:
            body = " ".join(line.strip() for line in para).strip()
            if body:
                block_type = "quote" if body.startswith(">") else "p"
                body = body[1:].strip() if block_type == "quote" else body
                current["blocks"].append({"type": block_type, "text": body})
        para = []

    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and title is None:
            book_title = line[2:].strip() or book_title
            continue
        if line.startswith("## "):
            flush_para()
            current = {"title": line[3:].strip() or "未命名章节", "blocks": []}
            chapters.append(current)
            continue
        if not line.strip():
            flush_para()
            continue
        if current is None:
            current = {"title": "开篇", "blocks": []}
            chapters.append(current)
        if line.strip():
            para.append(line)
    flush_para()
    return {"title": book_title, "chapters": chapters}


def parse_pdf(path, title=None):
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise ParseError("PDF input requires pdftotext, but it was not found in PATH.")
    with tempfile.TemporaryDirectory() as tmpdir:
        output = Path(tmpdir) / "out.txt"
        result = subprocess.run(
            [pdftotext, "-layout", str(path), str(output)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if result.returncode != 0:
            raise ParseError(result.stderr.strip() or "pdftotext failed.")
        return parse_text(output.read_text(encoding="utf-8", errors="replace"), title or Path(path).stem)


def parse_file(path, title=None):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".md":
        return parse_markdown(path.read_text(encoding="utf-8", errors="replace"), title)
    if suffix == ".txt":
        return parse_text(path.read_text(encoding="utf-8", errors="replace"), title or path.stem)
    if suffix == ".pdf":
        return parse_pdf(path, title)
    raise ParseError(f"Unsupported input type: {suffix or '(none)'}. Use .txt, .md, or .pdf.")
