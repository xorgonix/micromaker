from fasthtml.common import *
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse, Response
from starlette.templating import Jinja2Templates
from dotenv import load_dotenv
import os
import sys
import json

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Add parent directory to path for core imports
sys.path.append(BASE_DIR)

from core.db import setup_database, query_one, query_all, execute
from core.auth import get_current_user, authenticate_user, login_user, logout_user
from core.perms import can_admin_access
from core.validation import validate_password
from core.analytics import parse_csv_upload, import_earnings, get_earnings_summary, get_earnings_by_date, format_cents, get_chart_data, export_earnings_csv
from core.messages import (get_threads_list, get_thread_with_fan, get_thread_messages, 
                           send_message, mark_thread_read, get_or_create_fan, get_or_create_thread,
                           get_templates, create_template, update_template, delete_template, format_cents_msg,
                           use_template, fill_template_vars)
from core.scripts import (generate_captions, generate_content_ideas, test_ai_provider_connection,
                          generate_dm_response, generate_ppv_description, generate_profile_bio, generate_reengagement,
                          generate_story, generate_show_plan)
from core.planner import (create_post, update_post, delete_post, get_post, 
                          get_calendar_data, get_stats_summary, format_cents as format_cents_planner,
                          link_wardrobe_to_post, get_post_wardrobe, get_wardrobe_for_posts)
from core.wardrobe import (create_item, update_item, delete_item, get_item, get_all_items,
                           get_top_performers, get_stats as get_wardrobe_stats, update_performance,
                           format_cents as format_cents_wardrobe)
from core.calendar_sync import (create_oauth_flow, save_calendar_auth, sync_all_posts,
                                is_calendar_connected, disconnect_calendar)
from core.export_import import export_all_data, export_full_backup
from core.webhooks import (create_webhook, get_user_webhooks, toggle_webhook, delete_webhook,
                           trigger_webhook, get_recent_logs, EVENT_TYPES)
from core.billing import (PLANS, get_user_plan, create_checkout_session, create_billing_portal_session,
                          handle_subscription_created, handle_subscription_updated, handle_subscription_deleted,
                          handle_payment_succeeded)
from core.chat import (create_thread, get_user_threads, send_chat_message, get_thread_messages,
                       get_usage_this_month, save_prompt, get_saved_prompts, use_saved_prompt, delete_prompt,
                       delete_thread, AVAILABLE_MODELS, get_chat_available_models)

# Initialize database
setup_database()

# Configure Jinja2 templates
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Create FastHTML app
app, rt = fast_app(
    hdrs=(
        # DaisyUI v5
        Script(src="https://cdn.tailwindcss.com"),
        Link(href="https://cdn.jsdelivr.net/npm/daisyui@4.12.10/dist/full.min.css", rel="stylesheet", type="text/css"),
        Script("""
            tailwind.config = {
                daisyui: { themes: ["light", "dark", "cupcake", "retro", "cyberpunk", "valentine", "aqua"], },
            }
        """),
        # Theme persistence
        Script("""
(function () {
  const saved = localStorage.getItem('theme');
  if (saved) document.documentElement.setAttribute('data-theme', saved);
  document.addEventListener('change', (e) => {
    const el = e.target;
    if (el && el.classList && el.classList.contains('theme-controller')) {
      const val = el.value;
      document.documentElement.setAttribute('data-theme', val);
      localStorage.setItem('theme', val);
    }
  }, {passive:true});
})();
        """),
    )
)

# Add session middleware
secret_key = os.getenv("SECRET_KEY", "a-secure-secret-key")
app.add_middleware(SessionMiddleware, secret_key=secret_key)


def ThemeDropdown():
    themes = ["light", "dark", "cupcake", "retro", "cyberpunk", "valentine", "aqua"]
    return Div(
        Div("Theme", role="button", tabindex="0", cls="btn m-1"),
        Ul(
            *[Li(Input(type="radio", name="theme-dropdown", cls="theme-controller btn btn-sm btn-block btn-ghost justify-start", aria_label=t.title(), value=t)) for t in themes],
            tabindex="0", cls="dropdown-content bg-base-300 rounded-box z-50 w-52 p-2 shadow-2xl"
        ),
        cls="dropdown dropdown-end"
    )

def Navbar(user):
    return Nav(cls="navbar bg-base-100 border-b sticky top-0 z-40")(
        Div(cls="navbar-start")(
            A("CreatorOps", href="/", cls="btn btn-ghost text-xl")
        ),
        Div(cls="navbar-center hidden md:flex")(
            Ul(cls="menu menu-horizontal px-1")(
                Li(A("Home", href="/")),
                Li(A("Patterns", href="/patterns")),
                (Li(A("Dashboard", href="/dashboard")) if user else ""),
                (Li(A("Analytics", href="/analytics")) if user else ""),
                (Li(A("Messages", href="/messages")) if user else ""),
                (Li(A("Admin", href="/admin")) if user and user.get("is_admin") else "")
            )
        ),
        Div(cls="navbar-end gap-2")(
            ThemeDropdown(),
            (Span(f"👤 {user['username']}", cls="badge badge-ghost") if user else ""),
            (A("Account", href="/account", cls="btn btn-sm btn-ghost") if user else ""),
            (A("Logout", href="/logout", cls="btn btn-sm btn-outline") if user else
             Div(A("Login", href="/login", cls="btn btn-sm btn-primary"),
                 A("Register", href="/register", cls="btn btn-sm btn-ghost")))
        )
    )

def Shell(title: str, user, *content):
    return (
        Title(title),
        Div(
            Navbar(user),
            Main(cls="container mx-auto p-4 space-y-4")(
                *content
            )
        )
    )


def get_external_base_url(request):
    public_base_url = os.getenv("PUBLIC_BASE_URL") or os.getenv("APP_BASE_URL")
    if public_base_url:
        return public_base_url.rstrip("/")

    forwarded_proto = request.headers.get("x-forwarded-proto")
    forwarded_host = request.headers.get("x-forwarded-host")
    if forwarded_proto and forwarded_host:
        return f"{forwarded_proto}://{forwarded_host}"

    return f"{request.url.scheme}://{request.url.netloc}"

@rt("/")
def root(request):
    user = get_current_user(request)
    if user:
        return RedirectResponse("/dashboard", status_code=302)
    return Shell("Welcome", user,
        Div(
            H1("Welcome to CreatorOps", cls="text-4xl font-bold text-center"),
            P("Sign in or create an account to continue.", cls="text-center"),
            cls="hero py-16 bg-base-200 rounded-box"
        )
    )

