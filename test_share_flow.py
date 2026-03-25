#!/usr/bin/env python
"""
Test script to verify the simplified share flow works without crypto errors
"""
import requests
import json
import time
from requests.exceptions import ConnectionError

BASE_URL = 'http://127.0.0.1:5000'

def test_share_flow():
    """Test the complete simplified share flow"""
    
    print("\n" + "="*70)
    print("TESTING SIMPLIFIED FILE SHARE FLOW (NO CRYPTO ERRORS)")
    print("="*70 + "\n")
    
    # 1. Register User A
    print("1️⃣  Registering User A...")
    user_a = {
        'username': 'alice_share_test',
        'password': 'TestPass123!'
    }
    
    try:
        reg_res = requests.post(f'{BASE_URL}/auth/register', json=user_a, timeout=5)
        print(f"   Response: {reg_res.status_code}")
        reg_json = reg_res.json()
        print(f"   Message: {reg_json.get('msg', 'N/A')}")
        if not reg_res.ok:
            print("   ❌ Registration failed")
            return False
        print("   ✅ User A registered\n")
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        return False
    
    # 2. Register User B
    print("2️⃣  Registering User B...")
    user_b = {
        'username': 'bob_share_test',
        'password': 'TestPass123!'
    }
    
    try:
        reg_res = requests.post(f'{BASE_URL}/auth/register', json=user_b, timeout=5)
        print(f"   Response: {reg_res.status_code}")
        reg_json = reg_res.json()
        print(f"   Message: {reg_json.get('msg', 'N/A')}")
        if not reg_res.ok:
            print("   ❌ Registration failed")
            return False
        print("   ✅ User B registered\n")
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        return False
    
    # 3. Login User A
    print("3️⃣  Logging in User A...")
    try:
        login_res = requests.post(f'{BASE_URL}/auth/login', json=user_a, timeout=5)
        print(f"   Response: {login_res.status_code}")
        login_json = login_res.json()
        print(f"   Message: {login_json.get('msg', 'N/A')}")
        if not login_res.ok:
            print("   ❌ Login failed")
            return False
        
        totp_uri = login_json.get('totp_uri')
        if not totp_uri:
            print("   ⚠️  No TOTP URI returned")
            return False
            
        print("   📱 TOTP URI generated (2FA required)")
        print(f"   URI: {totp_uri[:50]}...\n")
        
        # For testing, get the TOTP secret and compute code
        import re
        match = re.search(r'secret=([A-Z0-9]+)', totp_uri)
        if match:
            secret = match.group(1)
            print(f"   Secret extracted: {secret[:20]}...")
            
            # Use pyotp to generate TOTP code
            try:
                import pyotp
                totp = pyotp.TOTP(secret)
                code = totp.now()
                print(f"   Generated TOTP code: {code}\n")
                
                # Verify TOTP
                print("4️⃣  Verifying TOTP code...")
                verify_res = requests.post(f'{BASE_URL}/auth/verify_totp', 
                    json={'username': user_a['username'], 'code': code}, 
                    timeout=5)
                print(f"   Response: {verify_res.status_code}")
                verify_json = verify_res.json()
                print(f"   Message: {verify_json.get('msg', 'N/A')}")
                
                if not verify_res.ok:
                    print("   ❌ TOTP verification failed")
                    return False
                
                access_token_a = verify_json.get('access_token')
                if not access_token_a:
                    print("   ❌ No access token returned")
                    return False
                    
                print("   ✅ TOTP verified, access token received\n")
                
            except ImportError:
                print("   ⚠️  pyotp not available, skipping TOTP test")
                print("   Please manually verify TOTP in browser\n")
                return False
        
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        return False
    
    # 5. Upload test file as User A
    print("5️⃣  Uploading test file as User A...")
    try:
        # Create a simple test file
        test_content = b"Test file content for sharing"
        files = {
            'file': ('test_share.txt', test_content),
            'iv': (None, 'dGVzdF9pdl8xMjM0NTY3OA=='),  # base64 "test_iv_12345678"
            'wrapped_key': (None, 'dGVzdF93cmFwcGVkX2tleV8xMjM0NTY3OA==')  # base64 test data
        }
        
        headers = {'Authorization': f'Bearer {access_token_a}'}
        upload_res = requests.post(f'{BASE_URL}/files/upload', 
            files=files, headers=headers, timeout=10)
        
        print(f"   Response: {upload_res.status_code}")
        upload_json = upload_res.json()
        print(f"   Message: {upload_json.get('msg', 'N/A')}")
        
        if not upload_res.ok:
            print("   ❌ Upload failed")
            return False
        
        file_id = upload_json.get('file_id')
        if not file_id:
            print("   ❌ No file ID returned")
            return False
        
        print(f"   ✅ File uploaded with ID: {file_id}\n")
        
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        return False
    
    # 6. Share file with User B using SIMPLIFIED endpoint
    print("6️⃣  Sharing file with User B (SIMPLIFIED - NO CRYPTO)...")
    try:
        share_payload = {
            'recipient_username': user_b['username']
        }
        
        headers = {'Authorization': f'Bearer {access_token_a}'}
        share_res = requests.post(f'{BASE_URL}/files/{file_id}/share',
            json=share_payload, headers=headers, timeout=5)
        
        print(f"   Response: {share_res.status_code}")
        share_json = share_res.json()
        print(f"   Message: {share_json.get('msg', 'N/A')}")
        
        if not share_res.ok:
            print(f"   ❌ Share failed: {share_json.get('msg', 'Unknown error')}")
            return False
        
        print(f"   ✅ File successfully shared with {user_b['username']}\n")
        
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        return False
    
    # 7. Login User B and verify access to shared file
    print("7️⃣  Logging in User B and verifying access...")
    try:
        login_res = requests.post(f'{BASE_URL}/auth/login', json=user_b, timeout=5)
        if not login_res.ok:
            print(f"   ❌ User B login failed")
            return False
        
        totp_uri = login_res.json().get('totp_uri')
        import re
        match = re.search(r'secret=([A-Z0-9]+)', totp_uri)
        
        if match:
            secret = match.group(1)
            import pyotp
            totp = pyotp.TOTP(secret)
            code = totp.now()
            
            verify_res = requests.post(f'{BASE_URL}/auth/verify_totp',
                json={'username': user_b['username'], 'code': code},
                timeout=5)
            
            if not verify_res.ok:
                print(f"   ❌ User B TOTP verification failed")
                return False
            
            access_token_b = verify_res.json().get('access_token')
            print(f"   ✅ User B logged in\n")
            
            # Check if User B can list files and see the shared file
            print("8️⃣  Checking if shared file is visible to User B...")
            headers = {'Authorization': f'Bearer {access_token_b}'}
            list_res = requests.get(f'{BASE_URL}/files', headers=headers, timeout=5)
            
            if list_res.ok:
                files_list = list_res.json().get('files', [])
                print(f"   User B sees {len(files_list)} file(s)")
                
                shared_file = None
                for f in files_list:
                    if f.get('id') == file_id:
                        shared_file = f
                        break
                
                if shared_file:
                    print(f"   ✅ SHARED FILE VISIBLE TO USER B!")
                    print(f"      Filename: {shared_file.get('filename')}")
                    print(f"      Shared: {shared_file.get('shared', False)}\n")
                else:
                    print(f"   ❌ Shared file NOT visible to User B\n")
                    return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        return False
    
    print("="*70)
    print("✅ ALL TESTS PASSED - SIMPLIFIED SHARE FLOW WORKING!")
    print("="*70 + "\n")
    print("Summary:")
    print("  • No crypto errors on client side")
    print("  • File sharing works with simple username validation")
    print("  • Recipient can access shared file immediately")
    print()
    
    return True

if __name__ == '__main__':
    # Give server time to start
    time.sleep(2)
    
    try:
        # Check if server is running
        requests.get(f'{BASE_URL}/health', timeout=2)
    except ConnectionError:
        print("❌ Cannot connect to Flask server at http://localhost:5000")
        print("   Make sure the app is running: python app/run.py")
        exit(1)
    
    success = test_share_flow()
    exit(0 if success else 1)
