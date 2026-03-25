"""Unit tests for auth and file operations"""
import unittest
import json
from app import create_app, db
from app.models import User, File


class AuthTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_register_success(self):
        """Test successful user registration"""
        response = self.client.post('/auth/register', 
            json={'username': 'alice', 'password': 'Password123', 'role': 'viewer'})
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('totp_provisioning_uri', data)
    
    def test_register_weak_password(self):
        """Test registration with weak password"""
        response = self.client.post('/auth/register', 
            json={'username': 'alice', 'password': 'weak', 'role': 'viewer'})
        self.assertEqual(response.status_code, 400)
    
    def test_register_invalid_username(self):
        """Test registration with invalid username"""
        response = self.client.post('/auth/register', 
            json={'username': 'a', 'password': 'Password123', 'role': 'viewer'})
        self.assertEqual(response.status_code, 400)
    
    def test_register_duplicate_username(self):
        """Test registration with duplicate username"""
        self.client.post('/auth/register', 
            json={'username': 'alice', 'password': 'Password123', 'role': 'viewer'})
        response = self.client.post('/auth/register', 
            json={'username': 'alice', 'password': 'Password456', 'role': 'viewer'})
        self.assertEqual(response.status_code, 400)


class FileTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_list_files_without_auth(self):
        """Test list files without JWT token"""
        response = self.client.get('/files/')
        self.assertEqual(response.status_code, 401)
    
    def test_upload_without_auth(self):
        """Test upload without JWT token"""
        response = self.client.post('/files/upload')
        self.assertEqual(response.status_code, 401)


class ShareTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def register_user(self, username, password='Password123', role='viewer'):
        return self.client.post('/auth/register', json={'username': username, 'password': password, 'role': role})

    def login_user(self, username, password='Password123'):
        # fetch totp from debug endpoint (debug-only)
        r = self.client.get(f'/auth/debug/totp/{username}')
        data = json.loads(r.data)
        code = data.get('totp_code')
        return self.client.post('/auth/login', json={'username': username, 'password': password, 'totp_code': code})

    def test_owner_can_share_and_recipient_sees_share(self):
        # create two users
        self.register_user('owner')
        self.register_user('bob')

        with self.app.app_context():
            # ensure owner has a public_key so flow resembles real world
            owner = User.query.filter_by(username='owner').first()
            owner.public_key = '-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqh...IDAQAB\n-----END PUBLIC KEY-----'
            db.session.commit()

        # login owner
        r = self.login_user('owner')
        self.assertEqual(r.status_code, 200)
        token = json.loads(r.data).get('access_token')

        # create a file owned by owner
        with self.app.app_context():
            owner = User.query.filter_by(username='owner').first()
            f = File(filename='secret.txt', storage_path='uploads/secret.enc', sha256='deadbeef', owner_id=owner.id)
            db.session.add(f)
            db.session.commit()
            file_id = f.id

        # owner shares the file with bob
        share_payload = {'recipient_username': 'bob', 'wrapped_key': 'dummywrapped=='}
        res = self.client.post(f'/files/{file_id}/share', json=share_payload, headers={'Authorization': 'Bearer ' + token})
        self.assertEqual(res.status_code, 200)

        # login as bob and list files; bob should see the shared file
        r2 = self.login_user('bob')
        self.assertEqual(r2.status_code, 200)
        bob_token = json.loads(r2.data).get('access_token')

        list_res = self.client.get('/files/', headers={'Authorization': 'Bearer ' + bob_token})
        self.assertEqual(list_res.status_code, 200)
        items = json.loads(list_res.data)
        self.assertTrue(any(item.get('id') == file_id and item.get('shared') and item.get('wrapped_key') for item in items))

    def test_non_owner_cannot_share(self):
        # create users
        self.register_user('alice')
        self.register_user('charlie')

        # login alice
        r = self.login_user('alice')
        token = json.loads(r.data).get('access_token')

        # create file owned by someone else (simulate owner 'someone')
        with self.app.app_context():
            other = User(username='someone', password_hash='x', role='viewer')
            db.session.add(other)
            db.session.commit()
            f = File(filename='x.txt', storage_path='uploads/x.enc', sha256='aa', owner_id=other.id)
            db.session.add(f)
            db.session.commit()
            file_id = f.id

        share_payload = {'recipient_username': 'charlie', 'wrapped_key': 'k'}
        res = self.client.post(f'/files/{file_id}/share', json=share_payload, headers={'Authorization': 'Bearer ' + token})
        self.assertEqual(res.status_code, 403)


if __name__ == '__main__':
    unittest.main()
