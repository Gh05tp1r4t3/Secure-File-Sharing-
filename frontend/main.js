// main.js - frontend demo using Web Crypto API
const API_BASE = window.location.origin; // assumes same host:port as backend

let rsaKeyPair = null; // holds {publicKey, privateKey} in session
let accessToken = null;

function bufToBase64(b){ return btoa(String.fromCharCode(...new Uint8Array(b))); }
function base64ToBuf(s){ const bin = atob(s); const buf = new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) buf[i]=bin.charCodeAt(i); return buf.buffer; }

async function generateRSAKeyPair(){
  const kp = await crypto.subtle.generateKey({name:'RSA-OAEP', modulusLength:2048, publicExponent:new Uint8Array([1,0,1]), hash:'SHA-256'}, true, ['encrypt','decrypt','wrapKey','unwrapKey']);
  rsaKeyPair = kp;
  return kp;
}

async function exportPublicKeyPEM(pubKey){
  const spki = await crypto.subtle.exportKey('spki', pubKey);
  const b64 = bufToBase64(spki);
  const pem = '-----BEGIN PUBLIC KEY-----\n'+b64.match(/.{1,64}/g).join('\n')+'\n-----END PUBLIC KEY-----';
  return pem;
}

async function importPublicKeyPEM(pem){
  // Remove PEM headers and newlines
  const b64 = pem.replace(/-----BEGIN PUBLIC KEY-----/, '')
               .replace(/-----END PUBLIC KEY-----/, '')
               .replace(/\n/g, '');
  const buf = base64ToBuf(b64);
  const pubKey = await crypto.subtle.importKey('spki', buf, {name:'RSA-OAEP', hash:'SHA-256'}, true, ['encrypt','wrapKey']);
  return pubKey;
}

async function register(){
  const username = document.getElementById('regUsername').value;
  const password = document.getElementById('regPassword').value;
  const role = document.getElementById('regRole').value || 'viewer';
  
  if(!username || !password) { 
    alert('Username and password are required'); 
    return; 
  }

  if(username.length < 3 || username.length > 20) {
    alert('Username must be 3-20 characters');
    return;
  }

  if(password.length < 8) {
    alert('Password must be at least 8 characters');
    return;
  }

  const regBtn = event.target;
  regBtn.disabled = true;
  regBtn.textContent = '⏳ Creating account...';

  try {
    await generateRSAKeyPair();
    regBtn.textContent = '🔑 Generating security keys...';
    const pubPem = await exportPublicKeyPEM(rsaKeyPair.publicKey);

    regBtn.textContent = '📤 Creating account...';
    const res = await fetch(API_BASE + '/auth/register', {
      method:'POST', 
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({username, password, role, public_key: pubPem})
    });
    
    const j = await res.json();
    const regResEl = document.getElementById('regResult');
    
    if(res.ok) {
      // store keys in sessionStorage (for demo only)
      const exportedPriv = await crypto.subtle.exportKey('pkcs8', rsaKeyPair.privateKey);
      sessionStorage.setItem('privateKey_pkcs8', bufToBase64(exportedPriv));
      
      if(regResEl) {
        regResEl.innerHTML = '<div style="background: #d1fae5; padding: 16px; border-radius: 8px; border-left: 4px solid var(--success); color: #065f46;"><strong>✓ Account created successfully!</strong><br><br>📱 <strong>Save your authenticator secret:</strong><br><code style="background: white; padding: 8px; border-radius: 4px; display: block; margin: 8px 0; word-break: break-all; font-size: 0.85rem;">' + (j.provisioning_uri || j.totp_secret || '') + '</code><br><br>⏱️ Redirecting to login in 3 seconds...</div>';
      }
      
      // after registering, redirect to login
      setTimeout(() => { window.location.href = '/frontend/login.html'; }, 3500);
    } else {
      if(regResEl) {
        regResEl.innerHTML = '<div style="background: #fee2e2; padding: 16px; border-radius: 8px; border-left: 4px solid var(--danger); color: #7f1d1d;">❌ Registration failed: ' + (j.msg || j.message || 'Unknown error') + '</div>';
      }
      regBtn.disabled = false;
      regBtn.textContent = 'Create Account';
    }
  } catch(err) {
    const regResEl = document.getElementById('regResult');
    if(regResEl) {
      regResEl.innerHTML = '<div style="background: #fee2e2; padding: 16px; border-radius: 8px; border-left: 4px solid var(--danger); color: #7f1d1d;">❌ Error: ' + err.message + '</div>';
    }
    regBtn.disabled = false;
    regBtn.textContent = 'Create Account';
  }
}

