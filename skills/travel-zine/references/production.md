# Production guide

Use Python 3.11+ with the skill's scripts/requirements.txt installed in a trusted environment. Use an embeddable static CJK typeface, e.g. Noto Serif CJK SC. Linux uses fc-match. For unsupported systems or glyphs set ZINE_FONT to an absolute TTF, OTF or TTC path and ZINE_FACE to its zero-based collection index. Do not download fonts or install programs without following the host's permission rules. Use extra pillow-heif only for still HEIC/HEIF when available. Explain missing dependencies.

## Scan

In the examples below replace SKILL with this skill's absolute folder, PHOTOS with the user's folder and WORK with a fresh sibling folder. Quote all paths.

    python "SKILL/scripts/zine.py" scan "PHOTOS" "WORK" --start 2025-05-02 --end 2025-05-05

Omit the example dates unless explicitly confirmed. Bounds are inclusive and checked against the recorded camera date before timezone correction. No coordinates are exported, only a GPS-present flag. Inspect GPS locally only when necessary for a place clue. Never include exact private coordinates. No online geocoding is required.

Read summary.json, inventory.json and sheets/*.jpg. Sheet identifiers follow sorted file paths, not dates. Each sheet holds up to 24 images. Date estimates from filenames are uncertain. Exact duplicate detection uses file bytes. The visual similarity hint compares dHash against the last 100 distinct images in path order. Review flags manually. If needed, install the optional decoder and rescan into a new folder before making selections. Multi-frame files are skipped. Keep video-derived stills out of the source or flag them on sight.

Keep an initial inventory backup. Edit only place, section, status and reason in WORK/inventory.json after reviewing the sheets. For a confirmed date correction change scope from outside? to confirmed, preserve the original taken value, and document evidence in reason and pending.md. Never edit file paths, IDs or hashes. Regenerate selection.csv from that same list, with scripts/ on the Python path:

    from pathlib import Path
    import json
    from photos import write_csv
    w = Path("WORK")
    write_csv(w/"selection.csv", json.loads((w/"inventory.json").read_text(encoding="utf8")))

The CSV is a report. The renderer reads inventory.json and book.json. Complete the editorial review; exact duplicates, unresolved out-of-range photos and undecodable files cannot be placed automatically.

## Edit WORK/book.json

The following is a schema example only. Replace every ID and detail. Country names in countries and country must match exactly.

```json
{
  "title": "海边一日",
  "countries": ["法国"],
  "pending": ["P00004 的车站名称待确认"],
  "reasons": {"P00001": "唯一合影"},
  "pages": [
    {"kind":"cover","title":"海边一日","label":"ONE DAY","photos":["P00001"]},
    {"kind":"letter","title":"序","body":"根据实际照片撰写。","tone":"sand"},
    {"kind":"contents","title":"目录"},
    {"kind":"country","country":"法国","title":"法国","place":"NICE","label":"FRANCE","body":"根据抵达照片撰写。","toc":"抵达尼斯","photos":["P00002"]},
    {"kind":"journal","title":"去海边","label":"DAY 01","place":"NICE","country":"法国","body":"根据现场照片撰写。","photos":["P00003","P00004"],"rows":[2],"toc":"海边"},
    {"kind":"closing","title":"归途","tone":"night"}
  ]
}
```

- Required on every page: kind and single-line title. All text fields must be strings. Only body accepts line breaks. Optional date, place, country, footer, label, body, tone, toc. Keep metadata short. Use country on all applicable pages for first-use counts. A supplied footer overrides the lower country label.
- cover and feature take one photo. country takes one photo, country, body and optional route. letter and closing take zero or one. journal takes 1–6 with optional rows such as [1,2,2] for five images, up to three per row. top=true puts journal or feature copy above the gallery. Tone choices are paper, sand, coffee and night. The feature uses the journal grid with a single image.
- Add toc text to the pages to be listed. Each contents page takes 11 entries, no photos. Repeat contents pages with index 0, 1, … for longer lists. Folios count the cover as 1. Dates do not control ordering. Use short date labels. Long headlines or copy may require a new page.
- The palette is copied to WORK/theme.json on first build. Each array lists paper, text, accent and metadata hex colors. Edit WORK/book.json and WORK/theme.json, then rebuild with a new edition name. Keep the source folder and inventory alongside the work files.

## Render and inspect

    python "SKILL/scripts/zine.py" build "PHOTOS" "WORK" --proof --edition draft
    python "SKILL/scripts/zine.py" build "PHOTOS" "WORK" --edition final

Use a shortened copy of the book for an early proof, with a matching country list and contents. Restore the complete book before final export. Never overwrite an earlier edition. Reopen the rendered files. Inspect preview/*.jpg and spreads.pdf, verify page numbers against pages.csv, review unused keeps in selection.csv and low-resolution, small-frame or repeated-image warnings in usage.json. A failed build can leave partial files. Only deliver an edition after a successful exit and visual review.

Print is A5 RGB, pages in reading order, no crop marks, bleed, printer imposition or CMYK conversion. The print derivative is capped at a 2400 px long edge, screen at 1250 px. Resolution depends on the original. Short sides below 29 mm and print resolution below 220 PPI are flagged. HTML is a secondary editable approximation, PDF is the layout reference. No PDF is a guarantee of print-shop acceptance. Contact sheets and inventory are private.
