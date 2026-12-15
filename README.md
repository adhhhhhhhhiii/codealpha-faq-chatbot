# CodeAlpha FAQ Chatbot — Mockup

A single-file, full-screen FAQ chatbot UI mockup (`index.html`, no build step) themed with
the shared **LexiBridge** design language: light-first theme, blue accent (`#2563eb`),
Inter typography, and a 125% default zoom with an in-header zoom control.

![status](https://img.shields.io/badge/status-mockup-2563eb)

## Features

- **Full-screen shell** — fills the viewport at any window size (1440×900 and 1920×1080 tested), no page scroll.
- **Mobile optimized** — header wraps on narrow screens, inputs use 16px (no iOS auto-zoom),
  tap targets ≥36px, and the page scrolls vertically with zero horizontal overflow down to 390px.
  Default zoom is 100% on phones, 125% on desktop.
- **Zoom control** — `− 125% +` in the header (70%–200%), persisted in `localStorage`.
  Keyboard: `Alt + +` / `Alt + −` / `Alt + 0` (zoom in / out / reset).
- **Light theme by default** — moon/sun toggle for dark mode (`Ctrl + D`), also persisted.
- **Chat UI** — pre-seeded demo conversation, composer with character counter (0 / 4,500),
  suggestion tabs (Suggested / Eligibility / Fees / Certificates / Contact), quick-answer
  chips, Clear Chat, and an animated mascot.
- **Responsive density** — the message transcript keeps a minimum height on short
  windows; the workspace scrolls internally instead of clipping at high zoom.

## Run

Open `index.html` directly in a browser, or serve the folder:

```powershell
python -m http.server 8000
# then visit http://127.0.0.1:8000/
```

## Desktop app (PyQt6)

The `pyqt/` folder is the desktop version of this same assistant — a PyQt6 app with the
identical LexiBridge theme (light by default, `Ctrl+D` dark toggle), NLTK + scikit-learn
FAQ matching, suggestion tabs, character counter and a 60-test pytest suite.

```powershell
cd pyqt
pip install -r requirements.txt
python main.py          # launch the app
python -m pytest tests/ -q   # run the tests (60 passing)
```

## Design tokens

| Token | Value |
| --- | --- |
| Accent | `#2563eb` |
| Background | `#f6f8fb` |
| Surface | `#ffffff` |
| Border | `#e3e8ef` |
| Text | `#0f172a` |
| Radius | 14px cards, 8–10px controls |
| Font | Inter (system fallbacks) |

The same tokens power the companion project, **lexibridge-translator**.

## Notes

- This is a static front-end mockup: sending a message appends a scripted demo reply,
  and there is no backend or real FAQ retrieval.
- `index.html` in this repo is a copy of `mockup_faq_chatbot.html` from the CodeAlpha
  project; edit either and copy over to keep them in sync.
