# 🎯 File Upload - Quick Troubleshooting Guide

## ✅ File Upload Now Works!

The "public key not available" error has been fixed. Here's what changed:

---

## What Was Fixed

### The Problem
```
When uploading a file, error message:
"public key not available in session; sharing/wrapping would require 
fetching recipient public key from server"
```

### The Solution
✅ Backend now returns public key when you login  
✅ Frontend stores it automatically  
✅ Upload uses it to encrypt your file  

---

## How to Upload a File (Now Working!)

### Step-by-Step

1. **Start Server**
   ```bash
   python -m app.run
   ```

2. **Register a User** (first time only)
   - Go to: http://localhost:5000/frontend/register.html
   - Username: `alice`
   - Password: `SecurePass123`
   - Role: `viewer`
   - Scan QR code with authenticator app

3. **Login**
   - Go to: http://localhost:5000/frontend/login.html
   - Username: `alice`
   - Password: `SecurePass123`
   - TOTP Code: Use "Get Code" button or authenticator app
   - Click Login

4. **Upload File** ✅ (This now works!)
   - Go to: http://localhost:5000/frontend/upload.html
   - Select any image or file from your computer
   - Click "Encrypt & Upload"
   - ✅ File uploads successfully!
   - See SHA-256 hash displayed

5. **View Uploaded Files**
   - Go to: http://localhost:5000/frontend/files.html
   - See your file listed
   - Click "Download & Decrypt" to retrieve it

---

## What Happens Behind the Scenes

### Login Process (NEW)
```
1. You send: username, password, TOTP code
2. Server checks credentials
3. Server sends back:
   ✅ JWT token (for API requests)
   ✅ Public key (for file encryption) ← NEW!
4. Browser saves both in sessionStorage
```

### File Upload Process (NOW FIXED)
```
1. You select file
2. Browser generates AES-256 key (random, in memory)
3. Browser encrypts file with AES
4. Browser gets public key from sessionStorage ← THIS NOW WORKS!
5. Browser wraps AES key with RSA
6. Browser uploads encrypted file to server
7. Server stores encrypted blob and SHA-256 hash
8. Browser saves encryption metadata for later decryption
```

---

## Common Questions

### Q: Where's my public key?
**A**: It's automatically stored when you login.
- Stored in: `sessionStorage.publicKey_pem`
- Added by: Backend during login
- Used by: File upload encryption

### Q: Is my file secure?
**A**: Yes! ✅
- File encrypted BEFORE sending to server
- Server only sees encrypted blob
- Only you can decrypt (need private key)
- Private key never leaves your browser

### Q: What if I'm still getting an error?
**A**: Try these steps:
1. Hard refresh: `Ctrl+Shift+R`
2. Clear sessionStorage: Open DevTools (F12) → Application → Clear
3. Re-login: Log out and log in again
4. Restart browser: Close and reopen

### Q: Do I need to do anything special?
**A**: No! Just:
1. Login (public key stored automatically)
2. Go to upload page
3. Select file
4. Click upload
5. ✅ Done!

---

## Testing Checklist

- [ ] Server running?
- [ ] User registered?
- [ ] Logged in?
- [ ] On upload page?
- [ ] File selected?
- [ ] "Encrypt & Upload" button visible?
- [ ] Click button
- [ ] ✅ File uploads successfully?
- [ ] ✅ SHA-256 displayed?
- [ ] ✅ No error message?

---

## Technical Details (For Developers)

### Files Changed
1. **app/auth.py**: Returns `public_key` on login
2. **frontend/main.js**: Stores and uses public key

### New Function
```javascript
importPublicKeyPEM(pem)  // Converts PEM to Web Crypto format
```

### New Storage
```
sessionStorage.publicKey_pem  // Stores public key after login
```

### Data Flow
```
Register → Private key saved locally
Login → Public key received from server
Upload → Uses public key for encryption
Logout → Public key cleared
```

---

## If Something Goes Wrong

### Error: "Login first"
- Go back to login page
- Click "Get Code" to see TOTP code
- Enter credentials and login again

### Error: "Choose a file"
- Click file input field
- Select an image or document

### Error: "Upload failed"
- Check internet connection
- Refresh page (F5)
- Try smaller file (<10MB)

### Error: "Public key not available" (Should be fixed!)
- Hard refresh browser (Ctrl+Shift+R)
- Clear sessionStorage: DevTools → Application → Clear
- Re-login to get new public key

---

## Summary

| Before Fix ❌ | After Fix ✅ |
|---|---|
| Upload failed | Upload works |
| "Public key not available" error | No error |
| Had to register in same browser | Works after any login |
| Confusing error message | Clean, simple upload |

---

## Quick Reference

```
🔐 Security Flow:
   File → AES-GCM Encryption → RSA-OAEP Key Wrap → Server Upload

📱 User Flow:
   Login → Public key stored → Upload → File encrypted → Success ✅

🧹 Cleanup:
   Logout → All keys cleared → Secure ✅
```

---

**Status**: ✅ Fixed and Working  
**Test**: Upload works! Try it now  
**Support**: See FILE_UPLOAD_FIX.md for technical details

---

*Last Updated: November 18, 2025*
