# Secure File Sharing Application

A secure, end-to-end encrypted file sharing platform with role-based access control, multi-factor authentication, and comprehensive audit logging.

## Features

✅ **Client-Side Encryption** — AES-256-GCM encryption in the browser (server never sees plaintext)  
✅ **Multi-Factor Authentication** — TOTP-based 2FA for login  
✅ **Role-Based Access Control** — Admin, Editor, Viewer roles with granular permissions  
✅ **File Integrity Verification** — SHA-256 hashing and verification  
✅ **Audit Logging** — All actions logged for compliance and forensics  
✅ **Rate Limiting** — Protection against brute force and DoS attacks  
✅ **Responsive Frontend** — Works on desktop, tablet, and mobile  
✅ **RESTful API** — Clean, documented endpoints  

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone or navigate to project directory
cd /path/to/project

# Create virtual environment
python -m venv .venv

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Activate (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run Locally

```bash
# Start the Flask server
python -m app.run

# Open browser to http://localhost:5000
```

### Run with Docker

```bash
# Build and run with docker-compose
docker-compose up

# App will be available at http://localhost:5000
```

## Usage

### Register
1. Visit http://localhost:5000
2. Click **Register**
3. Enter username, password (min 8 chars, letters + digits), and role
4. Scan the TOTP QR code with an authenticator app (Google Authenticator, Authy, etc.)

### Login
1. Enter username and password
2. Enter the 6-digit code from your authenticator
3. Click **Login**

### Upload a File
1. Click **Upload**
2. Select a file (max 100MB)
3. Click **Encrypt & Upload** — file is encrypted client-side before upload

### Download a File
1. Click **Files**
2. Click **Download & Decrypt** next to the file you want
3. File is decrypted in your browser and saved to Downloads

### Verify Integrity
```bash
curl -X GET http://localhost:5000/files/1/integrity \
  -H "Authorization: Bearer <access-token>"
```

## Architecture

### Frontend
- **Tech**: HTML5, JavaScript (vanilla), Web Crypto API
- **Encryption**: AES-256-GCM (client-side)
- **Key Exchange**: RSA-OAEP (2048-bit)

### Backend
- **Framework**: Flask (Python)
- **Authentication**: JWT (JSON Web Tokens)
- **MFA**: TOTP (Time-based One-Time Password)
- **Rate Limiting**: Flask-Limiter
- **Database**: SQLite (dev) / PostgreSQL (prod)

### Security
- Input validation on all endpoints
- Rate limiting to prevent brute force
- CORS enabled for cross-origin requests
- Secure password hashing (PBKDF2)
- Audit logging for all operations
- File integrity verification via SHA-256

## API Documentation

See [API Reference](USER_MANUAL.md#api-reference-for-developers) in the user manual.

## Project Structure

```
project/
├── app/
│   ├── __init__.py         # Flask app factory
│   ├── auth.py             # Authentication endpoints
│   ├── routes.py           # File management endpoints
│   ├── models.py           # Database models
│   ├── config.py           # Configuration
│   ├── crypto.py           # Crypto utilities
│   └── errors.py           # Error handlers
├── frontend/
│   ├── index.html          # Landing page
│   ├── register.html       # Registration page
│   ├── login.html          # Login page
│   ├── upload.html         # Upload page
│   ├── files.html          # Files listing page
│   ├── main.js             # Core logic (crypto, API calls)
│   └── style.css           # Styling
├── tests.py                # Unit tests
├── Dockerfile              # Docker image
├── docker-compose.yml      # Docker Compose config
├── requirements.txt        # Python dependencies
├── ARCHITECTURE.md         # Security & architecture details
├── USER_MANUAL.md          # User documentation
└── README.md               # This file
```

## Testing

### Run Unit Tests
```bash
python -m pytest tests.py
```

### Manual Testing Workflow
1. Register two users (alice and bob)
2. Upload a file as alice
3. Verify file appears in alice's file list
4. Download and decrypt as alice (should succeed)
5. Try to download as bob (should fail with 403 Forbidden)
6. Verify integrity using the `/files/<id>/integrity` endpoint

## Security Considerations

### In Production
- [ ] Use PostgreSQL instead of SQLite
- [ ] Deploy behind NGINX/Apache with TLS 1.2+
- [ ] Set `SECURE_SSL_REDIRECT = True` in config
- [ ] Use a secrets manager (HashiCorp Vault) for keys
- [ ] Enable HSTS, CSP, X-Frame-Options headers
- [ ] Implement rate limiting on CDN/load balancer
- [ ] Remove debug endpoints (`/auth/debug/totp/`)
- [ ] Regular security audits and penetration testing

### Supported Encryption Algorithms
- **File Encryption**: AES-256-GCM
- **Key Wrapping**: RSA-OAEP (2048-bit)
- **Hashing**: SHA-256
- **Transport**: TLS 1.2+

## Compliance

- ✅ OWASP Secure Software Development Lifecycle (S-SDLC)
- ✅ NIST SP 800-53 Security Controls (AC-2, AU-2)
- ✅ ISO/IEC 27001 Information Security Management

## Limitations & Future Work

### Current Limitations
- Single-recipient file ownership (sharing with multiple users not yet supported)
- SQLite for prototyping (switch to PostgreSQL for production)
- No backup/recovery for lost TOTP secrets
- Debug endpoints still enabled (remove before production)

### Planned Features
- [ ] Multi-recipient file sharing with key wrapping
- [ ] Activity dashboard with audit log visualization
- [ ] Virus/malware scanning on upload
- [ ] Key rotation policies
- [ ] Mobile app support
- [ ] WebAuthn/FIDO2 authentication
- [ ] Batch file upload/download

## Team

- **Fatima Farooq** (22I-1678) — Frontend Developer
- **Rizwanullah** (22I-1767) — Backend Developer
- **Fahad Raza** (22I-1768) — Security Specialist

## References

- [OWASP S-SDLC](https://owasp.org/www-project-secure-sdlc/)
- [NIST SP 800-53](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf)
- [Applied Cryptography (Schneier)](https://www.schneier.com/books/applied-cryptography/)
- [RFC 5246: TLS 1.2](https://tools.ietf.org/html/rfc5246)
- [ISO/IEC 27001](https://www.iso.org/standard/27001)

## License

Educational project for SSD course. Use for learning purposes only.

---

For detailed documentation, see [ARCHITECTURE.md](ARCHITECTURE.md) and [USER_MANUAL.md](USER_MANUAL.md).
