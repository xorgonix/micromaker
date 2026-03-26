from starlette.testclient import TestClient
from app.app import app

client = TestClient(app)

# Login first
resp = client.post('/login_post', data={'username': 'admin', 'password': 'admin123'}, follow_redirects=False)
print(f"Login status: {resp.status_code}")

# Test chat usage endpoint
resp = client.get('/chat/usage')
print(f"Usage status: {resp.status_code}")
print(f"Usage response: {resp.text[:500]}")

# Test chat threads endpoint
resp = client.get('/chat/threads')
print(f"Threads status: {resp.status_code}")
print(f"Threads response: {resp.text[:500]}")

# Test create thread
resp = client.post('/chat/thread/create', json={'title': 'Test Chat'})
print(f"Create thread status: {resp.status_code}")
print(f"Create thread response: {resp.text[:500]}")