@rt("/dashboard")
def dashboard(request):
    """Redirect to the Jinja dashboard"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Pass along any query params (like success message)
    query_string = request.url.query
    redirect_url = f"/dashboard/jinja{'?' + query_string if query_string else ''}"
    return RedirectResponse(redirect_url, status_code=302)

@rt("/dashboard/jinja")
def dashboard_jinja(request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    from datetime import datetime, timedelta
    from core.planner import get_posts_by_date_range

    success_msg = request.query_params.get("success")
    messages = [success_msg] if success_msg else []
    
    # Get selected date range (default 30 days)
    try:
        selected_days = int(request.query_params.get("days", 30))
    except ValueError:
        selected_days = 30
    
    # Get analytics data
    analytics = get_earnings_summary(user['id'], days=selected_days)
    recent_earnings = get_earnings_by_date(user['id'], limit=5)
    
    # Get message stats
    threads = get_threads_list(user['id'])
    total_unread = sum(t['unread_count'] or 0 for t in threads)
    message_stats = {
        'total_threads': len(threads),
        'unread_count': total_unread
    }
    
    # Get upcoming scheduled posts
    today = datetime.now().strftime('%Y-%m-%d')
    week_from_now = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
    upcoming_posts = get_posts_by_date_range(user['id'], today, week_from_now, status='scheduled')
    
    # Get top wardrobe performers
    top_outfits = get_top_performers(user['id'], limit=3)

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "messages": messages,
        "analytics": analytics,
        "recent_earnings": recent_earnings,
        "message_stats": message_stats,
        "recent_threads": threads[:5],
        "upcoming_posts": upcoming_posts[:5],
        "top_outfits": top_outfits,
        "selected_days": selected_days,
        "title": f"Dashboard - {user['username']}"
    })

@rt("/dashboard/python")
def dashboard_python(request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    success_msg = request.query_params.get("success")

    return Shell(
        f"Dashboard — {user['username']}", user,
        (Div(success_msg, cls="alert alert-success") if success_msg else ""),
        H2(f"Welcome, {user['username']}!", cls="text-2xl font-bold"),
        P("This dashboard is rendered using FastHTML's Python templates."),
        Div(
            A("View with Jinja Template", href="/dashboard/jinja", cls="btn btn-primary mr-2"),
            A("View with Python Template", href="/dashboard/python", cls="btn btn-secondary"),
            cls="mt-4"
        )
    )

@rt("/login")
def login_page(request, error_msg: Optional[str] = None, success_msg: Optional[str] = None):
    user = get_current_user(request)
    if user:
        return RedirectResponse("/dashboard", status_code=302)

    error_msg = error_msg or request.query_params.get("error")
    success_msg = success_msg or request.query_params.get("success")

    return Shell(
        "Login", None,
        (Div("❌ " + error_msg, cls="alert alert-error") if error_msg else ""),
        (Div("✅ " + success_msg, cls="alert alert-success") if success_msg else ""),
        Form(action=login_post, method='post', cls="card bg-base-100 shadow max-w-md mx-auto p-6 form-control space-y-3")(
            H2("Login", cls="card-title"),
            Input(id='username_or_email', name='username_or_email', placeholder='Username or Email', required=True, cls="input input-bordered w-full"),
            Input(id='password', name='password', type='password', placeholder='Password', required=True, cls="input input-bordered w-full"),
            Label(cls="cursor-pointer flex items-center gap-2 text-sm")(
                Input(id='remember_me', name='remember_me', type='checkbox', cls="checkbox checkbox-sm"),
                Span("Remember me for 30 days")
            ),
            Button('Login', cls="btn btn-primary w-full"),
            Div(A("Need an account? Register", href="/register", cls="link link-primary"), cls="pt-2 text-center")
        )
    )

@rt("/login_post", methods=["POST"])
async def login_post(username_or_email: str, password: str, remember_me: bool = False, request=None):
    if not username_or_email or not password:
        return RedirectResponse("/login?error=Please+enter+both+username/email+and+password", status_code=302)

    user = authenticate_user(username_or_email, password)

    if user:
        login_user(request, user, remember_me)
        return RedirectResponse("/dashboard?success=Successfully+logged+in!", status_code=302)

    return RedirectResponse("/login?error=Invalid+username/email+or+password", status_code=302)

@rt("/logout")
def logout(request):
    logout_user(request)
    return RedirectResponse("/?success=Logged+out+successfully", status_code=302)

@rt("/register")
def register_page(request):
    user = get_current_user(request)
    if user:
        return RedirectResponse("/dashboard", status_code=302)

    error_msg = request.query_params.get("error")

    return Shell(
        "Register", None,
        (Div(error_msg, cls="alert alert-error") if error_msg else ""),
        Form(action=register_post, method='post', cls="card bg-base-100 shadow max-w-md mx-auto p-6 form-control space-y-3")(
            H2("Create Account", cls="card-title"),
            Input(id='username', name='username', placeholder='Username', required=True, cls="input input-bordered w-full"),
            Input(id='email', name='email', type='email', placeholder='Email', required=True, cls="input input-bordered w-full"),
            Input(id='password', name='password', type='password', placeholder='Password', required=True, cls="input input-bordered w-full"),
            Input(id='confirm_password', name='confirm_password', type='password', placeholder='Confirm Password', required=True, cls="input input-bordered w-full"),
            Button('Register', cls="btn btn-primary w-full"),
            Div(A("Have an account? Login", href="/login", cls="link link-primary"), cls="pt-2 text-center")
        )
    )

@rt("/register_post", methods=["POST"])
async def register_post(username: str, email: str, password: str, confirm_password: str, request=None):
    from core.auth import create_user

    if not all([username, email, password, confirm_password]):
        return RedirectResponse("/register?error=Please+fill+in+all+fields", status_code=302)

    if password != confirm_password:
        return RedirectResponse("/register?error=Passwords+do+not+match", status_code=302)

    existing = query_one("SELECT id FROM user WHERE username = ? OR email = ?", [username, email])
    if existing:
        return RedirectResponse("/register?error=Username+or+email+already+exists", status_code=302)

    user_id = create_user(username, email, password)
    if user_id is None:
        return RedirectResponse("/register?error=Failed+to+create+account", status_code=302)

    new_user = query_one("SELECT id, username, email, is_admin FROM user WHERE id = ?", [user_id])
    login_user(request, new_user)
    return RedirectResponse("/dashboard?success=Welcome!+Account+created+successfully", status_code=302)

@rt("/account")
def account_page(request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    success_msg = request.query_params.get("success")
    error_msg = request.query_params.get("error")

    return Shell(
        "Account Settings", user,
        (Div(success_msg, cls="alert alert-success") if success_msg else (Div(error_msg, cls="alert alert-error") if error_msg else "")),
        Div(
            H2("Account Information", cls="text-xl font-semibold"),
            Div(
                P(Strong("Username:"), f" {user['username']}", cls="mb-1"),
                P(Strong("Email:"), f" {user['email']}", cls="mb-1"),
                P(Strong("Role:"), f" {'Administrator' if user['is_admin'] else 'User'}", cls="mb-1"),
                cls="space-y-1"
            ),
            cls="card bg-base-100 shadow p-6"
        ),
        Div(
            H3("Change Password", cls="text-lg font-semibold"),
            Form(method="post", action="/account/change-password", cls="space-y-3")(
                Div(cls="form-control")(
                    Label("Current Password", cls="label") ,
                    Input(name="current_password", type="password", required=True, cls="input input-bordered w-full")
                ),
                Div(cls="form-control")(
                    Label("New Password", cls="label"),
                    Input(name="new_password", type="password", required=True, minlength="8", placeholder="At least 8 characters", cls="input input-bordered w-full")
                ),
                Div(cls="form-control")(
                    Label("Confirm New Password", cls="label"),
                    Input(name="confirm_new_password", type="password", required=True, cls="input input-bordered w-full")
                ),
                Button("Change Password", type="submit", cls="btn btn-primary")
            ),
            cls="card bg-base-100 shadow p-6"
        )
    )

@rt("/account/change-password", methods=["POST"])
async def change_password_post(request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    form = await request.form()
    current_password = form.get("current_password", "")
    new_password = form.get("new_password", "")
    confirm_new_password = form.get("confirm_new_password", "")

    user_data = query_one("SELECT password_hash FROM user WHERE id = ?", [user["id"]])
    from core.auth import verify_password
    if not verify_password(current_password, user_data["password_hash"]):
        return RedirectResponse("/account?error=Current+password+is+incorrect", status_code=302)

    valid, error_msg = validate_password(new_password)
    if not valid:
        return RedirectResponse(f"/account?error={error_msg.replace(' ', '+')}", status_code=302)

    if new_password != confirm_new_password:
        return RedirectResponse("/account?error=New+passwords+do+not+match", status_code=302)

    from core.auth import hash_password
    new_password_hash = hash_password(new_password)
    execute("UPDATE user SET password_hash = ?, date_updated = datetime('now') WHERE id = ?",
            [new_password_hash, user["id"]])

    return RedirectResponse("/account?success=Password+changed+successfully", status_code=302)

@rt("/admin")
def admin_home(request):
    user = get_current_user(request)
    if not can_admin_access(user):
        return RedirectResponse("/login", status_code=302)

    users = query_all("SELECT id, username, email, is_admin FROM user ORDER BY id DESC")

    return Shell(
        "Admin Dashboard", user,
        H1("Administration Dashboard", cls="text-3xl font-bold"),
        Div(
            H2("User Management", cls="text-xl font-semibold mb-2"),
            P(f"Total Users: {len(users)}", cls="text-sm opacity-70 mb-2"),
            Div(
                Table(cls="table table-zebra w-full")(
                    Thead(Tr(Th("Username"), Th("Email"), Th("Role"), Th("Joined"), Th("Actions"))),
                    Tbody(*[
                        Tr(
                            Td(u['username']),
                            Td(u['email']),
                            Td(Span("Admin", cls="badge badge-warning") if u['is_admin'] else Span("User", cls="badge")),
                            Td(f"User #{u['id']}"),
                            Td(A("Edit", href=f"/admin/user/{u['id']}/edit", cls="btn btn-xs btn-outline"))
                        ) for u in users
                    ])
                ),
                cls="overflow-x-auto"
            ),
            cls="card bg-base-100 shadow p-6"
        )
    )

@rt("/admin/user/{user_id}/edit")
def admin_edit_user(request, user_id: int):
    current_user = get_current_user(request)
    if not can_admin_access(current_user):
        return RedirectResponse("/login", status_code=302)

    user_to_edit = query_one("SELECT id, username, email, is_admin FROM user WHERE id = ?", [user_id])
    if not user_to_edit:
        return RedirectResponse("/admin?error=User+not+found", status_code=302)

    return Shell(
        f"Edit User: {user_to_edit['username']}", current_user,
        Div(
            H1(f"Edit User: {user_to_edit['username']}", cls="text-2xl font-bold"),
            Form(method="post", action=f"/admin/user/{user_id}/edit", cls="space-y-4 max-w-lg")(
                Div(cls="form-control")(
                    Label("Username", cls="label"),
                    Input(name="username", value=user_to_edit["username"], required=True, cls="input input-bordered w-full")
                ),
                Div(cls="form-control")(
                    Label("Email", cls="label"),
                    Input(name="email", type="email", value=user_to_edit["email"], required=True, cls="input input-bordered w-full")
                ),
                Label(cls="cursor-pointer flex items-center gap-2 text-sm")(
                    Input(name="is_admin", type="checkbox", checked=user_to_edit["is_admin"], cls="checkbox"),
                    Span("Administrator")
                ),
                Div(
                    Button("Update User", type="submit", cls="btn btn-primary mr-2"),
                    A("Cancel", href="/admin", cls="btn btn-outline"),
                    cls="pt-2"
                )
            ),
            cls="card bg-base-100 shadow p-6"
        )
    )

@rt("/admin/user/{user_id}/edit", methods=["POST"])
async def admin_update_user(request, user_id: int):
    current_user = get_current_user(request)
    if not can_admin_access(current_user):
        return RedirectResponse("/login", status_code=302)

    form_data = await request.form()
    username = form_data.get("username", "").strip()
    email = form_data.get("email", "").strip()
    is_admin = form_data.get("is_admin") == "on"

    if not username or not email:
        return RedirectResponse(f"/admin/user/{user_id}/edit?error=Username+and+email+are+required", status_code=302)

    existing = query_one("SELECT id FROM user WHERE (username = ? OR email = ?) AND id != ?", [username, email, user_id])
    if existing:
        return RedirectResponse(f"/admin/user/{user_id}/edit?error=Username+or+email+already+in+use", status_code=302)

    execute(
        "UPDATE user SET username = ?, email = ?, is_admin = ? WHERE id = ?",
        [username, email, is_admin, user_id]
    )

    return RedirectResponse("/admin?success=User+updated+successfully", status_code=302)

# Click-to-Edit Pattern Demo Routes
from patterns.click_to_edit import Contact, get_contact_display, get_contact_edit_form, update_contact

# In-memory storage for demo (in real app, use database)
demo_contacts = {
    1: Contact(name="John Doe", email="john@example.com"),
    2: Contact(name="Jane Smith", email="jane@example.com"),
    3: Contact(name="Bob Johnson", email="bob@example.com")
}

@rt("/patterns")
def patterns_page(request):
    """Demo page showing available HTMX patterns"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    return Shell(
        "HTMX Patterns Demo",
        user,
        H1("🚀 HTMX Patterns Demo", cls="text-3xl font-bold mb-6"),
        Div(
            H2("Click to Edit Pattern", cls="text-2xl font-semibold mb-4"),
            P("Click on any contact below to edit inline without page refresh.", cls="mb-4"),
            Div(
                *[get_contact_display(contact, contact_id) for contact_id, contact in demo_contacts.items()],
                cls="space-y-4"
            ),
            cls="card bg-base-100 shadow p-6 mb-8"
        ),
        Div(
            H2("More Patterns Coming Soon", cls="text-2xl font-semibold mb-4"),
            Ul(
                Li("Bulk Update - Edit multiple items at once"),
                Li("Infinite Scroll - Load content as you scroll"),
                Li("Active Search - Real-time search with debouncing"),
                Li("Dialogs - Modal dialogs with HTMX"),
                cls="list-disc list-inside space-y-2"
            ),
            cls="card bg-base-100 shadow p-6"
        )
    )

