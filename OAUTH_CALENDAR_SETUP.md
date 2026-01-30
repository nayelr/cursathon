# Using OAuth Credentials for Google Calendar

Since you already have **Client ID** and **Client Secret**, here's how to use them:

## 📝 **Setup Instructions**

### 1. Add to `.env` File

```env
# Google Calendar - OAuth Method
USE_OAUTH_CALENDAR=true
GOOGLE_CALENDAR_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CALENDAR_CLIENT_SECRET=your-client-secret-here
DEFAULT_CALENDAR_ID=primary
CALENDAR_TIMEZONE=America/New_York
```

### 2. Update Booking Service

Edit `app/api/v1/endpoints/bookings.py`:

**Change this line:**
```python
from app.services.calendar_service import calendar_service
```

**To:**
```python
from app.services.calendar_service_oauth import calendar_service_oauth as calendar_service
```

### 3. First-Time Authentication

When you start the server for the first time:

```bash
./run.sh
```

It will open your browser automatically and ask you to:
1. ✅ Sign in to Google
2. ✅ Allow calendar access
3. ✅ The token will be saved as `token.pickle`

After this, it won't ask again (token is saved).

### 4. Test It

```bash
# Server should be running
# Try creating a booking via API docs:
open http://localhost:8000/docs

# Test the POST /api/v1/bookings endpoint
```

The booking should create a calendar event automatically!

---

## 🎯 **Quick Comparison**

| Method | Setup Time | Best For |
|--------|------------|----------|
| **Service Account** | 5 min | Backend-only, demos, automation |
| **OAuth (your way)** | 3 min | User-facing apps, personal use |

---

## ⚠️ **Troubleshooting**

### "Browser won't open"
- The OAuth flow needs a browser
- Make sure you're on your local machine
- Port 8080 must be available

### "Redirect URI mismatch"
1. Go to Google Cloud Console
2. Go to your OAuth Client
3. Add redirect URI: `http://localhost:8080/`

### "Token expired"
- Delete `token.pickle` file
- Restart server to re-authenticate

---

## 💡 **Recommendation**

For the hackathon demo, **Service Account is easier** because:
- No browser popup during demo
- Works in any environment
- One-time setup
- More reliable for presentations

But OAuth works great if you prefer it! Your choice. 🙂

---

## 🔄 **Switch Back to Service Account?**

If you want to use service account instead:

1. Get the JSON file (see `API_KEYS_GUIDE.md`)
2. Set in `.env`:
   ```env
   USE_OAUTH_CALENDAR=false
   GOOGLE_CALENDAR_CREDENTIALS_PATH=./service-account.json
   ```
3. Revert the import in `bookings.py` to original

Both work perfectly! Choose what's easiest for you.
