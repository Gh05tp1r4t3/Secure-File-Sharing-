# 🚀 TOTP Code Display - Quick Reference Card

## ⚡ 30-Second Quickstart

### To Get Your TOTP Code:
1. Go to login page: http://localhost:5000/frontend/login.html
2. Type your username: `alice`
3. Click blue **"Get Code"** button
4. See code in green box: `123-456`
5. Click **Login** (code already filled!)

---

## 📋 Checklist

- [ ] Server running? `python -m app.run`
- [ ] Registered a user? (Need to do this first)
- [ ] Username entered? (e.g., `alice`)
- [ ] Clicked "Get Code" button? (Blue button)
- [ ] See green code? (e.g., `123-456`)
- [ ] Code auto-filled? (In TOTP field)
- [ ] Enter password?
- [ ] Click Login?
- [ ] ✅ Success!

---

## 🎯 Common Tasks

### "I want to test login"
```
1. Use "Get Code" button → get current code
2. Code shows in large green box
3. Auto-fills TOTP field
4. Enter password + click Login
✅ Done!
```

### "I want to use my authenticator app"
```
1. During registration, scan QR code
2. Add to Google Authenticator / Authy
3. At login, open the app
4. Copy the 6-digit code shown
5. Paste in TOTP Code field
6. Enter password + click Login
✅ Done!
```

### "I lost my authenticator"
```
1. Go to login page
2. Use "Get Code" button
3. See current code displayed
4. This is temporary solution only!
5. Contact admin to recover
⚠️ Debug feature, not for production
```

### "Code didn't auto-fill"
```
1. JavaScript might be blocked
2. Manually copy from green box
3. Paste in TOTP Code field
4. Or type it manually
✅ Try again!
```

---

## 🔍 What You'll See

### Login Form
```
Username: [alice      ]     ← Type here
Password: [●●●●●●]        ← Type here

🔑 TOTP Code
[    123456    ] [Get Code] ← Click here
       ↑ Auto-fills

Current code: 123-456      ← Green box
```

### After Clicking "Get Code"
```
✅ Green box appears
✅ Shows: 123-456
✅ TOTP field filled: 123456
✅ Code copied to clipboard
✅ Ready to login!
```

---

## ⏱️ Timing Info

| Event | Duration |
|-------|----------|
| TOTP code valid for | 30 seconds |
| Code updates every | 30 seconds |
| If code expires, click | "Get Code" again |

---

## 📱 Works On

- ✅ Desktop (Chrome, Firefox, Safari)
- ✅ Tablet (iPad, Android tablets)
- ✅ Mobile (iPhone, Android phones)
- ✅ All modern browsers (ES6 required)

---

## ❌ Troubleshooting

| Problem | Solution |
|---------|----------|
| "User not found" | Check username spelling |
| Code shows "------" | Click "Get Code" button |
| TOTP field empty | Click "Get Code" again |
| Login fails after code | Check password is correct |
| Button doesn't work | Refresh page (F5) |
| Can't find Get Code button | Scroll down on mobile |

---

## 🔐 Security Reminders

- ✅ Safe for testing/development
- ⚠️ NOT for production (debug endpoint)
- ✅ Codes change every 30 seconds
- ✅ Each code is unique
- ⚠️ Remove debug endpoint before deploying

---

## 💾 Remember

```
Before Production:
□ Remove /auth/debug/totp/<username> endpoint
□ Tell users to use authenticator app
□ Test with real authenticator
□ Update documentation
```

---

## 📚 More Info

| Document | Purpose |
|----------|---------|
| [TOTP_CODE_DISPLAY_GUIDE.md](TOTP_CODE_DISPLAY_GUIDE.md) | Full detailed guide |
| [TOTP_VISUAL_GUIDE.md](TOTP_VISUAL_GUIDE.md) | Visual walkthrough |
| [README.md](README.md) | Project overview |
| [USER_MANUAL.md](USER_MANUAL.md) | Complete user guide |

---

## 🎓 Key Points

1. **"Get Code" button** = Easy way to get TOTP code during testing
2. **Green box** = Your code displayed large and clear
3. **Auto-fill** = Code automatically enters the field
4. **Auto-copy** = Code copied to clipboard
5. **Format XXX-XXX** = Two groups for readability

---

## ✨ That's It!

```
Login Page
    ↓
Enter Username
    ↓
Click "Get Code"
    ↓
See Code (123-456)
    ↓
Enter Password
    ↓
Click Login
    ↓
✅ Success!
```

---

## 🆘 Still Stuck?

1. Check [TOTP_CODE_DISPLAY_GUIDE.md](TOTP_CODE_DISPLAY_GUIDE.md) → Troubleshooting section
2. Read [USER_MANUAL.md](USER_MANUAL.md) → Login Workflow
3. Verify server running: Check console for "Running on http://..."
4. Restart browser: Hard refresh (Ctrl+Shift+R)

---

**TL;DR**: Username → Get Code → Copy Code → Password → Login ✅

*Last Updated: November 18, 2025*