async function login(){
  const username = document.getElementById('loginUsername').value;
  const password = document.getElementById('loginPassword').value;
  const totp = document.getElementById('loginTotp').value;
  if(!username || !password || !totp) { 
    alert('Please fill in all fields'); 
    return; 
  }

  if(totp.length !== 6 || isNaN(totp)) {
    alert('TOTP code must be 6 digits');
    return;
  }

  const loginBtn = event.target;
  loginBtn.disabled = true;
  loginBtn.textContent = '⏳ Signing in...';

  try {
    const res = await fetch(API_BASE + '/auth/login', {
      method:'POST', 
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({username, password, totp_code: totp})
    });
    
    const j = await res.json();
    const loginResEl = document.getElementById('loginResult');
    
    if(res.ok){
      accessToken = j.access_token; 
      sessionStorage.setItem('access_token', accessToken);
      
      // Store public key for encryption (received from server)
      if(j.public_key) {
        sessionStorage.setItem('publicKey_pem', j.public_key);
      }
      
      // IMPORTANT: Generate a fresh RSA key pair for this session
      // This ensures the user can share files from any login session
      loginBtn.textContent = '🔑 Initializing security keys...';
      await generateRSAKeyPair();
      
      // Store private key in sessionStorage for file sharing
      const exportedPriv = await crypto.subtle.exportKey('pkcs8', rsaKeyPair.privateKey);
      sessionStorage.setItem('privateKey_pkcs8', bufToBase64(exportedPriv));
      
      if(loginResEl) loginResEl.innerText = 'Logged in — redirecting...';
      // redirect to home (dashboard)
      setTimeout(() => { window.location.href = '/'; }, 1000);
    } else {
      loginBtn.disabled = false;
      loginBtn.textContent = 'Sign In';
      if(loginResEl) {
        const errMsg = j.msg || j.message || 'Login failed';
        loginResEl.innerText = '❌ ' + errMsg;
      }
    }
  } catch(err) {
    loginBtn.disabled = false;
    loginBtn.textContent = 'Sign In';
    const loginResEl = document.getElementById('loginResult');
    if(loginResEl) {
      loginResEl.innerText = '❌ Error: ' + (err.message || 'Login failed');
    }
  }
}