@rt("/contact/{contact_id}/edit")
def get_contact_edit(contact_id: int, request):
    """Get the edit form for a contact"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    contact = demo_contacts.get(contact_id)
    if not contact:
        return Div("Contact not found", cls="alert alert-error")

    return get_contact_edit_form(contact, contact_id)

@rt("/contact/{contact_id}", methods=["PUT"])
async def update_contact_route(request, contact_id: int):
    """Update a contact and return the display view"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    form_data = await request.form()
    name = form_data.get("name", "").strip()
    email = form_data.get("email", "").strip()

    if not name or not email:
        return Div("Name and email are required", cls="alert alert-error")

    # Update in-memory storage
    updated_contact = Contact(name=name, email=email)
    demo_contacts[contact_id] = updated_contact

    return get_contact_display(updated_contact, contact_id)

# Analytics Routes
@rt("/analytics")
def analytics_page(request):
    """Analytics overview page"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Get selected date range (default 30 days)
    try:
        selected_days = int(request.query_params.get("days", 30))
    except ValueError:
        selected_days = 30
    
    # Cap at reasonable max
    if selected_days > 999999:
        selected_days = 999999
    
    # Get summary and recent earnings
    summary = get_earnings_summary(user['id'], days=selected_days)
    earnings = get_earnings_by_date(user['id'], limit=100)  # Show more for longer ranges
    chart_data = get_chart_data(user['id'], days=selected_days)
    
    messages = []
    if request.query_params.get("success"):
        messages.append(request.query_params.get("success"))
    
    errors = []
    if request.query_params.get("error"):
        errors.append(request.query_params.get("error"))
    
    return templates.TemplateResponse("analytics/overview.html", {
        "request": request,
        "user": user,
        "summary": summary,
        "earnings": earnings,
        "chart_data": chart_data,
        "selected_days": selected_days,
        "messages": messages,
        "errors": errors
    })

@rt("/analytics/upload", methods=["POST"])
async def analytics_upload(request):
    """Handle CSV upload"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    try:
        form = await request.form()
        platform = form.get("platform", "onlyfans")
        csv_file = form.get("csv_file")
        
        if not csv_file:
            return RedirectResponse("/analytics?error=No+file+uploaded", status_code=302)
        
        # Read file content
        content = await csv_file.read()
        
        # Parse CSV
        records = parse_csv_upload(content, platform)
        
        if not records:
            return RedirectResponse("/analytics?error=No+valid+data+found+in+CSV", status_code=302)
        
        # Import to database
        count = import_earnings(user['id'], records)
        
        return RedirectResponse(
            f"/analytics?success=Imported+{count}+earnings+records", 
            status_code=302
        )
    
    except Exception as e:
        print(f"Upload error: {e}")
        return RedirectResponse(
            f"/analytics?error=Upload+failed:+{str(e)}", 
            status_code=302
        )

