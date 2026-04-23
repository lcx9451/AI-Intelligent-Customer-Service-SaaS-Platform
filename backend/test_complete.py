import requests
import json

# Exact simulation of frontend request
session = requests.Session()

# Login
login_resp = session.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})

print(f"=== LOGIN ===")
print(f"Status: {login_resp.status_code}")
print(f"Content-Type: {login_resp.headers.get('content-type')}")
login_data = login_resp.json()
print(f"Response code: {login_data.get('code')}")
print(f"Response message: {login_data.get('message')}")
print(f"Has data: {login_data.get('data') is not None}")

if login_data.get('code') == 0 and login_data.get('data'):
    token = login_data['data']['access_token']
    print(f"Token: {token[:20]}...")
    
    # Chat request
    chat_resp = session.post(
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
    
    print(f"\n=== CHAT ===")
    print(f"Status: {chat_resp.status_code}")
    print(f"Content-Type: {chat_resp.headers.get('content-type')}")
    chat_data = chat_resp.json()
    print(f"Response code: {chat_data.get('code')}")
    print(f"Response message: {chat_data.get('message')}")
    print(f"Has data: {chat_data.get('data') is not None}")
    
    if chat_data.get('data'):
        data = chat_data['data']
        print(f"\nSession ID: {data.get('session_id')}")
        print(f"Reply: {data.get('reply')}")
        print(f"Model: {data.get('model_used')}")
    else:
        print(f"\nERROR: No data in response!")
        print(json.dumps(chat_data, indent=2)[:500])
else:
    print(f"Login failed: {login_data.get('message')}")
