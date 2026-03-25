# Secure File Share Application — Architecture & Security Design

## 1. System Overview

The Secure File Share application is a prototype for secure file upload, storage, and sharing with end-to-end encryption, role-based access control (RBAC), multi-factor authentication (MFA), and comprehensive audit logging.

### Key Components
- **Frontend**: Single-page app (HTML/JS) with client-side AES-GCM encryption
- **Backend**: Flask REST API with JWT authentication, rate limiting, and RBAC
- **Database**: SQLite (prototype) / PostgreSQL (production)
- **Storage**: Encrypted files stored on server disk

---

## 2. Security Architecture

### 2.1 Confidentiality
- **File Encryption**: AES-256-GCM (client-side encryption in browser)
- **Key Exchange**: RSA-OAEP (2048-bit) for wrapping AES keys
- **Transport Security**: TLS 1.2+ (enforced in production)

### 2.2 Integrity
- **File Hashing**: SHA-256 computed on upload, verified on download
- **Digital Signatures**: Supported via audit trail (non-repudiation)
- **Verification Endpoint**: `/files/<id>/integrity` for manual checks

### 2.3 Authentication
- **Multi-Factor Authentication (MFA)**: TOTP-based (Time-based One-Time Password)
- **Session Management**: JWT tokens with 1-hour expiration
- **Password Policy**: Min 8 chars, letters + digits required

### 2.4 Authorization
- **Role-Based Access Control (RBAC)**: Admin, Editor, Viewer
  - Admin: See all files, delete files, access integrity checks
  - Editor: Upload files, manage own files
  - Viewer: Download and view own files (read-only)
- **File Ownership**: Only owner or admin can access/delete

### 2.5 Non-Repudiation & Auditing
- **Audit Logging**: All actions logged with timestamp and user context
- **Tracked Events**: Register, login, login_failed, upload, download, delete, verify_integrity
- **Audit Table**: Stored in database for forensic analysis

---

## 3. Threat Model & Countermeasures

### Threat: Unauthorized Access
- **Countermeasure**: MFA + JWT + RBAC + role validation on every endpoint

### Threat: Data Interception
- **Countermeasure**: Client-side encryption (AES-GCM) + TLS in transit

### Threat: Data Tampering
- **Countermeasure**: SHA-256 hashing + integrity verification endpoint

### Threat: Brute Force Attacks
- **Countermeasure**: Rate limiting (10 login attempts/min, 5 register/hour)

### Threat: Replay Attacks
- **Countermeasure**: JWT expiration (1 hour), TOTP time-bound codes

### Threat: Malicious File Upload
- **Countermeasure**: File size limits (max 100MB), MIME type validation, filesystem isolation

### Threat: Session Hijacking
- **Countermeasure**: Secure JWT, HttpOnly cookies (if used), token expiration

### Threat: SQL Injection
- **Countermeasure**: SQLAlchemy ORM (parameterized queries), input validation

### Threat: XSS Attacks
- **Countermeasure**: Frontend sanitization, CSP headers (when deployed)

---

## 4. API Endpoints

### Authentication
- `POST /auth/register` — Register with username, password, role, public key
- `POST /auth/login` — Login with TOTP code
- `GET /auth/debug/totp/<username>` — [DEBUG] Get current TOTP code

### Files
- `GET /files/` — List user's files
- `POST /files/upload` — Upload encrypted file (max 100MB)
- `GET /files/<id>/download` — Download file (owner/admin only)
- `GET /files/<id>/integrity` — Verify SHA-256 integrity
- `DELETE /files/<id>` — Delete file (owner/admin only)

---

## 5. Database Schema

### Users Table
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| username | String | Unique, 3-20 chars |
| password_hash | String | Hashed with Werkzeug |
| role | String | admin/editor/viewer |
| totp_secret | String | Base32-encoded TOTP secret |
| public_key | Text | RSA public key (PEM format) |

### Files Table
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| filename | String | Original filename |
| storage_path | String | Server path (encrypted blob) |
| sha256 | String | SHA-256 hash for integrity |
| owner_id | Integer | Foreign key to Users |
| uploaded_at | DateTime | Timestamp |

### Audit Table
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| user_id | Integer | Foreign key to Users (nullable for failed logins) |
| action | String | register, login, upload, download, delete, etc. |
| details | Text | Additional context |
| timestamp | DateTime | Action timestamp |

---

## 6. Client-Side Encryption Flow

1. User selects file to upload
2. Browser generates AES-256-GCM key
3. Browser encrypts file with AES key + random IV
4. Browser wraps AES key with user's RSA public key
5. Browser uploads encrypted blob + wrapped key metadata
6. Server stores blob and metadata
7. On download: Browser retrieves blob, unwraps AES key with private key, decrypts file

---

## 7. Deployment Considerations

### Development
- Run locally with Flask dev server
- Use SQLite for quick iteration
- Enable debug endpoints (TOTP display)

### Production
- Use PostgreSQL or other managed DB
- Deploy behind NGINX/Apache with TLS
- Use secrets manager (HashiCorp Vault) for key management
- Enable SECURE_SSL_REDIRECT, HSTS headers
- Remove debug endpoints
- Implement rate limiting on frontend (CDN)
- Regular security audits and penetration testing

---

## 8. Future Improvements

- [ ] File sharing with specific recipients (multi-recipient key wrapping)
- [ ] Activity dashboard with audit log visualization
- [ ] Virus/malware scanning on upload
- [ ] Key rotation policies
- [ ] Backup and disaster recovery
- [ ] Support for encryption key escrow (for compliance)
- [ ] Mobile app support
- [ ] WebAuthn/FIDO2 instead of TOTP

---

## 9. Compliance References

- **OWASP S-SDLC**: Followed secure design principles
- **NIST SP 800-53**: Aligned with AC-2 (Account Management), AU-2 (Audit Events)
- **ISO/IEC 27001**: Information security management system principles
- **RFC 5246**: TLS 1.2 specification (for transport)

---

## 10. Contact & Support

For questions or security concerns, contact: [team info]