@rt("/analytics/export")
def analytics_export(request):
    """Export earnings data as CSV"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Get selected date range
    try:
        selected_days = int(request.query_params.get("days", 30))
    except ValueError:
        selected_days = 30
    
    # Generate CSV
    csv_content = export_earnings_csv(user['id'], days=selected_days)
    
    # Return as downloadable file
    from datetime import datetime
    filename = f"earnings_export_{datetime.now().strftime('%Y%m%d')}.csv"
    
    from starlette.responses import Response
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )

# Messages Routes
@rt("/messages")
def messages_page(request):
    """Messages inbox page"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Get search and filter params
    search_query = request.query_params.get("search", "").strip()
    tier_filter = request.query_params.get("tier", "").strip()
    
    threads = get_threads_list(user['id'], search=search_query, tier=tier_filter)
    
    return templates.TemplateResponse("messages/inbox.html", {
        "request": request,
        "user": user,
        "threads": threads,
        "active_thread": None,
        "messages": [],
        "templates": get_templates(user['id']),
        "format_cents": format_cents_msg,
        "search_query": search_query,
        "tier_filter": tier_filter
    })

@rt("/messages/thread/{thread_id}")
def messages_thread(request, thread_id: int):
    """View specific thread"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    thread = get_thread_with_fan(thread_id)
    if not thread or thread['user_id'] != user['id']:
        return RedirectResponse("/messages", status_code=302)
    
    # Mark as read
    mark_thread_read(thread_id)
    
    # Get search and filter params
    search_query = request.query_params.get("search", "").strip()
    tier_filter = request.query_params.get("tier", "").strip()
    
    threads = get_threads_list(user['id'], search=search_query, tier=tier_filter)
    messages = get_thread_messages(thread_id)
    
    return templates.TemplateResponse("messages/inbox.html", {
        "request": request,
        "user": user,
        "threads": threads,
        "active_thread": thread,
        "messages": messages,
        "templates": get_templates(user['id']),
        "format_cents": format_cents_msg,
        "search_query": search_query,
        "tier_filter": tier_filter
    })

@rt("/messages/send", methods=["POST"])
async def messages_send(request):
    """Send a message"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    thread_id = int(form.get("thread_id"))
    text = form.get("text", "").strip()
    
    if not text:
        return RedirectResponse(f"/messages/thread/{thread_id}", status_code=302)
    
    # Verify thread belongs to user
    thread = get_thread_with_fan(thread_id)
    if not thread or thread['user_id'] != user['id']:
        return RedirectResponse("/messages", status_code=302)
    
    # Send message
    send_message(thread_id, from_creator=True, text=text)
    
    # Return chat bubble partial for HTMX
    return templates.TemplateResponse("messages/partials/chat_bubble.html", {
        "request": request,
        "from_creator": True,
        "text": text,
        "sent_at": "Just now"
    })

@rt("/messages/new", methods=["POST"])
async def messages_new(request):
    """Create new conversation"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    username = form.get("username", "").strip().replace("@", "")
    platform = form.get("platform", "onlyfans")
    initial_message = form.get("initial_message", "").strip()
    
    if not username:
        return RedirectResponse("/messages?error=Username+required", status_code=302)
    
    # Create fan and thread
    fan_id = get_or_create_fan(user['id'], username, platform)
    thread_id = get_or_create_thread(user['id'], fan_id)
    
    # Send initial message if provided
    if initial_message:
        send_message(thread_id, from_creator=True, text=initial_message)
    
    return RedirectResponse(f"/messages/thread/{thread_id}", status_code=302)

# Message Templates Routes
@rt("/messages/templates")
def templates_page(request):
    """Template management page"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    templates_list = get_templates(user['id'])
    
    messages = []
    if request.query_params.get("success"):
        messages.append(request.query_params.get("success"))
    
    return templates.TemplateResponse("messages/templates.html", {
        "request": request,
        "user": user,
        "templates": templates_list,
        "messages": messages
    })

