# Google OAuth Login - Future Enhancement

## Why Add This to fasthtml_base:
- Modern UX expectation ("Sign in with Google")
- No password management hassles
- Faster onboarding
- Better security (Google handles it)
- Mobile-friendly

## What Would Be Needed:

### 1. OAuth Scopes (Different from Calendar)
```python
SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile'
]
```

### 2. User Table Changes
```sql
ALTER TABLE user ADD COLUMN google_id TEXT UNIQUE;
ALTER TABLE user ADD COLUMN profile_picture TEXT;
ALTER TABLE user ADD COLUMN email_verified INTEGER DEFAULT 0;
-- Make password optional (NULL allowed for Google users)
```

### 3. Routes to Add
- `/auth/google` - Initiate Google OAuth
- `/auth/google/callback` - Handle callback
- `/auth/google/link` - Link existing account to Google

### 4. Login Page Changes
```html
<button class="btn btn-outline w-full" onclick="window.location='/auth/google'">
    <img src="google-icon.svg" class="h-5 w-5">
    Sign in with Google
</button>
```

### 5. Benefits:
- Same `credentials.json` can be used for both login AND calendar
- Users can link Google account after signing up with password
- Can still offer password option (hybrid approach)

## Implementation Notes:

**Easy parts:**
- OAuth flow is nearly identical to calendar sync
- Can reuse most of the code structure
- Google provides profile info (name, email, picture)

**Tricky parts:**
- Account linking (existing user wants to add Google login)
- Email verification (trust Google's verification)
- What if email already exists? (merge or error?)

## Recommended Approach for fasthtml_base:

1. **Make password optional** in user table
2. **Add google_id column** for OAuth users
3. **Support both**: Traditional signup AND Google OAuth
4. **Account linking**: Let users connect Google to existing account
5. **Fallback**: If Google OAuth fails, still have password option

## Time to Implement:
- Basic "Sign in with Google": ~30 minutes
- Account linking: +15 minutes
- Polish & edge cases: +15 minutes
- **Total: ~1 hour**

## When You're Ready:
Just say "add Google login" and I'll implement it! Or you can do it later when upgrading fasthtml_base.
