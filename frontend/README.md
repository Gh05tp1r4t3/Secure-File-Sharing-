Frontend demo (no-build)

Open `frontend/index.html` in a browser while the Flask backend is running on the same host:port (e.g., http://localhost:5000). The demo will:

- Register a user and generate an RSA keypair in the browser (public key sent to server)
- Show the TOTP provisioning URI returned by the server (copy it into your authenticator app)
- Login with TOTP to obtain an access token
- Encrypt files client-side (AES-GCM) and upload the encrypted blob
- Store the wrapped AES key locally in localStorage so the same browser session can decrypt downloads

Limitations:
- This is a prototype/demo; keys stored in sessionStorage/localStorage are NOT secure for production.
- Sharing to other users isn't implemented yet (requires fetching recipients' public keys and wrapping keys for them).
