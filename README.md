# codebin

A fast, minimal code snippet platform  for sharing code — built with FastAPI, SQLite, and Prism.js.

Create a snippet, get a short link, share it. Every snippet renders with syntax highlighting and is also available as raw text for CLI use.

## Features

- 📝 Create pastes from the browser or via a JSON API
- 🎨 Syntax highlighting for Python, JavaScript, TypeScript, Bash, JSON, SQL, HTML, and CSS
- 🔗 Short, hard-to-guess URLs generated with `secrets.token_urlsafe`
- 📄 Raw text endpoint for `curl`, scripts, and CLI workflows
- 📋 One-click copy button
- 🌙 Dark code blocks on a clean, responsive layout
- 🗄️ Zero-config SQLite storage — no external database to run
- ⏳ Expiry (1 hour / 1 day / 1 week) and 🔥 burn-after-read

## Tech stack

| Layer | Choice |
|---|---|
| Framework | FastAPI |
| Server | Uvicorn |
| Database | SQLite via SQLAlchemy 2.0 |
| Templating | Jinja2 |
| Highlighting | Prism.js (CDN) |
| Styling | Custom CSS |

## Quick start

Requirements: Python 3.10+

```bash
# 1. Clone and enter the project
git clone https://github.com/tjdev7/codebin.git
cd codebin

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 — the database (`codestorage.db`) is created automatically on first run.

## API reference

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Snippet creation form |
| `POST` | `/api/paste` | Create a snippet |
| `GET` | `/view/{slug}` | View a snippet with syntax highlighting |
| `GET` | `/raw/{slug}` | Get raw snippet content as plain text |

### Create a paste

```bash
curl -X POST http://127.0.0.1:8000/api/paste \
  -H "Content-Type: application/json" \
  -d '{"content": "print(\"hello\")", "language": "python"}'
```

Response:

```json
{ "slug": "aB3xK9", "url": "/view/aB3xK9" }
```

`language` is optional and defaults to `"text"`.

### Retrieve a paste

```bash
curl http://127.0.0.1:8000/raw/aB3xK9
```

## Project structure

```
codebin/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app and routes
│   ├── db.py                # Engine, session, Base
│   ├── models.py            # Paste model
│   ├── static/
│   │   └── style.css        # App styles
│   └── templates/
│       ├── base.html        # Shared layout
│       ├── index.html       # Creation form
│       └── view.html        # Highlighted paste view
├── requirements.txt
├── pastes.db                # SQLite database (gitignored)
└── README.md
```

## Roadmap

- [x] Create, view, and raw endpoints
- [x] Syntax highlighting
- [x] Responsive styling and copy button
- [x] Paste expiry (1 hour / 1 day / 1 week) and burn-after-read
- [ ] Password-protected pastes
- [ ] Custom slugs
- [ ] File uploads
- [ ] User accounts and a paste dashboard
- [ ] Test suite and CI

## License

MIT