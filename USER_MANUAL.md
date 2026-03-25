# Secure File Share — User Manual

## Quick Start

### Installation & Setup

1. **Clone/setup the project**:
```bash
cd /path/to/project
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
source .venv/bin/activate    # Linux/Mac
pip install -r requirements.txt
```

2. **Run the app**:
```bash
python -m app.run
```

3. **Open browser**:
```
http://localhost:5000
```

---

## User Workflows

### 1. Register a New Account

1. Visit http://localhost:5000
2. Click **Register**
3. Enter username (3-20 chars, alphanumeric)
4. Enter password (min 8 chars, must have letters + digits)
5. Select role: Admin / Editor / Viewer
6. Click **Register**
7. Copy the TOTP provisioning URI or scan the QR code with an authenticator app
8. Save the provisioning URI somewhere safe (you'll need it to login)

#### Authenticator Apps (Choose One)
- Google Authenticator (Android/iOS)
- Authy (Android/iOS/Desktop)
- Microsoft Authenticator (Windows/Android/iOS)

### 2. Login

1. Visit http://localhost:5000/frontend/login.html
2. Enter username
3. Enter password
4. Open your authenticator app and copy the current 6-digit code (refreshes every 30 seconds)
5. Enter the TOTP code
6. Click **Login**
7. You'll be redirected to the home dashboard

### 3. Upload a File

1. (After logging in) Click **Upload** from the home page
2. Click "Choose File" and select any file (max 100MB)
3. Click **Encrypt & Upload**
4. The browser will:
   - Generate an AES-256 encryption key
   - Encrypt your file
   - Send the encrypted blob to the server
5. The server will compute SHA-256 and store the file
6. You'll see the file ID in the response

### 4. View Your Files

1. Click **Files** from the home page
2. You'll see a list of your uploaded files with:
   - File ID
   - Original filename
   - Upload date
   - Owner ID
3. Click **Download & Decrypt** to download a file

### 5. Download & Decrypt a File

1. On the Files page, click **Download & Decrypt** next to a file
2. The browser will:
   - Download the encrypted blob from the server
   - Retrieve your wrapped AES key from localStorage
   - Unwrap the AES key using your private key (stored locally)
   - Decrypt the file
   - Save it to your Downloads folder
3. Check your Downloads folder for the decrypted file

### 6. Verify File Integrity

1. (For admin users or file owners) Use the debug endpoint:
```bash
curl -X GET http://localhost:5000/files/1/integrity \
  -H "Authorization: Bearer <your-access-token>"
```

2. The response will show:
   - Original SHA-256 hash (from upload)
   - Current SHA-256 hash (recalculated)
   - Whether the file is intact (valid: true/false)

### 7. Delete a File

1. (Owners only; admin can delete any file)
2. Use the delete endpoint:
```bash
curl -X DELETE http://localhost:5000/files/1 \
  -H "Authorization: Bearer <your-access-token>"
```

3. The file will be removed from the server and database.

### 8. Logout

1. From the home page, click **Logout**
2. Your session token and keys are cleared from your browser
3. You'll be redirected to the home page

---

## API Reference (for developers)

### Register
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"Password123","role":"editor","public_key":"-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"}'
```

**Response (201 Created)**:
```json
{
  "msg": "registered",
  "totp_provisioning_uri": "otpauth://totp/SecureFileShare:alice?secret=JBSWY3DPEHPK3PXP&issuer=SecureFileShare"
}
```

### Login
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"Password123","totp_code":"123456"}'
```

**Response (200 OK)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### Upload
```bash
curl -X POST http://localhost:5000/files/upload \
  -H "Authorization: Bearer <access-token>" \
  -F "file=@/path/to/encrypted-file.bin"
```

**Response (201 Created)**:
```json
{
  "msg": "uploaded",
  "file_id": 42,
  "sha256": "a1b2c3d4e5f6..."
}
```

### List Files
```bash
curl -X GET http://localhost:5000/files/ \
  -H "Authorization: Bearer <access-token>"
```

**Response (200 OK)**:
```json
[
  {
    "id": 42,
    "filename": "document.pdf.enc",
    "owner_id": 1,
    "uploaded_at": "2025-11-18T10:30:00",
    "sha256": "a1b2c3d4e5f6..."
  }
]
```

### Download
```bash
curl -X GET http://localhost:5000/files/42/download \
  -H "Authorization: Bearer <access-token>" \
  --output document.pdf.enc
```

### Verify Integrity
```bash
curl -X GET http://localhost:5000/files/42/integrity \
  -H "Authorization: Bearer <access-token>"
```

**Response (200 OK)**:
```json
{
  "file_id": 42,
  "original_sha256": "a1b2c3d4e5f6...",
  "current_sha256": "a1b2c3d4e5f6...",
  "valid": true
}
```

### Delete
```bash
curl -X DELETE http://localhost:5000/files/42 \
  -H "Authorization: Bearer <access-token>"
```

**Response (200 OK)**:
```json
{
  "msg": "deleted"
}
```

---

## Troubleshooting

### "Invalid credentials" on login
- Check username and password spelling
- Verify TOTP code (should be fresh from your authenticator, not expired)
- Ensure you copied the correct 6-digit code

### "File not found" on download
- The file may have been deleted
- Try refreshing the Files list
- Check if you have permission (owner or admin only)

### "Rate limit exceeded"
- You've made too many requests in a short time
- Wait a few minutes and retry
- Production deployments should implement per-IP rate limiting

### Browser shows "CORS error"
- This should not happen if both frontend and backend are on localhost:5000
- If serving frontend separately, ensure CORS is configured

### "TOTP provisioning URI" not visible after register
- Scroll down in the Register Result section
- The provisioning URI might be in a `<pre>` tag

---

## Security Best Practices

1. **Keep your authenticator code safe** — it's your 2FA
2. **Store backup codes** — save the provisioning URI in a password manager
3. **Use strong passwords** — min 8 chars, mix of letters, numbers, special chars (recommended)
4. **Don't share your TOTP secret** — each user gets a unique secret
5. **Logout when done** — especially on shared computers
6. **Verify file integrity** — use the integrity endpoint to confirm files haven't been tampered with
7. **Check audit logs** — admins can review all actions for security monitoring

---

## FAQ

**Q: Can I share files with other users?**
A: The current prototype supports file ownership and RBAC. Multi-recipient sharing (with key wrapping) is a planned feature.

**Q: What if I lose my authenticator app?**
A: You'll need to contact an admin to reset your TOTP secret. In production, backup codes should be provided.

**Q: Is my password stored securely?**
A: Yes, passwords are hashed using Werkzeug's secure_password_hash (PBKDF2).

**Q: Can an admin see my encrypted files?**
A: No, files are encrypted client-side. Admins can only see file metadata (size, owner, name) and download the encrypted blob. They cannot decrypt without the user's private key.

**Q: What's the max file size?**
A: 100MB per file. Larger uploads are rejected.

**Q: How long do sessions last?**
A: Access tokens expire after 1 hour. You'll need to login again.

---

## Contact

For support or security issues, contact the development team.