async function fetchTOTPCode(){
  const username = document.getElementById('loginUsername').value;
  if(!username) { 
    const errorEl = document.getElementById('totpError');
    if(errorEl) {
      errorEl.innerText = '⚠️ Please enter your username first';
      errorEl.classList.add('show');
    }
    return; 
  }

  const displayEl = document.getElementById('totpDisplay');
  const errorEl = document.getElementById('totpError');
  const codeEl = document.getElementById('totpCodeValue');
  const timerEl = document.getElementById('totpTimer');
  const btn = document.getElementById('btnFetchTotp');
  
  if(displayEl) displayEl.classList.remove('show');
  if(errorEl) errorEl.classList.remove('show');

  btn.disabled = true;
  btn.textContent = '⏳ Loading...';

  try {
    const res = await fetch(API_BASE + '/auth/debug/totp/' + encodeURIComponent(username));
    const data = await res.json();
    
    if(res.ok && data.totp_code){
      // Format code as 6 digits
      const codeStr = data.totp_code.toString().padStart(6, '0');
      const codeOnly = codeStr; // For input field
      const displayFormat = codeStr.slice(0,3) + '-' + codeStr.slice(3,6);
      
      if(codeEl) codeEl.innerText = displayFormat;
      if(displayEl) displayEl.classList.add('show');
      
      // Auto-fill the TOTP input (without dashes for submission)
      document.getElementById('loginTotp').value = codeOnly;
      
      // Copy to clipboard
      navigator.clipboard.writeText(codeOnly).catch(err => console.log('Clipboard not available'));

      // Start countdown timer
      let timeLeft = 30; // Typical TOTP validity period
      if(timerEl) timerEl.textContent = timeLeft;
      
      const timerInterval = setInterval(() => {
        timeLeft--;
        if(timerEl) timerEl.textContent = timeLeft;
        if(timeLeft <= 0) {
          clearInterval(timerInterval);
          if(displayEl) displayEl.classList.remove('show');
        }
      }, 1000);

    } else {
      throw new Error(data.msg || data.message || 'User not found or error retrieving code');
    }
  } catch(err) {
    if(errorEl) {
      errorEl.innerText = '❌ ' + (err.message || 'Failed to fetch code');
      errorEl.classList.add('show');
    }
  } finally {
    btn.disabled = false;
    btn.textContent = 'Get Code';
  }
}

async function encryptAndUpload(){
  if(!accessToken){ accessToken = sessionStorage.getItem('access_token'); if(!accessToken){ alert('Please login first'); return; }}
  
  const fileInput = document.getElementById('fileInput');
  if(!fileInput.files.length) { alert('Please choose a file'); return; }
  
  const file = fileInput.files[0];
  const uploadBtn = document.getElementById('btnEncryptUpload');
  const statusMsg = document.getElementById('statusMessage');
  const progressBar = document.getElementById('progressBar');
  const progressFill = document.getElementById('progressFill');
  
  uploadBtn.disabled = true;
  uploadBtn.textContent = '⏳ Encrypting...';

  try {
    const ab = await file.arrayBuffer();

    // Load public key from sessionStorage (stored during login)
    let publicKey = null;
    const pubKeyPem = sessionStorage.getItem('publicKey_pem');
    if(pubKeyPem) {
      publicKey = await importPublicKeyPEM(pubKeyPem);
    } else {
      throw new Error('Public key not available; please login again');
    }

    uploadBtn.textContent = '🔐 Generating encryption key...';
    
    // generate AES-GCM key and iv
    const aesKey = await crypto.subtle.generateKey({name:'AES-GCM', length:256}, true, ['encrypt','decrypt']);
    const iv = crypto.getRandomValues(new Uint8Array(12));

    uploadBtn.textContent = '🔒 Encrypting file...';
    const encrypted = await crypto.subtle.encrypt({name:'AES-GCM', iv}, aesKey, ab);

    uploadBtn.textContent = '🔑 Wrapping encryption key...';
    // wrap AES key with user's public key
    const wrapped = await crypto.subtle.wrapKey('raw', aesKey, publicKey, {name:'RSA-OAEP'});

    uploadBtn.textContent = '📤 Uploading...';
    progressBar.classList.add('show');
    progressFill.style.width = '30%';

    // upload encrypted blob as file
    const form = new FormData();
    const blob = new Blob([new Uint8Array(encrypted)], {type:'application/octet-stream'});
    form.append('file', blob, file.name + '.enc');
    
    // Also send encryption metadata to server for later retrieval during sharing
    form.append('iv', bufToBase64(iv.buffer));
    form.append('wrapped_key', bufToBase64(wrapped));

    progressFill.style.width = '60%';

    const res = await fetch(API_BASE + '/files/upload', { 
      method:'POST', 
      headers: { 'Authorization': 'Bearer ' + accessToken }, 
      body: form 
    });
    
    progressFill.style.width = '100%';
    
    let j;
    try {
      j = await res.json();
    } catch(parseErr) {
      // Response was not JSON (likely an HTML error page)
      throw new Error('Server error: ' + (res.statusText || 'Invalid response'));
    }
    
    if(res.ok && j.file_id){
      // save metadata for decryption: wrappedKey, iv (base64) - also stored on server now
      const meta = { wrappedKey: bufToBase64(wrapped), iv: bufToBase64(iv.buffer), origName: file.name };
      localStorage.setItem('file_meta_' + j.file_id, JSON.stringify(meta));
      
      if(statusMsg) {
        statusMsg.className = 'status-message success show';
        statusMsg.innerHTML = `✓ File uploaded successfully!<br>File ID: <strong>${j.file_id}</strong><br>SHA-256: <code style="font-size: 0.85rem; word-break: break-all;">${j.sha256}</code>`;
      }
      
      // Clear file input
      fileInput.value = '';
      document.getElementById('fileInfo').style.display = 'none';
      
      setTimeout(() => {
        window.location.href = '/frontend/files.html';
      }, 2000);
    } else {
      throw new Error(j.msg || 'Upload failed');
    }
  } catch(err) {
    if(statusMsg) {
      statusMsg.className = 'status-message error show';
      statusMsg.innerHTML = '❌ ' + err.message;
    }
  } finally {
    uploadBtn.disabled = false;
    uploadBtn.textContent = '🔐 Encrypt & Upload';
    progressFill.style.width = '0%';
    setTimeout(() => progressBar.classList.remove('show'), 2000);
  }
}