@rt("/messages/templates/create", methods=["POST"])
async def templates_create(request):
    """Create new template"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    name = form.get("name", "").strip()
    body = form.get("body", "").strip()
    category = form.get("category", "").strip()
    
    if not name or not body:
        return RedirectResponse("/messages/templates?error=Name+and+body+required", status_code=302)
    
    create_template(user['id'], name, body, category)
    
    return RedirectResponse("/messages/templates?success=Template+created", status_code=302)

@rt("/messages/templates/{template_id}/edit", methods=["POST"])
async def templates_edit_route(request, template_id: int):
    """Edit template"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    name = form.get("name", "").strip()
    body = form.get("body", "").strip()
    category = form.get("category", "").strip()
    
    if not name or not body:
        return RedirectResponse("/messages/templates?error=Name+and+body+required", status_code=302)
    
    update_template(template_id, name, body, category)
    
    return RedirectResponse("/messages/templates?success=Template+updated", status_code=302)

@rt("/messages/templates/{template_id}/delete", methods=["POST"])
async def templates_delete_route(request, template_id: int):
    """Delete template"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    delete_template(template_id)
    
    return RedirectResponse("/messages/templates?success=Template+deleted", status_code=302)

@rt("/messages/search")
def messages_search(request):
    """HTMX search endpoint - returns just the threads list"""
    user = get_current_user(request)
    if not user:
        return Response("", status_code=401)
    
    # Get search and filter params
    search_query = request.query_params.get("search", "").strip()
    tier_filter = request.query_params.get("tier_filter", "").strip()
    
    threads = get_threads_list(user['id'], search=search_query, tier=tier_filter)
    
    return templates.TemplateResponse("messages/partials/threads_list.html", {
        "request": request,
        "threads": threads,
        "active_thread": None,
        "format_cents": format_cents_msg,
        "search_query": search_query
    })

@rt("/messages/template/use", methods=["POST"])
async def template_use_route(request):
    """Use a template - fills variables and redirects back to thread"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    template_id = int(form.get("template_id"))
    thread_id = form.get("thread_id")
    
    if not thread_id:
        return RedirectResponse("/messages?error=No+thread+selected", status_code=302)
    
    thread_id = int(thread_id)
    
    # Get thread and fan info
    thread = get_thread_with_fan(thread_id)
    if not thread or thread['user_id'] != user['id']:
        return RedirectResponse("/messages", status_code=302)
    
    # Get and use template
    from core.messages import use_template, fill_template_vars
    template_body = use_template(template_id)
    
    if not template_body:
        return RedirectResponse(f"/messages/thread/{thread_id}?error=Template+not+found", status_code=302)
    
    # Fill variables
    fan_name = thread.get('display_name') or thread.get('username')
    filled_text = fill_template_vars(template_body, fan_name, user['username'])
    
    # Send the message automatically
    send_message(thread_id, from_creator=True, text=filled_text, template_id=template_id)
    
    return RedirectResponse(f"/messages/thread/{thread_id}", status_code=302)

# AI Scripts Routes
@rt("/scripts")
def scripts_page(request):
    """AI Scripts/Caption generator page"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    messages = []
    if request.query_params.get("success"):
        messages.append(request.query_params.get("success"))
    
    errors = []
    if request.query_params.get("error"):
        errors.append(request.query_params.get("error"))
    
    # Test AI provider connection
    ai_status = test_ai_provider_connection()
    
    tab = request.query_params.get("tab", "captions")
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": tab,
        "messages": messages,
        "errors": errors,
        "ai_status": ai_status
    })

@rt("/scripts/generate", methods=["POST"])
async def scripts_generate(request):
    """Generate captions"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    content_type = form.get("content_type", "").strip()
    tone = form.get("tone", "friendly")
    length = form.get("length", "medium")
    context = form.get("context", "").strip()
    count = int(form.get("count", 3))
    
    if not content_type:
        return RedirectResponse("/scripts?error=Content+type+required", status_code=302)
    
    # Generate captions
    captions = generate_captions(content_type, tone, length, context, count)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "captions",
        "generated_captions": captions
    })

@rt("/scripts/ideas", methods=["POST"])
async def scripts_ideas(request):
    """Generate content ideas"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    niche = form.get("niche", "content creator").strip()
    performance = form.get("performance", "").strip()
    count = int(form.get("count", 5))
    
    # Generate ideas
    ideas = generate_content_ideas(niche, performance, count)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "ideas",
        "generated_ideas": ideas
    })

@rt("/scripts/dm-response", methods=["POST"])
async def scripts_dm_response(request):
    """Generate DM responses"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    fan_message = form.get("fan_message", "").strip()
    fan_tier = form.get("fan_tier", "subscriber")
    tone = form.get("tone", "flirty")
    
    responses = generate_dm_response(fan_message, fan_tier, tone)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "dm",
        "dm_responses": responses
    })

@rt("/scripts/ppv-description", methods=["POST"])
async def scripts_ppv(request):
    """Generate PPV description"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    content_type = form.get("content_type", "Photo set")
    theme = form.get("theme", "").strip()
    vibe = form.get("vibe", "teasing")
    
    description = generate_ppv_description(content_type, theme, vibe)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "ppv",
        "ppv_description": description
    })

@rt("/scripts/bio", methods=["POST"])
async def scripts_bio(request):
    """Generate profile bio"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    niche = form.get("niche", "").strip()
    personality = form.get("personality", "").strip()
    selling_point = form.get("selling_point", "").strip()
    
    bio = generate_profile_bio(niche, personality, selling_point)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "bio",
        "profile_bio": bio
    })

@rt("/scripts/reengage", methods=["POST"])
async def scripts_reengage(request):
    """Generate re-engagement messages"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    days_inactive = int(form.get("days_inactive", 30))
    fan_tier = form.get("fan_tier", "subscriber")
    
    messages = generate_reengagement(days_inactive, fan_tier)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "reengage",
        "reengage_messages": messages
    })

@rt("/scripts/story", methods=["POST"])
async def scripts_story(request):
    """Generate a story"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    people = form.get("people", "a couple").strip()
    plot = form.get("plot", "Unexpected encounter")
    length = int(form.get("length", 3))
    spice_level = int(form.get("spice_level", 5))
    
    story = generate_story(people, plot, length, spice_level)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "story",
        "generated_story": story
    })

