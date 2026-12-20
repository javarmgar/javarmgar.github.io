# Javier Armenta: portfolio

My portfolio site: one page per product I build, each with a short summary, a demo video, a case study and an architecture write-up. Served with GitHub Pages.

## Structure

| Path | What it is |
|---|---|
| `content/` | The page sources, in Markdown with a small header (title, description, path, accent color) |
| `layout.html` | The one layout every page uses: header, footer, styles |
| `assets/css/site.css` | The one stylesheet for the whole site |
| `build.py` | Turns `content/` into the HTML pages. Python 3, no packages needed |
| `index.html`, `projects/` | The built pages and each project's media. Do not edit the HTML by hand |

## Build and preview

```bash
python3 build.py
python3 -m http.server 8765 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8765/`.

## Add a project

1. Create `content/<project>/` with `index.md` (summary, video, screenshots), `case-study.md` and `architecture.md`. Copy the SmartCheck files as the template, so every project page has the same shape.
2. Put the video, its poster, the card image and the screenshots in `projects/<project>/media/`.
3. Add a card to `content/index.md`.
4. Run `python3 build.py`, check the pages, commit and push.