async function listFiles(){
  accessToken = accessToken || sessionStorage.getItem('access_token');
  if(!accessToken){ window.location.href = '/frontend/login.html'; return; }
  
  const loadingEl = document.getElementById('filesLoading');
  const emptyEl = document.getElementById('filesEmpty');
  const ul = document.getElementById('filesList');
  
  if(loadingEl) loadingEl.style.display = 'block';
  if(ul) ul.innerHTML = '';
  if(emptyEl) emptyEl.style.display = 'none';

  try {
    const res = await fetch(API_BASE + '/files/', { headers: { 'Authorization': 'Bearer ' + accessToken } });
    
    if(!res.ok) {
      throw new Error('Failed to fetch files (Status: ' + res.status + ')');
    }
    
    let j;
    try {
      j = await res.json();
    } catch(parseErr) {
      throw new Error('Invalid response from server');
    }
    
    if(loadingEl) loadingEl.style.display = 'none';
    
    if(!j || j.length === 0) {
      if(emptyEl) emptyEl.style.display = 'block';
      return;
    }
    
    j.forEach(f => {
      const li = document.createElement('li');
      
      const fileInfo = document.createElement('div');
      fileInfo.className = 'file-info';
      
      const fileName = document.createElement('div');
      fileName.className = 'file-name-display';
      fileName.textContent = f.filename || 'Unnamed file';
      
      const fileMeta = document.createElement('div');
      fileMeta.className = 'file-meta';
      fileMeta.innerHTML = `📝 ${f.id} • SHA-256: <code style="font-size: 0.8rem;">${f.sha256.substring(0, 16)}...</code>`;
      
      fileInfo.appendChild(fileName);
      fileInfo.appendChild(fileMeta);
      
      const actions = document.createElement('div');
      actions.className = 'file-actions';
      
      const downloadBtn = document.createElement('button');
      downloadBtn.textContent = '📥 Download';
      downloadBtn.onclick = () => downloadAndDecrypt(f.id, f.filename);
      
      const shareBtn = document.createElement('button');
      shareBtn.textContent = '🔗 Share';
      shareBtn.onclick = () => shareFile(f.id, f.filename);

      const deleteBtn = document.createElement('button');
      deleteBtn.className = 'danger';
      deleteBtn.textContent = '🗑️ Delete';
      deleteBtn.onclick = () => {
        if(confirm('Delete file: ' + f.filename + '?')) {
          deleteFile(f.id);
        }
      };
      
      actions.appendChild(downloadBtn);
      actions.appendChild(shareBtn);
      actions.appendChild(deleteBtn);
      
      li.appendChild(fileInfo);
      li.appendChild(actions);
      ul.appendChild(li);
    });
  } catch(err) {
    if(loadingEl) loadingEl.style.display = 'none';
    if(ul) ul.innerHTML = '<li style="padding: 20px; text-align: center; color: var(--danger);">❌ Error loading files: ' + err.message + '</li>';
  }
}

