# File Sharing - Metadata Storage Solution

## Problem Fixed
Users were getting the error:
```
No encryption metadata available for this file in this browser.
You must share from the browser that uploaded the file, or the administrator must re-upload the file metadata.
```

This occurred because encryption metadata (IV and wrapped AES key) was only stored in the browser's `localStorage`. When trying to share from a different browser or session, that metadata was unavailable.

## Solution Implemented

### Backend Changes

#### 1. Database Schema Update (`app/models.py`)
Added two new columns to the `File` model:
- `iv` (Text): Stores the AES-GCM initialization vector in base64
- `wrapped_key` (Text): Stores the owner's wrapped AES key in base64

#### 2. Upload Endpoint Update (`app/routes.py`)
Modified `/files/upload` to accept and store encryption metadata:
```python
iv = request.form.get('iv', '').strip() or None
wrapped_key = request.form.get('wrapped_key', '').strip() or None
```

#### 3. New Metadata Endpoint (`app/routes.py`)
Added new endpoint: `GET /files/<file_id>/metadata`
- Requires authentication
- Only accessible by file owner or admin
- Returns IV and wrapped key from the database
- Enables file sharing from any browser/session

### Frontend Changes

#### 1. Upload Function Update (`frontend/main.js`)
Modified `encryptAndUpload()` to send metadata to server:
```javascript
form.append('iv', bufToBase64(iv.buffer));
form.append('wrapped_key', bufToBase64(wrapped));
```

#### 2. Share Function Update (`frontend/main.js`)
Modified `shareFile()` to:
1. **Try localStorage first** - for faster access if metadata cached locally
2. **Fall back to server** - fetch from `/files/<id>/metadata` endpoint if not in localStorage
3. **Cache on success** - store fetched metadata in localStorage for future use

## User Experience Flow

### Before (Broken)
```
User A uploads file in Browser 1
    ↓
Metadata stored only in Browser 1's localStorage
    ↓
User A tries to share from Browser 2 or different tab
    ↓
❌ Error: "No encryption metadata available"
    ↓
User cannot share
```

### After (Fixed)
```
User A uploads file in Browser 1
    ↓
Metadata stored in:
  - Browser 1's localStorage (client-side)
  - Server database (persistent)
    ↓
User A tries to share from Browser 2 or different tab
    ↓
Client checks localStorage → not found
    ↓
Client fetches from server → /files/<id>/metadata
    ↓
Client caches in localStorage
    ↓
✅ Share succeeds from any browser/session
```

## Benefits

1. **Works Across Browsers**: Share from any browser after login
2. **Works Across Sessions**: Share after logging out and back in
3. **Backward Compatible**: Still works with cached localStorage data
4. **Efficient**: Uses localStorage cache when available (faster)
5. **Secure**: Server-side metadata only accessible to file owner/admin

## Testing Checklist

- [ ] Upload a file in Browser 1
- [ ] Open new browser tab (Browser 2)
- [ ] Share the file from Browser 2
  - Should fetch metadata from server
  - Should succeed without errors
- [ ] Share the file from a different browser entirely
  - Should work seamlessly
- [ ] Log out and log back in
  - Share should still work

## Database Migration

No manual migration needed! The schema changes are automatically applied when the app starts because the `__init__.py` uses `db.create_all()`.

For new installs:
- Run: `python -m app.run`
- Database will be created with new columns

For existing installations:
- If using SQLite: New columns will be added automatically
- If using other databases: May need manual migration depending on your setup

## Technical Details

### Metadata Storage
- **Location**: `File.iv` and `File.wrapped_key` columns
- **Format**: Base64-encoded strings
- **Size**: Typically 500-1000 bytes total per file
- **Security**: Server validates ownership before allowing access

### API Endpoints

**Upload (Enhanced)**
```
POST /files/upload
Headers: Authorization: Bearer <token>
Body: multipart/form-data
  - file: encrypted file blob
  - iv: base64(initialization vector)
  - wrapped_key: base64(wrapped AES key)
Response: {file_id, sha256, msg}
```

**Get Metadata (New)**
```
GET /files/<file_id>/metadata
Headers: Authorization: Bearer <token>
Response: {file_id, iv, wrapped_key}
Errors:
  - 401: Not authenticated
  - 403: Not file owner/admin
  - 404: Metadata not available
```

## Security Considerations

1. **Authentication Required**: All metadata access requires valid JWT token
2. **Ownership Check**: Only file owner or admin can retrieve metadata
3. **Encryption Preserved**: Metadata is just keys/IVs, not file contents
4. **Base64 Encoded**: No binary data transmitted directly

## Files Modified

1. `app/models.py` - Added `iv` and `wrapped_key` columns
2. `app/routes.py` - Updated upload endpoint and added metadata endpoint
3. `frontend/main.js` - Updated upload and share functions

