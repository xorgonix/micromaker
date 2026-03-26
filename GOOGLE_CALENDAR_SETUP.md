# Google Calendar Integration Setup

## Step 1: Create Google Cloud Project

1. Go to https://console.cloud.google.com/
2. Create a new project (or select existing)
3. Name it something like "CreatorOps Calendar"

## Step 2: Enable Google Calendar API

1. In your project, go to **APIs & Services** → **Library**
2. Search for "Google Calendar API"
3. Click **Enable**

## Step 3: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **+ CREATE CREDENTIALS** → **OAuth client ID**
3. If prompted, configure OAuth consent screen:
   - User Type: **External** (or Internal if using Google Workspace)
   - App name: CreatorOps
   - User support email: your email
   - Developer contact: your email
   - Scopes: Add `../auth/calendar` scope
   - Test users: Add your email
   - Save and continue

4. Create OAuth Client ID:
   - Application type: **Web application**
   - Name: CreatorOps Web Client
   - **Authorized redirect URIs:**
     - `http://localhost:5001/calendar/oauth/callback`
     - `http://192.168.1.124:5001/calendar/oauth/callback` (your LAN IP)
     - Add any other URLs you use
   - Click **CREATE**

5. **Download the credentials:**
   - Click the download icon (⬇) next to your newly created OAuth 2.0 Client ID
   - Save the file as `credentials.json`
   - **Move it to:** `D:\dev\MicroMaker\fasthtml_base\credentials.json`

## Step 4: Test the Integration

1. Restart your server
2. Go to **Planner** page
3. Click **"Connect Google Calendar"** button
4. Follow OAuth flow
5. Grant calendar access
6. Click **"Sync to Calendar"** to push your scheduled posts!

## Color Coding

Posts sync to Google Calendar with these colors:
- **PPV**: Green (Basil)
- **Free**: Blue (Blueberry)
- **Story**: Red (Tomato)
- **Reel**: Blue (Peacock)
- **Message**: Yellow (Banana)

## Troubleshooting

**"credentials.json not found"**
- Make sure you downloaded credentials and placed in `fasthtml_base/` directory

**"Redirect URI mismatch"**
- Add your exact redirect URI to Google Cloud Console
- Common URIs: `http://localhost:5001/calendar/oauth/callback`

**"Access blocked"**
- If app is in testing mode, add your email to test users
- Or publish the app (not needed for personal use)

## Security Notes

- `credentials.json` contains client ID and secret
- **Add to .gitignore** if using version control
- Tokens are stored encrypted in database
- Only you can access your calendar through this app