async function downloadAndDecrypt(fileId, filename){
  accessToken = accessToken || sessionStorage.getItem('access_token');
  if(!accessToken){ window.location.href = '/frontend/login.html'; return; }
  const res = await fetch(API_BASE + '/files/' + fileId + '/download', { headers: { 'Authorization': 'Bearer ' + accessToken } });
  if(!res.ok){ alert('download failed: ' + res.status); return; }
  const blob = await res.blob();
  const ab = await blob.arrayBuffer();

  const metaRaw = localStorage.getItem('file_meta_' + fileId);
  if(!metaRaw){ alert('no local metadata to decrypt this file (meta not stored in this browser)'); return; }
  const meta = JSON.parse(metaRaw);
  const wrapped = base64ToBuf(meta.wrappedKey);
  const iv = base64ToBuf(meta.iv);

  // import private key from sessionStorage
  const pkcs8 = sessionStorage.getItem('privateKey_pkcs8');
  if(!pkcs8){ alert('private key missing in session; cannot decrypt'); return; }
  const priv_buf = base64ToBuf(pkcs8);
  const priv = await crypto.subtle.importKey('pkcs8', priv_buf, {name:'RSA-OAEP', hash:'SHA-256'}, true, ['unwrapKey','decrypt']);

  // unwrap AES key
  const aesKey = await crypto.subtle.unwrapKey('raw', wrapped, priv, {name:'RSA-OAEP'}, { name:'AES-GCM', length:256 }, true, ['decrypt']);

  // decrypt
  const decrypted = await crypto.subtle.decrypt({name:'AES-GCM', iv:new Uint8Array(iv)}, aesKey, ab);

  const outBlob = new Blob([decrypted], {type:'application/octet-stream'});
  const url = URL.createObjectURL(outBlob);
  const a = document.createElement('a'); a.href = url; a.download = meta.origName || filename.replace(/\.enc$/, ''); a.click();
  URL.revokeObjectURL(url);
}

async function shareFile(fileId, filename){
  // Validate user is authenticated
  accessToken = accessToken || sessionStorage.getItem('access_token');
  if(!accessToken){ 
    alert('❌ Please login first');
    window.location.href = '/frontend/login.html'; 
    return; 
  }

  const recipient = prompt('Enter recipient username to share with:');
  if(!recipient || !recipient.trim()){ 
    return; 
  }

  // Validate recipient username format
  if(recipient.trim().length < 3 || recipient.trim().length > 20) {
    alert('❌ Invalid username format');
    return;
  }

  try {
    console.log('Sharing file', fileId, 'with', recipient);
    
    const payload = { recipient_username: recipient.trim() };
    const shareRes = await fetch(API_BASE + '/files/' + fileId + '/share', { 
      method: 'POST', 
      headers: { 
        'Content-Type': 'application/json', 
        'Authorization': 'Bearer ' + accessToken 
      }, 
      body: JSON.stringify(payload) 
    });
    
    console.log('Share response status:', shareRes.status);
    let shareJson;
    try {
      shareJson = await shareRes.json();
    } catch(parseErr) {
      console.error('Share response parse error:', parseErr);
      throw new Error('Server error: ' + (shareRes.statusText || 'Invalid response'));
    }
    
    if(!shareRes.ok){ 
      throw new Error(shareJson.msg || 'Share operation failed (Status: ' + shareRes.status + ')'); 
    }

    alert('✅ ' + shareJson.msg);
    listFiles();

  } catch(err){
    console.error('Share error:', err);
    const errorMsg = (err && err.message) ? err.message : String(err || 'Unknown error');
    alert('❌ Share failed: ' + errorMsg);
  }
}


