# TOTP Code Display Feature - User Guide

## What's New? 🆕

The login page now has an easy-to-use **"Get Code"** button that displays your current TOTP code in a large, easy-to-read format.

---

## How to Use (Step-by-Step)

### Option 1: Using the "Get Code" Button (Easiest)

**If you don't have access to your authenticator app or want to see the code:**

1. **Go to Login Page**: Navigate to http://localhost:5000/frontend/login.html

2. **Enter Your Username**: Type your username in the "Username" field
   - Example: `alice`

3. **Click "Get Code"** 🔵
   - The button is next to the TOTP Code input field
   - It has a blue background

4. **See Your Code** 🎉
   - A large green box appears showing your code
   - Format: `XXX-XXX` (e.g., `123-456`)
   - The code is automatically copied to the TOTP field above

5. **Enter Your Password**: Type your password

6. **Click Login**: The TOTP code is already filled in!

---

### Option 2: Using Your Authenticator App

**If you have Google Authenticator, Authy, Microsoft Authenticator, etc. on your phone:**

1. Go to Login Page: http://localhost:5000/frontend/login.html
2. Enter your username and password
3. Open your authenticator app on your phone
4. Find the entry for this app (shows a 6-digit code that updates every 30 seconds)
5. Copy the 6-digit code and paste it in the TOTP Code field
6. Click Login

---

## TOTP Code Display Details

### What You'll See

```
🔑 TOTP Code

[      000000       ] [Get Code]

Current TOTP Code for this username:

    123-456
    
Copy this code above ☝️
```

### Features ✨

- ✅ **Large, Bold Display**: Easy to read, formatted as `XXX-XXX`
- ✅ **Auto-Fill**: Code automatically enters the TOTP field
- ✅ **Auto-Copy**: Code copied to clipboard (try Ctrl+V to paste)
- ✅ **Green Color**: Indicates valid code
- ✅ **Error Handling**: Shows error message if username not found
- ✅ **Works on Mobile**: Touch-friendly button and readable text

---

## Troubleshooting

### "User not found" Error
- ❌ **Problem**: You typed a username that doesn't exist
- ✅ **Solution**: Check your username and make sure you've registered first

### Code field shows "------"
- ❌ **Problem**: The page just loaded or button wasn't clicked
- ✅ **Solution**: Click the "Get Code" button to fetch your current code

### Code doesn't auto-fill
- ❌ **Problem**: JavaScript may be blocked or slow
- ✅ **Solution**: Manually copy the code shown and paste it in the field

### "User not found" when code IS displayed
- ❌ **Problem**: Code was fetched but login failed
- ✅ **Solution**: Make sure your password is correct (TOTP codes are time-based and may have changed)

---

## Security Notes 🔒

### Why "Get Code" Button is Safe

1. **Debug-Only Endpoint**: This is a development/debug feature
   - ⚠️ Remove `/auth/debug/totp/<username>` endpoint before production
   - Not suitable for real-world deployments

2. **No Authentication Required**: 
   - The endpoint doesn't require a password to show the code
   - This is intentional for debugging
   - In production, this endpoint should be completely removed

3. **Time-Based Codes**:
   - Each TOTP code is only valid for 30 seconds
   - Code displayed may differ after 30 seconds (refresh with "Get Code")
   - Codes are unique and change every 30 seconds

4. **Better Practice**:
   - Use an authenticator app (Google Authenticator, Authy) for production
   - The "Get Code" button is for development/testing only
   - Users should register their authenticator app during signup

---

## Example Workflow

### Scenario: Testing the App

**Step 1: Register**
```
Username: alice
Password: SecurePass123
Role: viewer
→ Scan QR code with authenticator app (or note the secret)
```

**Step 2: Login with "Get Code" Button**
```
1. Go to login page
2. Enter: alice
3. Click "Get Code" → Shows "123-456"
4. Enter password: SecurePass123
5. Code "123-456" already filled in
6. Click Login ✅ Success!
```

**Step 3: Alternative - Use Authenticator App**
```
1. Open your authenticator app
2. Find "Secure File Share - alice"
3. Copy the 6-digit code shown
4. Paste in TOTP Code field
5. Enter password and click Login ✅ Success!
```

---

## Frequently Asked Questions

### Q: Is the "Get Code" button secure?
**A**: It's a **debug feature for development only**. It allows anyone to fetch a TOTP code with just a username (no authentication). This is intentional for testing but MUST be removed before production deployment.

### Q: Why is the code in "XXX-XXX" format?
**A**: The hyphen makes long numbers easier to read and copy. Standard 6-digit TOTP codes are often displayed this way (e.g., on credit cards, QR codes).

### Q: Do I have to use "Get Code"?
**A**: No! You can also:
- Use your authenticator app (Google Authenticator, Authy, etc.)
- Manually type the code from your app
- Use the "Get Code" button for convenience (dev/testing only)

### Q: What if I registered but don't have the authenticator app?
**A**: No problem!
1. Click "Get Code" and use the displayed code
2. Or, if you have the TOTP secret (from registration QR code), you can:
   - Add it to an authenticator app manually
   - Or save it for later recovery

### Q: Does the code get copied to my clipboard?
**A**: Yes! When you click "Get Code":
1. The code appears in green
2. The code auto-fills the TOTP field
3. The code is copied to your clipboard (Ctrl+V to paste anywhere)

### Q: The code changed after I fetched it - why?
**A**: TOTP codes are **time-based** and valid for 30 seconds only. If 30 seconds pass:
1. Click "Get Code" again to fetch a fresh code
2. Or use your authenticator app to get a new one
3. Codes are different every 30 seconds by design (security feature)

---

## Development Notes for Admins

### Debug Endpoint Location

```
GET /auth/debug/totp/<username>
```

**Response:**
```json
{
  "username": "alice",
  "totp_code": 123456,
  "totp_secret": "JBSWY3DPEHPK3PXP",
  "message": "Success"
}
```

### Before Production Deployment

**REMOVE this endpoint** from `app/auth.py`:

```python
@auth_bp.route('/auth/debug/totp/<username>')
def debug_totp(username):
    """⚠️ DEBUG ENDPOINT - REMOVE BEFORE PRODUCTION"""
    # ... implementation
```

**Why?** This endpoint reveals TOTP secrets without authentication, which is a security risk in production.

---

## Support

- **Can't log in?** See [USER_MANUAL.md](USER_MANUAL.md#troubleshooting)
- **Registration issues?** See [USER_MANUAL.md](USER_MANUAL.md#registration-workflow)
- **General questions?** See [README.md](README.md)

---

**Last Updated**: 2024  
**Feature Status**: ✅ Active in Development  
**⚠️ Note**: Remove debug endpoints before production deployment