@rt("/scripts/show-planner", methods=["POST"])
async def scripts_show_planner(request):
    """Generate show/PPV choreography"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    content_type = form.get("content_type", "Live show")
    duration = int(form.get("duration", 15))
    activity_count = int(form.get("activity_count") or 0)
    resources = form.get("resources", "").strip()
    vibe = form.get("vibe", "Playful & teasing")
    special = form.get("special", "").strip()
    
    plan = generate_show_plan(content_type, duration, activity_count, resources, vibe, special)
    
    return templates.TemplateResponse("scripts/generator_tabs.html", {
        "request": request,
        "user": user,
        "tab": "show",
        "show_plan": plan
    })

# Content Planner Routes
@rt("/planner")
def planner_page(request):
    """Content planner calendar view"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    from datetime import datetime
    import calendar
    
    # Get year/month from query params or use current
    try:
        year = int(request.query_params.get("year", datetime.now().year))
        month = int(request.query_params.get("month", datetime.now().month))
    except ValueError:
        year = datetime.now().year
        month = datetime.now().month
    
    # Get calendar data
    calendar_data = get_calendar_data(user['id'], year, month)
    stats = get_stats_summary(user['id'], year, month)
    
    # Get wardrobe items for user (for the dropdown)
    from core.wardrobe import get_all_items
    wardrobe_items = get_all_items(user['id'])
    
    # Build calendar weeks
    cal = calendar.monthcalendar(year, month)
    calendar_weeks = []
    today = datetime.now().date()
    
    for week in cal:
        week_data = []
        for day_num in week:
            if day_num == 0:
                week_data.append(None)
            else:
                date_str = f"{year}-{month:02d}-{day_num:02d}"
                day_date = datetime(year, month, day_num).date()
                week_data.append({
                    'day': day_num,
                    'date': date_str,
                    'is_today': day_date == today,
                    'posts': calendar_data.get(date_str, [])
                })
        calendar_weeks.append(week_data)
    
    # Calculate prev/next month
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year
    
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year
    
    month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    
    # Get wardrobe items for all posts (for display)
    all_post_ids = [post['id'] for date_posts in calendar_data.values() for post in date_posts]
    post_wardrobe_map = get_wardrobe_for_posts(all_post_ids) if all_post_ids else {}
    
    return templates.TemplateResponse("planner/calendar.html", {
        "request": request,
        "user": user,
        "year": year,
        "month": month,
        "month_name": month_names[month],
        "today": datetime.now().strftime('%Y-%m-%d'),
        "calendar_weeks": calendar_weeks,
        "calendar_data": calendar_data,
        "stats": stats,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
        "calendar_connected": is_calendar_connected(user['id']),
        "wardrobe_items": wardrobe_items,
        "post_wardrobe_map": post_wardrobe_map,
        "format_cents": format_cents_planner
    })

@rt("/planner/create", methods=["POST"])
async def planner_create(request):
    """Create a new scheduled post"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    post_date = form.get("post_date")
    post_type = form.get("post_type")
    title = form.get("title", "").strip()
    caption = form.get("caption", "").strip()
    notes = form.get("notes", "").strip()
    status = form.get("status", "draft")
    
    # Convert revenue to cents
    revenue_target = 0
    if form.get("revenue_target"):
        try:
            revenue_target = int(float(form.get("revenue_target")) * 100)
        except ValueError:
            revenue_target = 0
    
    post_id = create_post(user['id'], post_date, post_type, title, caption, notes, revenue_target, status)
    
    # Link wardrobe items if selected
    wardrobe_ids = form.getlist("wardrobe_ids")
    if wardrobe_ids:
        link_wardrobe_to_post(post_id, [int(id) for id in wardrobe_ids])
    
    return RedirectResponse("/planner?success=Post+created+successfully", status_code=302)

@rt("/planner/{post_id}/update", methods=["POST"])
async def planner_update(request, post_id: int):
    """Update a scheduled post"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Verify ownership
    post = get_post(post_id)
    if not post or post['user_id'] != user['id']:
        return RedirectResponse("/planner", status_code=302)
    
    form = await request.form()
    
    # Convert revenue to cents
    revenue_target = None
    if form.get("revenue_target"):
        try:
            revenue_target = int(float(form.get("revenue_target")) * 100)
        except ValueError:
            pass
    
    actual_revenue = None
    if form.get("actual_revenue"):
        try:
            actual_revenue = int(float(form.get("actual_revenue")) * 100)
        except ValueError:
            pass
    
    update_post(
        post_id,
        post_date=form.get("post_date"),
        post_type=form.get("post_type"),
        status=form.get("status"),
        title=form.get("title"),
        caption=form.get("caption"),
        notes=form.get("notes"),
        revenue_target=revenue_target,
        actual_revenue=actual_revenue
    )
    
    # Update wardrobe links
    wardrobe_ids = form.getlist("wardrobe_ids")
    if wardrobe_ids:
        link_wardrobe_to_post(post_id, [int(id) for id in wardrobe_ids])
    else:
        # Clear all links if none selected
        link_wardrobe_to_post(post_id, [])
    
    return RedirectResponse("/planner", status_code=302)

@rt("/planner/{post_id}/delete")
def planner_delete(request, post_id: int):
    """Delete a scheduled post"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Verify ownership
    post = get_post(post_id)
    if not post or post['user_id'] != user['id']:
        return RedirectResponse("/planner", status_code=302)
    
    delete_post(post_id)
    
    return RedirectResponse("/planner?success=Post+deleted", status_code=302)

# Wardrobe Routes
@rt("/wardrobe")
def wardrobe_page(request):
    """Wardrobe gallery view"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    from datetime import datetime
    
    # Get filters
    category_filter = request.query_params.get("category", "all")
    sort_by = request.query_params.get("sort", "created_at")
    
    # Get items and stats
    items = get_all_items(user['id'], category=category_filter if category_filter != "all" else None, sort_by=sort_by)
    stats = get_wardrobe_stats(user['id'])
    top_performers = get_top_performers(user['id'], limit=5)
    
    return templates.TemplateResponse("wardrobe/gallery.html", {
        "request": request,
        "user": user,
        "items": items,
        "stats": stats,
        "top_performers": top_performers,
        "category_filter": category_filter,
        "sort_by": sort_by,
        "today": datetime.now().strftime('%Y-%m-%d'),
        "format_cents": format_cents_wardrobe
    })

@rt("/wardrobe/create", methods=["POST"])
async def wardrobe_create(request):
    """Create a new wardrobe item"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    
    create_item(
        user['id'],
        name=form.get("name", "").strip(),
        description=form.get("description", "").strip(),
        category=form.get("category", "other"),
        tags=form.get("tags", "").strip(),
        color_primary=form.get("color_primary", "").strip(),
        photo_url=form.get("photo_url", "").strip(),
        notes=form.get("notes", "").strip()
    )
    
    return RedirectResponse("/wardrobe?success=Item+added+to+wardrobe", status_code=302)

@rt("/wardrobe/{item_id}/update", methods=["POST"])
async def wardrobe_update(request, item_id: int):
    """Update a wardrobe item"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Verify ownership
    item = get_item(item_id)
    if not item or item['user_id'] != user['id']:
        return RedirectResponse("/wardrobe", status_code=302)
    
    form = await request.form()
    
    update_item(
        item_id,
        name=form.get("name"),
        description=form.get("description"),
        category=form.get("category"),
        tags=form.get("tags"),
        color_primary=form.get("color_primary"),
        photo_url=form.get("photo_url"),
        notes=form.get("notes")
    )
    
    return RedirectResponse("/wardrobe", status_code=302)

