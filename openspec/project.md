# Project Context

## Purpose

Support independent creators (OnlyFans, Patreon, Twitch, etc.) with planning, analytics, and creative assistance — without handling personal content directly. The system provides a modular, ethical "creator business toolkit" that builds on your existing FastHTML authentication foundation.

## Tech Stack

- **Backend**: FastHTML + Python (leveraging existing auth system in fasthtml_base)
- **Frontend**: HTMX + Tailwind CSS + DaisyUI v4.12.10 components
- **Templating**: Jinja2 (server-side rendering with partials)
- **Database**: SQLite for both development and production (money stored as integer cents)
- **AI Integration**: Ollama (OpenAI-compatible mode) running locally at http://localhost:11434/v1 (sdk-key: "ollama")
- **Additional**: SMTP services for notifications (optional), Plotly for charts

## Integration with Existing Auth System

- Your existing FastHTML auth app (fasthtml_base directory) already handles:
  - User registration and login
  - Session management (SessionMiddleware with SECRET_KEY)
  - Role-based access control (creators, assistants, admins via is_admin field)
  - Password hashing with bcrypt
  - User validation and permissions
- CreatorOps will extend this system with:
  - Creator-specific profile data (new tables in same database)
  - Permission scopes for data access
  - Platform integration data storage

# Project Conventions

## Code Style

- Python code follows PEP-8 conventions
- Jinja templates use consistent indentation and DaisyUI class naming
- Database operations encapsulated in repository pattern functions or query_all/query_one/execute helpers
- Money values stored as integer cents to avoid rounding errors
- Use existing auth helpers: get_current_user(), require_user, authenticate_user()

## Architecture Patterns

- Follow the product specification found in product_Spec.md
- Build on existing fasthtml_base app (already has user registration, login, admin panel)
- Use the existing database (db.sqlite) and db.py helpers (query_all, query_one, execute)
- Use Jinja2 templates with base.html layout and swap partials via HTMX
- Modular component design with clear separation of concerns
- Server-side rendering with partial updates via HTMX
- Repository pattern abstracting database operations from routes (optional but recommended)
- Reuse existing authentication middleware and session management
- Route handlers focused on HTTP concerns, delegating business logic to core modules

## Directory Structure

