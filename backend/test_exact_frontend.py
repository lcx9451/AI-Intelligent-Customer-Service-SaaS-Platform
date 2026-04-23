import requests
import json

# Simulate frontend flow exactly
session = requests.Session()

# 1. Login
r1 = session.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
print(f"Login status: {r1.status_code}")
login_resp = r1.json()
print(f"Login response code: {login_resp.get('code')}")

if login_resp.get('code') == 0:
    token = login_resp['data']['access_token']
    print(f"Token obtained: {token[:30]}...")
    
    # 2. Send chat message (exactly like frontend does)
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
    print(f"\nChat status: {r2.status_code}")
    chat_resp = r2.json()
    print(f"Chat response code: {chat_resp.get('code')}")
    print(f"Chat response message: {chat_resp.get('message')}")
    if chat_resp.get('data'):
        print(f"Chat reply: {chat_resp['data'].get('reply')}")
    else:
        print(f"Chat data is None!")
        print(f"Full response: {json.dumps(chat_resp, indent=2)}")
else:
    print(f"Login failed: {login_resp.get('message')}")
