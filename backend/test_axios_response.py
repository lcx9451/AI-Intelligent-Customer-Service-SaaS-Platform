import requests
import json

# Simulate frontend request exactly
session = requests.Session()

# Login
r1 = session.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
token = r1.json()['data']['access_token']

# Now simulate axios POST request
r2 = session.post(
    'http://localhost:8000/api/v1/chat',
    json={
        'session_id': None,
        'content': '你好',
        'language': 'zh-CN',
        'channel': 'website'
    },
    headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
)

print(f"Status: {r2.status_code}")
print(f"Content-Type: {r2.headers.get('content-type')}")

# Parse response like axios does
response = r2.json()
print(f"\nresponse.data: {response}")
print(f"\nresponse.data.data: {response.get('data')}")
print(f"\nAccessing response.data.data.session_id: {response.get('data', {}).get('session_id')}")
print(f"Accessing response.data.data.reply: {response.get('data', {}).get('reply')}")
print(f"Accessing response.data.data.model_used: {response.get('data', {}).get('model_used')}")