async function deleteFile(fileId){
  accessToken = accessToken || sessionStorage.getItem('access_token');
  if(!accessToken){ window.location.href = '/frontend/login.html'; return; }
  
  try {
    const res = await fetch(API_BASE + '/files/' + fileId + '/delete', { 
      method: 'DELETE',
      headers: { 'Authorization': 'Bearer ' + accessToken } 
    });
    
    if(res.ok) {
      // Remove metadata from localStorage
      localStorage.removeItem('file_meta_' + fileId);
      // Refresh file list
      listFiles();
    } else {
      alert('Failed to delete file');
    }
  } catch(err) {
    alert('Error deleting file: ' + err.message);
  }
}

// Attach event listeners only where elements exist (supports multiple pages)
const elBtnRegister = document.getElementById('btnRegister');
if (elBtnRegister) elBtnRegister.addEventListener('click', register);

const elBtnLogin = document.getElementById('btnLogin');
if (elBtnLogin) elBtnLogin.addEventListener('click', login);

const elBtnFetchTotp = document.getElementById('btnFetchTotp');
if (elBtnFetchTotp) elBtnFetchTotp.addEventListener('click', fetchTOTPCode);

const elBtnEncrypt = document.getElementById('btnEncryptUpload');
if (elBtnEncrypt) elBtnEncrypt.addEventListener('click', encryptAndUpload);

const elBtnList = document.getElementById('btnList');
if (elBtnList) elBtnList.addEventListener('click', listFiles);

// restore token and keys if available
if (sessionStorage.getItem('access_token')) accessToken = sessionStorage.getItem('access_token');
// private key stored in sessionStorage when registering in this browser session

// Decode JWT payload (naive, for client-side display only)
function decodeJwtPayload(token){
  try{
    const parts = token.split('.');
    if(parts.length !== 3) return null;
    const payload = parts[1];
    // base64url -> base64
    const b = payload.replace(/-/g, '+').replace(/_/g, '/') + '=='.slice((2 - payload.length * 3) & 3);
    const json = atob(b);
    return JSON.parse(json);
  }catch(e){ return null; }
}

function updateAuthUI(){
  const token = sessionStorage.getItem('access_token') || accessToken;
  const loggedInSection = document.getElementById('loggedIn');
  const loggedOutSection = document.getElementById('loggedOut');
  const authStatus = document.getElementById('authStatus');
  const whoami = document.getElementById('whoami');

  if(token){
    const payload = decodeJwtPayload(token) || {};
    const username = payload.username || 'user';
    if(loggedInSection) loggedInSection.style.display = 'block';
    if(loggedOutSection) loggedOutSection.style.display = 'none';
    if(authStatus) authStatus.innerText = `Signed in as ${username}`;
    if(whoami) whoami.innerText = username;
  } else {
    if(loggedInSection) loggedInSection.style.display = 'none';
    if(loggedOutSection) loggedOutSection.style.display = 'block';
    if(authStatus) authStatus.innerText = '';
  }
}

function logout(){
  sessionStorage.removeItem('access_token');
  sessionStorage.removeItem('privateKey_pkcs8');
  sessionStorage.removeItem('publicKey_pem');
  localStorage.clear();
  accessToken = null;
  updateAuthUI();
}

const logoutBtn = document.getElementById('btnLogout');
if(logoutBtn) logoutBtn.addEventListener('click', logout);

// call once on load to update home UI
updateAuthUI();
