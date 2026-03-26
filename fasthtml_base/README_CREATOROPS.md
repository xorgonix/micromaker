# CreatorOps MVP - Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Start the Server
```bash
cd D:\dev\MicroMaker\fasthtml_base
.venv\Scripts\python.exe app\app.py
```

Server will start at: **http://localhost:5001**

### 2. Login
- Username: `admin`
- Password: `supersecret`

### 3. Upload Sample Data
1. Go to Dashboard
2. Click "Upload CSV"
3. Select: `D:\dev\MicroMaker\sample_earnings.csv`
4. Watch your analytics populate!

---

## 📱 Main Features

### 💰 Analytics
- **CSV Upload**: Import earnings from OnlyFans/Patreon
- **Revenue Tracking**: Subs, Tips, PPV breakdown
- **KPI Dashboard**: 30-day summaries with trends
- **Subscriber Metrics**: Track growth, churn, retention

**Navigate to**: `/analytics`

### 💬 Messages  
- **Fan Inbox**: Manage conversations with fans
- **Templates**: Create reusable message templates
- **Live Updates**: HTMX-powered real-time messaging
- **Spend Tracking**: See total spend per fan

**Navigate to**: `/messages`

### 🎯 Dashboard
- **Unified Overview**: All KPIs in one place
- **Recent Activity**: Latest earnings and messages
- **Quick Actions**: Fast access to common tasks

**Navigate to**: `/dashboard`

---

## 🗂️ Navigation

```
Home → Dashboard → View your overview
     ├─ Analytics → CSV upload & earnings
     ├─ Messages  → Fan inbox & templates
     ├─ Patterns  → HTMX demos
     ├─ Account   → Change password
     └─ Admin     → User management (admin only)
```

---

## 📊 Sample Data

The included `sample_earnings.csv` contains:
- 10 days of earnings (Oct 1-10, 2025)
- Revenue from subs, tips, PPV
- Subscriber growth tracking
- Mix of platforms

---

## 🎨 Tech Stack

- **Backend**: FastHTML + Python 3.12
- **Frontend**: HTMX + Tailwind + DaisyUI v4
- **Templates**: Jinja2
- **Database**: SQLite
- **AI Ready**: OpenAI-compatible provider integration prepared

---

## 🔧 Configuration

Edit `.env` file:
```env
SECRET_KEY=your-secret-key-here
DB_PATH=db.sqlite
ADMIN_USER=admin
ADMIN_PASS=supersecret
```

---

## 📝 Creating Your First Message Template

1. Go to **Messages** → **Templates** (top right)
2. Click **"New Template"**
3. Fill in:
   - Name: `Thank You`
   - Category: `Greeting`
   - Body: `Hi {{fan_name}}! Thanks for the support! 💕`
4. Click **"Create"**
5. Use it in any conversation by clicking the template button!

**Variables you can use:**
- `{{fan_name}}` - Fan's username
- `{{creator_name}}` - Your name

---

## 🎯 Common Tasks

### Upload More Earnings Data
1. Export CSV from your platform
2. Dashboard → "Upload CSV" button
3. Select platform and file
4. Done! Data merges automatically

### Start a Conversation
1. Messages → "New" button
2. Enter fan username
3. Optional: Write first message
4. Click "Start Conversation"

### Check Your Stats
- Dashboard shows last 30 days automatically
- Analytics page shows all-time data
- Recent activity updates in real-time

---

## 🐛 Troubleshooting

**Server won't start?**
- Check if port 5001 is free
- Verify virtual environment is activated
- Run migrations: Database setup is automatic on startup

**CSV upload fails?**
- Check file format matches sample
- Dates should be: YYYY-MM-DD, MM/DD/YYYY, or DD/MM/YYYY
- Money can have $ signs or be plain numbers

**Messages not updating?**
- HTMX requires modern browser
- Check browser console for errors
- Refresh page if needed

---

## 📚 Next Steps

Want to extend the system?

1. **Add Charts**: Integrate Plotly for visualizations
2. **AI Captions**: Connect your preferred AI provider for content generation  
3. **Content Planner**: Build the calendar module
4. **Wardrobe Tracker**: Link outfits to performance
5. **Export Data**: Add CSV/JSON export functionality

Check `IMPLEMENTATION_SUMMARY.md` for full technical details.

---

## 🎉 You're All Set!

The MVP is fully functional with:
- ✅ Analytics with CSV import
- ✅ Message management  
- ✅ Template system
- ✅ Unified dashboard
- ✅ Real-time updates

Happy creating! 🚀