@rt("/wardrobe/{item_id}/delete")
def wardrobe_delete(request, item_id: int):
    """Delete a wardrobe item"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Verify ownership
    item = get_item(item_id)
    if not item or item['user_id'] != user['id']:
        return RedirectResponse("/wardrobe", status_code=302)
    
    delete_item(item_id)
    
    return RedirectResponse("/wardrobe", status_code=302)

@rt("/wardrobe/{item_id}/wear", methods=["POST"])
async def wardrobe_record_wear(request, item_id: int):
    """Record wearing an item with performance data"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    # Verify ownership
    item = get_item(item_id)
    if not item or item['user_id'] != user['id']:
        return RedirectResponse("/wardrobe", status_code=302)
    
    form = await request.form()
    
    # Convert to cents
    tips = 0
    ppv_revenue = 0
    
    if form.get("tips"):
        try:
            tips = int(float(form.get("tips")) * 100)
        except ValueError:
            pass
    
    if form.get("ppv_revenue"):
        try:
            ppv_revenue = int(float(form.get("ppv_revenue")) * 100)
        except ValueError:
            pass
    
    update_performance(item_id, tips=tips, ppv_revenue=ppv_revenue, last_worn_date=form.get("last_worn_date"))
    
    return RedirectResponse("/wardrobe?success=Wear+recorded+successfully", status_code=302)

# Google Calendar Sync Routes
@rt("/calendar/connect")
def calendar_connect(request):
    """Initiate Google Calendar OAuth flow."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    try:
        redirect_uri = f"{get_external_base_url(request)}/calendar/oauth/callback"
        flow = create_oauth_flow(redirect_uri)
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        # Store state in session
        request.session['oauth_state'] = state
        request.session['user_id'] = user['id']
        
        return RedirectResponse(authorization_url, status_code=302)
    
    except FileNotFoundError as e:
        return RedirectResponse("/planner?error=" + str(e).replace(' ', '+'), status_code=302)


@rt("/calendar/oauth/callback")
def calendar_oauth_callback(request):
    """Handle OAuth callback from Google."""
    user_id = request.session.get('user_id')
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    
    try:
        redirect_uri = f"{get_external_base_url(request)}/calendar/oauth/callback"
        flow = create_oauth_flow(redirect_uri)
        flow.fetch_token(code=request.query_params.get('code'))
        
        credentials = flow.credentials
        save_calendar_auth(
            user_id,
            credentials.token,
            credentials.refresh_token,
            credentials.expiry.isoformat() if credentials.expiry else None,
            'primary'
        )
        
        return RedirectResponse("/planner?success=Google+Calendar+connected!", status_code=302)
    
    except Exception as e:
        print(f"OAuth error: {e}")
        return RedirectResponse("/planner?error=Failed+to+connect+calendar", status_code=302)


@rt("/calendar/disconnect")
def calendar_disconnect_route(request):
    """Disconnect Google Calendar."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    disconnect_calendar(user['id'])
    return RedirectResponse("/planner?success=Calendar+disconnected", status_code=302)