```
fasthtml_base/
├── app/
│   └── app.py                 # Main application with existing routes
├── core/
│   ├── __init__.py           
│   ├── auth.py               # Existing: authentication logic
│   ├── db.py                 # Existing: database helpers
│   ├── models.py             # Existing: data models
│   ├── perms.py              # Existing: permissions
│   ├── validation.py         # Existing: validation helpers
│   ├── analytics.py          # NEW: analytics module (CSV processing, metrics)
│   ├── messages.py           # NEW: fan messaging system
│   ├── planner.py            # NEW: content calendar
│   ├── scripts.py            # NEW: AI caption/script generator
│   └── repos/                # NEW: repository pattern implementations
│       ├── analytics_repo.py
│       ├── messages_repo.py
│       ├── planner_repo.py
│       └── wardrobe_repo.py
├── templates/
│   ├── base.html             # Existing: main layout with navbar
│   ├── dashboard.html        # Existing: will be extended for creator dashboard
│   ├── navbar.html           # Existing: navigation component
│   ├── analytics/            # NEW: analytics templates
│   │   ├── overview.html
│   │   └── partials/
│   ├── messages/             # NEW: messaging templates  
│   │   ├── inbox.html
│   │   └── partials/
│   ├── planner/              # NEW: planner templates
│   │   ├── calendar.html
│   │   └── partials/
│   └── scripts/              # NEW: AI scripts templates
│       └── generator.html
├── static/
│   ├── analytics/            # NEW: analytics-specific assets
│   ├── messages/             # NEW: messaging-specific assets
│   ├── planner/              # NEW: planner-specific assets
│   └── scripts/              # NEW: scripts-specific assets
├── migrations/
│   ├── 001_initial.sql       # Existing: user tables
│   ├── 002_analytics.sql     # NEW: earnings, metrics tables
│   ├── 003_messages.sql      # NEW: messages, fans, templates tables
│   ├── 004_planner.sql       # NEW: posts, calendar tables
│   └── 005_wardrobe.sql      # NEW: wardrobe, props tables
├── patterns/
│   └── click_to_edit.py      # Existing: HTMX patterns
├── .venv/
├── db.sqlite
├── pyproject.toml
└── .env                      # Environment config


## Testing Strategy

- Minimal automated testing for MVP phase (basic unit tests for critical functions)
- Core functionality validated through manual testing
- Repository functions designed for easy testability by accepting dependencies
- Route handlers can be tested with FastHTML test client
- CSV parsing functionality includes validation and error handling
- Test files placed next to modules: test_analytics.py, test_messages.py, etc.

## Deployment

- Standard FastHTML deployment workflow
- Use uvicorn or FastHTML's serve() for development
- Environment variables configured via .env file:
  - SECRET_KEY for session middleware
  - DB_PATH for database location (defaults to fasthtml_base/db.sqlite)
  - ADMIN_USER and ADMIN_PASS for initial admin account
  - OLLAMA_BASE_URL (defaults to http://localhost:11434/v1)
  - OLLAMA_API_KEY (defaults to "ollama")
- Database migrations run automatically on startup via setup_database()
- Static files served from /static/ directory
- Production deployment hints:
  - Use a process manager (systemd, supervisor, or PM2)
  - Consider nginx as reverse proxy
  - SQLite works for production with moderate traffic
  - Regular database backups recommended

## Git Workflow

- Feature branches for each module (analytics, messages, planner, etc.)
- Main branch always deployable
- Database migrations handled through explicit .sql files in migrations/ directory
- Migration tracking via migration_history table (automatic)
- Environment configuration via .env file (not committed to git)

# Domain Context

The system serves independent content creators who need business tools without compromising privacy. Creators work across platforms like OnlyFans, Patreon, and Twitch, and need assistance with:

- **Content planning and scheduling** - Visual calendar with drag-and-drop, post templates, scheduling
- **Performance analytics and insights** - Revenue tracking, engagement metrics, trend analysis
- **Creative assistance** - AI-powered caption generation, content ideas via Ollama
- **Fan relationship management** - DM templates, auto-greetings, fan segmentation
- **Revenue tracking and optimization** - CSV import from platforms, earnings breakdown, performance metrics

## Module Priority (MVP Focus)

**MUST-HAVE (Build First):**
1. **Analytics** - CSV import, earnings tracking, basic KPI dashboard
2. **Messages** - Fan DM management, templates, quick replies
3. **Dashboard** - Main overview, KPIs, quick actions

**NICE-TO-HAVE (Build Later):**
4. **Planner** - Content calendar, post scheduling
5. **Scripts/AI** - Caption generator, content ideas using Ollama
6. **Wardrobe** - Wardrobe/props tracking, performance correlation

## Key Domain Concepts

- **PPV (Pay-Per-View)** - Premium content sold individually
- **Fan tiers** - free/subscriber/VIP segmentation
- **MRR (Monthly Recurring Revenue)** - Subscription income
- **ARPU (Average Revenue Per User)** - Key business metric
- **Churn rate** - Subscriber loss percentage
- **Retention** - How long fans stay subscribed
- **Wardrobe/props** - Physical items used in content creation
- **Content performance metrics** - Tips, views, retention, conversion rates
- **Engagement** - Likes, comments, saves, DM activity

# Important Constraints

- **Privacy-first approach**: System never handles creators' personal or explicit content directly
- **Performance**: Initial MVP must be buildable in a weekend
- **Progressive enhancement**: Core functionality works without JavaScript, enhanced with HTMX
- **Data portability**: Creators can export their data anytime
- **Cost control**: Server-side AI calls must be rate-limited and cached
- **Mobile-responsive**: Core workflows must work on mobile devices
- **Auth integration**: Must seamlessly extend your existing authentication system

# External Dependencies

## Required
- **Ollama**: Local LLM server running in OpenAI-compatible mode
  - Endpoint: http://localhost:11434/v1
  - SDK Key: "ollama"
  - Used for: Caption generation, content ideas, analytics insights
- **Platform exports**: CSV data imports from OnlyFans, Patreon and other creator platforms
  - Manual upload via web interface
  - File format validation and parsing

## Optional (Future Enhancement)
- **Email services**: SMTP integration for notifications and insights delivery
- **Google Calendar**: Two-way sync for content scheduling
- **Notion**: Workspace integration for content planning
- **Plotly**: Advanced data visualization and interactive charts

## Python Packages (Core)
- **fasthtml**: Web framework
- **jinja2**: Template engine  
- **starlette**: ASGI framework (SessionMiddleware)
- **passlib[bcrypt]**: Password hashing
- **python-dotenv**: Environment variable management
- **sqlite3**: Database (stdlib)

## Python Packages (Additional)
- **openai**: For Ollama API client (OpenAI-compatible)
- **pandas** or **csv**: CSV parsing for platform exports
- **plotly**: Charts and graphs (optional)
- **pytest**: Testing framework
