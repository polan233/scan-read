# scan-read

Build an offline interactive speed-reading HTML page from a local `txt`, `md`, or `pdf` file.

## Usage

```bash
python3 -m scan_read.cli book.md
python3 -m scan_read.cli book.txt --out ./output
python3 -m scan_read.cli book.pdf --title "My Book" --no-open
```

After editable install:

```bash
python3 -m pip install -e .
scan-read book.md
```

The generated HTML is self-contained and supports normal reading, word highlight, word reading, paragraph highlight, block reading with line scanning, speed control, layout settings, theme switching, and local progress memory.