@rt("/calendar/sync")
def calendar_sync_route(request):
    """Sync all scheduled posts to Google Calendar."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    from datetime import datetime, timedelta
    from core.planner import get_posts_by_date_range
    
    # Get all future scheduled posts
    today = datetime.now().strftime('%Y-%m-%d')
    future = (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
    posts = get_posts_by_date_range(user['id'], today, future, status='scheduled')
    
    results = sync_all_posts(user['id'], posts)
    
    return RedirectResponse(
        f"/planner?success=Synced+{results['success']}+posts+to+calendar", 
        status_code=302
    )

# Export/Import Routes
@rt("/export/all")
def export_all_route(request):
    """Export all data as individual CSV files in a zip."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    import zipfile
    import io
    
    exports = export_all_data(user['id'])
    
    # Create zip file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for module_name, csv_content in exports.items():
            zip_file.writestr(f"{module_name}.csv", csv_content)
    
    zip_buffer.seek(0)
    filename = f"creatorops_export_{datetime.now().strftime('%Y%m%d')}.zip"
    
    return Response(
        content=zip_buffer.getvalue(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )

@rt("/export/backup")
def export_backup_route(request):
    """Export complete backup as JSON."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    backup_json = export_full_backup(user['id'])
    filename = f"creatorops_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    return Response(
        content=backup_json,
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )

# Webhook Routes
@rt("/webhooks")
def webhooks_page(request):
    """Webhooks management page."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    webhooks = get_user_webhooks(user['id'])
    
    return templates.TemplateResponse("webhooks.html", {
        "request": request,
        "user": user,
        "webhooks": webhooks,
        "event_types": EVENT_TYPES
    })

@rt("/webhooks/create", methods=["POST"])
async def webhook_create(request):
    """Create a new webhook."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    create_webhook(
        user['id'],
        form.get("name", "").strip(),
        form.get("url", "").strip(),
        form.get("event_type"),
        form.get("secret_key", "").strip()
    )
    
    return RedirectResponse("/webhooks?success=Webhook+created", status_code=302)

@rt("/webhooks/{webhook_id}/toggle")
def webhook_toggle(request, webhook_id: int):
    """Toggle webhook active state."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    webhook = query_one("SELECT * FROM webhook_config WHERE id = ?", [webhook_id])
    if webhook and webhook['user_id'] == user['id']:
        toggle_webhook(webhook_id, not webhook['is_active'])
    
    return RedirectResponse("/webhooks", status_code=302)

@rt("/webhooks/{webhook_id}/delete")
def webhook_delete_route(request, webhook_id: int):
    """Delete a webhook."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    webhook = query_one("SELECT * FROM webhook_config WHERE id = ?", [webhook_id])
    if webhook and webhook['user_id'] == user['id']:
        delete_webhook(webhook_id)
    
    return RedirectResponse("/webhooks?success=Webhook+deleted", status_code=302)

# Billing Routes
@rt("/billing")
def billing_page(request):
    """Billing and subscription management."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    plan_info = get_user_plan(user['id'])
    payments = query_all("SELECT * FROM payment WHERE user_id = ? ORDER BY created_at DESC LIMIT 10", [user['id']])
    stripe_customer = query_one("SELECT stripe_customer_id FROM user WHERE id = ?", [user['id']])
    
    return templates.TemplateResponse("billing.html", {
        "request": request,
        "user": user,
        "plan_info": plan_info,
        "plans": PLANS,
        "payments": payments,
        "stripe_customer_id": stripe_customer['stripe_customer_id'] if stripe_customer else None
    })

@rt("/billing/checkout", methods=["POST"])
async def billing_checkout(request):
    """Create Stripe checkout session."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    form = await request.form()
    plan = form.get("plan")
    
    try:
        # Get trial days from plan config
        trial_days = PLANS.get(plan, {}).get('trial_days', 0)
        
        checkout_url = create_checkout_session(
            user['id'],
            plan,
            f"{request.base_url}billing?success=Subscription+activated",
            f"{request.base_url}billing?error=Checkout+canceled",
            trial_days=trial_days
        )
        return RedirectResponse(checkout_url, status_code=302)
    except Exception as e:
        return RedirectResponse(f"/billing?error={str(e)}", status_code=302)

@rt("/billing/portal", methods=["POST"])
def billing_portal(request):
    """Redirect to Stripe billing portal."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    
    try:
        portal_url = create_billing_portal_session(
            user['id'],
            f"{request.base_url}billing"
        )
        return RedirectResponse(portal_url, status_code=302)
    except Exception as e:
        return RedirectResponse(f"/billing?error={str(e)}", status_code=302)

@rt("/webhooks/stripe", methods=["POST"])
async def stripe_webhook(request):
    """Handle Stripe webhooks."""
    import stripe
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except Exception as e:
        return Response(content=str(e), status_code=400)
    
    # Handle events
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        subscription_id = session.get('subscription')
        if subscription_id:
            subscription = stripe.Subscription.retrieve(subscription_id)
            handle_subscription_created(subscription)
    
    elif event['type'] == 'customer.subscription.updated':
        handle_subscription_updated(event['data']['object'])
    
    elif event['type'] == 'customer.subscription.deleted':
        handle_subscription_deleted(event['data']['object'])
    
    elif event['type'] == 'payment_intent.succeeded':
        handle_payment_succeeded(event['data']['object'])
    
    return Response(content='{"status": "success"}', media_type="application/json")

# Chat Assistant Routes
@rt("/chat/usage")
def chat_usage_api(request):
    """Get user's chat usage."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    try:
        usage = get_usage_this_month(user['id'])
        return Response(content=json.dumps(usage), media_type="application/json")
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(content=json.dumps({"error": str(e)}), status_code=500, media_type="application/json")

@rt("/chat/threads")
def chat_threads_api(request):
    """Get user's chat threads."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    try:
        threads = get_user_threads(user['id'])
        return Response(content=json.dumps(threads, default=str), media_type="application/json")
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(content=json.dumps({"error": str(e)}), status_code=500, media_type="application/json")

@rt("/chat/models")
def chat_models_api(request):
    """Get chat-allowed models for the configured provider."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")

    models = get_chat_available_models()
    return Response(
        content=json.dumps({
            "models": models,
            "default_model": models[0] if models else None,
        }),
        media_type="application/json"
    )

@rt("/chat/thread/create", methods=["POST"])
async def chat_create_thread(request):
    """Create new chat thread."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    try:
        data = await request.json()
        title = data.get('title', 'New Chat')
        thread_id = create_thread(user['id'], title)
        
        return Response(content=json.dumps({'thread_id': thread_id}), media_type="application/json")
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(content=json.dumps({"error": str(e)}), status_code=500, media_type="application/json")

@rt("/chat/thread/{thread_id}/messages")
def chat_thread_messages(request, thread_id: int):
    """Get thread messages."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    messages = get_thread_messages(thread_id)
    return Response(content=json.dumps(messages, default=str), media_type="application/json")

@rt("/chat/thread/{thread_id}/send", methods=["POST"])
async def chat_send_message(request, thread_id: int):
    """Send message and get AI response."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    data = await request.json()
    message = data.get('message', '').strip()
    
    if not message:
        return Response(content='{"error": "Message required"}', status_code=400, media_type="application/json")
    
    ai_response = send_chat_message(thread_id, message, user['id'])
    
    if ai_response is None:
        return Response(content='{"error": "Assistant message limit reached for this billing period."}', status_code=429, media_type="application/json")
    
    return Response(content=json.dumps({'response': ai_response}), media_type="application/json")

@rt("/chat/thread/{thread_id}")
def chat_thread_info(request, thread_id: int):
    """Get thread info for settings."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    thread = query_one("SELECT * FROM chat_thread WHERE id = ? AND user_id = ?", [thread_id, user['id']])
    return Response(content=json.dumps(thread, default=str), media_type="application/json")

@rt("/chat/thread/{thread_id}/settings", methods=["POST"])
async def chat_thread_settings(request, thread_id: int):
    """Update thread settings."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    data = await request.json()
    model = data.get('model')
    system_prompt = data.get('system_prompt', '')
    
    execute("""
        UPDATE chat_thread 
        SET model_name = ?, system_prompt = ?
        WHERE id = ? AND user_id = ?
    """, [model, system_prompt, thread_id, user['id']])
    
    return Response(content='{"status": "updated"}', media_type="application/json")

@rt("/chat/thread/{thread_id}/delete", methods=["POST"])
def chat_delete_thread(request, thread_id: int):
    """Delete a thread."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    execute("DELETE FROM chat_thread WHERE id = ? AND user_id = ?", [thread_id, user['id']])
    return Response(content='{"status": "deleted"}', media_type="application/json")

@rt("/chat/prompts")
def chat_prompts_list(request):
    """Get user's saved prompts."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    prompts = get_saved_prompts(user['id'])
    return Response(content=json.dumps(prompts, default=str), media_type="application/json")

@rt("/chat/prompts/save", methods=["POST"])
async def chat_prompts_save(request):
    """Save a prompt to library."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    data = await request.json()
    name = data.get('name', '').strip()
    prompt_text = data.get('prompt_text', '').strip()
    category = data.get('category', '')
    
    if not name or not prompt_text:
        return Response(content='{"error": "Name and text required"}', status_code=400, media_type="application/json")
    
    prompt_id = save_prompt(user['id'], name, prompt_text, category)
    return Response(content=json.dumps({'prompt_id': prompt_id}), media_type="application/json")

@rt("/chat/prompts/{prompt_id}/delete", methods=["POST"])
def chat_prompts_delete(request, prompt_id: int):
    """Delete a prompt."""
    user = get_current_user(request)
    if not user:
        return Response(content='{"error": "Not authenticated"}', status_code=401, media_type="application/json")
    
    # Verify ownership before deleting
    prompt = query_one("SELECT user_id FROM saved_prompt WHERE id = ?", [prompt_id])
    if prompt and prompt['user_id'] == user['id']:
        delete_prompt(prompt_id)
        return Response(content='{"status": "deleted"}', media_type="application/json")
    
    return Response(content='{"error": "Not found"}', status_code=404, media_type="application/json")

serve(host='0.0.0.0', port=5001)
