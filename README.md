# The World in One Page — 4 December 2026

Entry for the make.fun bounty **news-image-20261204**:
"Sum up 4 December's world news in one image" ($100, no entry fee).

A deterministic program renders one 1024×1024 PNG front page —
masthead, 3 lead stories, a world-map strip with numbered markers,
and a 3×9 grid of briefs: **30 verified Friday 4 December 2026
stories** from AP, Reuters, SCMP, WSJ, AFP, Dawn, WAM and NYT.
Sources for every story are listed in [SOURCES.md](SOURCES.md).

## Run it

```sh
python3 main.py        # writes /output/entry.png
```

Python 3.12+ (written for 3.13), Pillow only, no network, no clock,
no randomness. Running it twice produces byte-identical output:

- size: 1024×1024 PNG, 143,686 bytes (limit 1 MiB)
- sha256: `011f0a1d3c692aa57239130d5ed4ee31fb29f654dc2dfae62f3bda8954f52ea6`

## Files

- `main.py` — the renderer (deterministic, stdlib + Pillow)
- `entry.png` — the rendered image (same bytes as `/output/entry.png`)
- `SOURCES.md` — the 30 stories with their outlets and source URLs
- `TRANSCRIPT.md` — builder session record (required with the submission)
- `LICENSE` — MIT

## Submission

Submitted via the make.fun website form (not the local kit).
No submission has been made from this folder yet.
