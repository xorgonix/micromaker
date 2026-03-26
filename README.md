# MicroMaker

MicroMaker is a FastHTML-based creator operations app. It combines analytics, fan messaging, AI-assisted writing, a content planner, wardrobe tracking, Google Calendar sync, Stripe billing, webhooks, and an Ollama-backed chat assistant in a single SQLite-backed application.

The application code lives in `fasthtml_base/`. The repository root also contains setup notes, feature docs, and sample data used by the app.

## What It Includes

- Authentication, account management, and admin user management
- Earnings analytics with CSV import and CSV export
- Fan inbox with reusable message templates and search
- AI writing tools for captions, ideas, bios, DM replies, PPV copy, and stories
- Planner for scheduled posts
- Wardrobe tracking tied to content performance
- Google Calendar sync for scheduled posts
- Data export and full backup endpoints
- Webhook configuration and delivery logs
- Stripe subscription and billing portal flows
- AI chat threads with prompt library and plan-based usage limits

## Repository Layout

```text
MicroMaker/
├── fasthtml_base/              # Main application
│   ├── app/app.py              # FastHTML app entry point
│   ├── core/                   # Domain modules
│   ├── migrations/             # SQLite schema migrations
│   ├── templates/              # Jinja templates
│   ├── static/                 # Static assets
│   ├── patterns/               # UI pattern experiments
│   ├── pyproject.toml          # Python dependencies
│   ├── README_CREATOROPS.md    # Older app-specific quick start
│   ├── test_chat.py
│   └── test_click_to_edit.py
├── sample_earnings.csv         # Sample analytics import data
├── GOOGLE_CALENDAR_SETUP.md    # Google Calendar setup notes
├── FUTURE_GOOGLE_LOGIN.md      # OAuth login design notes
├── IMPLEMENTATION_SUMMARY.md   # Historical implementation notes
└── openspec/                   # Specs and planning artifacts
```

## Requirements

- Python 3.12 or newer
- Git
- A local virtual environment
- Optional: Ollama running locally for AI generation and chat
- Optional: Stripe test keys for billing flows
- Optional: Google OAuth credentials for calendar sync

## Installation

### Option 1: Standard venv + pip

From Git Bash:

```bash
cd /d/Dev/MicroMaker/fasthtml_base
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

### Option 2: Existing virtual environment

If the repo already has a usable virtual environment:

```bash
cd /d/Dev/MicroMaker/fasthtml_base
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## Configuration

Create `fasthtml_base/.env` for local settings. The app will start with defaults for some values, but a real `SECRET_KEY` is recommended.

Minimum local configuration:

```env
SECRET_KEY=replace-this-with-a-random-secret
DB_PATH=db.sqlite
ADMIN_USER=admin
ADMIN_PASS=supersecret
```

Optional AI configuration for local Ollama in OpenAI-compatible mode:

```env
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_API_KEY=ollama
OLLAMA_DEFAULT_MODEL=nfw-monica-8b-64k
```

Optional Stripe configuration:

```env
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_STARTER_PRICE_ID=price_...
STRIPE_PRO_PRICE_ID=price_...
STRIPE_ENTERPRISE_PRICE_ID=price_...
STRIPE_WEBHOOK_SECRET=
TRIAL_DAYS=7
```

Optional Google Calendar setup:

- Put your Google OAuth client file at `fasthtml_base/credentials.json`
- Follow the setup steps in [GOOGLE_CALENDAR_SETUP.md](GOOGLE_CALENDAR_SETUP.md)

## Running The App

Run the server from `fasthtml_base/`, not the repository root. The migration loader expects the current working directory to contain `migrations/`.

Git Bash:

```bash
cd /d/Dev/MicroMaker/fasthtml_base
source .venv/Scripts/activate
python app/app.py
```

Direct interpreter version:

```bash
cd /d/Dev/MicroMaker/fasthtml_base
./.venv/Scripts/python.exe app/app.py
```

The app starts on:

```text
http://localhost:5001
```

On startup the app will:

- load `.env`
- run pending SQL migrations
- create the configured admin user if it does not already exist
- open the FastHTML server on port `5001`

## First Login

If you use the default values above, sign in with:

```text
username: admin
password: supersecret
```

## First Run Checklist

1. Start the app.
2. Open `http://localhost:5001`.
3. Sign in with the admin account.
4. Go to Analytics and import `sample_earnings.csv`.
5. Verify dashboard, messages, planner, and wardrobe pages load.
6. Only test billing, Google Calendar, webhooks, and AI chat after configuring their external services.

## Feature Notes

### Analytics

- Imports earnings CSV data into SQLite
- Tracks revenue by type and subscriber movement
- Exports earnings data back to CSV

### Messages

- Supports conversation threads and template-driven replies
- Includes message search and unread tracking

### Scripts And Chat

- AI generation and chat use the OpenAI Python client against a local Ollama-compatible endpoint
- If Ollama is not running, the rest of the app can still be used, but AI-powered routes will fail until configured

### Planner And Wardrobe

- Planner stores scheduled posts and summary stats
- Wardrobe items can be linked to posts and performance tracking

### Billing, Webhooks, And Calendar

- Stripe billing routes assume valid Stripe credentials
- Google Calendar sync requires `credentials.json` and OAuth setup
- Webhooks use outgoing HTTP calls through `httpx`

## Development Notes

- The main entry point is `fasthtml_base/app/app.py`
- Core logic lives under `fasthtml_base/core/`
- HTML templates live under `fasthtml_base/templates/`
- Database migrations live under `fasthtml_base/migrations/`
- The app uses SQLite by default

## Tests

The repository includes lightweight script-style checks:

```bash
cd /d/Dev/MicroMaker/fasthtml_base
source .venv/Scripts/activate
python test_click_to_edit.py
python test_chat.py
```

`test_chat.py` assumes a working app import path, a database, and a valid admin login path. Treat it as a manual diagnostic script rather than a full automated test suite.

## Troubleshooting

### Server fails at startup

- Confirm you are running from `fasthtml_base/`
- Confirm dependencies were installed with `python -m pip install -e .`
- Confirm port `5001` is available

### Import errors for Stripe, Google, OpenAI, or HTTPX

- Re-run `python -m pip install -e .` inside the active virtual environment

### Login works but some features fail

- AI features require Ollama or another compatible endpoint
- Billing requires valid Stripe keys
- Calendar sync requires Google OAuth credentials

### CSV upload or form submission fails

- Ensure dependencies are installed in the same environment used to start the app
- Make sure the request is being sent from a modern browser with standard form support

## Related Docs

- [fasthtml_base/README_CREATOROPS.md](fasthtml_base/README_CREATOROPS.md)
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- [GOOGLE_CALENDAR_SETUP.md](GOOGLE_CALENDAR_SETUP.md)
- [FUTURE_GOOGLE_LOGIN.md](FUTURE_GOOGLE_LOGIN.md)