#!/usr/bin/env python3
"""Write the speaker notes of the two decks as plain text: intro.txt, features.txt.

Run after every change to intro.html or index.html, and commit the .txt with it.
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = {"intro.html": "intro.txt", "index.html": "features.txt"}

for deck, out in DECKS.items():
    text = (HERE / deck).read_text(encoding="utf-8")
    slides = re.findall(r'<section class="slide[^"]*" data-title="([^"]*)"[^>]*>(.*?)</section>', text, re.S)
    assert len(slides) == text.count('<section class="slide'), f"{deck}: a slide was not parsed"
    parts = []
    for n, (title, body) in enumerate(slides, 1):
        notes = re.search(r'<aside class="notes">(.*?)</aside>', body, re.S)
        paragraphs = re.findall(r"<p>(.*?)</p>", notes.group(1), re.S) if notes else []
        lines = [html.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in paragraphs]
        parts.append("\n\n".join([f"[{n}/{len(slides)}] {html.unescape(title)}", *lines]))
    # The BOM makes iOS read the Korean text as UTF-8.
    (HERE / out).write_text("\n\n\n".join(parts) + "\n", encoding="utf-8-sig")
    print(f"{out}: {len(slides)} slides")
