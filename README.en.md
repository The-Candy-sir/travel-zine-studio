# Travel Zine Studio

[中文指南](README.md) · [Page model and production guide](skills/travel-zine/references/production.md)

Make a chronological A5 travel journal from personal still images, with an editorial checkpoint before layout. The agent reviews contact sheets, separates confirmed events from plans, writes in your language and edits a page-by-page JSON book. Local Python tools handle image inspection, duplicate hints, layout, page numbers and PDF export.

![Fictional coastal trip with original illustrations](docs/spread.jpg)

## Install

Download the repository ZIP and copy the entire `skills/travel-zine` folder into `~/.agents/skills/` for your account or `.agents/skills/` for one project. Use a Python 3.11+ environment with the dependencies below. The CLI does not require a model or API key. Semantic review and writing require an agent with image access or a human editor.

```bash
python -m pip install -r skills/travel-zine/scripts/requirements.txt
python examples/demo.py
python -m unittest discover -s tests
```

The sample uses 17 original illustrations, fictional captions and a Chinese typeface. Install an embeddable static Noto Serif CJK SC or set ZINE_FONT to a suitable font path and ZINE_FACE to its collection index. Optional still HEIF support uses pillow-heif. Run the example again with a fresh output path, e.g. `python examples/demo.py demo-output-2`.

In a new Codex session, give access only to your own approved folder and try:

> Use $travel-zine for our family trip. Keep the small moments, meals and train rides. Show me contact sheets, a tentative timeline and unresolved dates before you design the book.

For a manual workflow, see [production.md](skills/travel-zine/references/production.md) and [book.json](examples/book.json). The screen proof, print PDF, facing-page PDF, JSON, HTML, JPEGs and audit reports are in the edition folder. Print output is RGB with no bleed or imposition. Inspect low-resolution warnings before printing.

## Privacy and scope

Scripts run locally. Sharing media with an AI host depends on that host's data settings. Do not commit private input, generated work folders or logs. Exclude screenshots derived from videos before scanning. Dates, identities, routes and visible private information require review. This release was tested on Linux with Python 3.12 and the included fixtures. It has not been benchmarked on a large personal archive.

Optional illustration source in examples/generate.cjs uses Node.js and @napi-rs/canvas. It is not needed for normal operation. Run only in a disposable copy because it rewrites the sample artwork.

## License

[MIT](LICENSE) for the project code, templates and demonstration illustrations. Personal material supplied by users is outside this grant.
