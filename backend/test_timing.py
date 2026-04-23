import requests
import json
import time

# Simulate frontend request with timing
session = requests.Session()

print("Testing login...")
t0 = time.time()
r1 = session.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
t1 = time.time()
print(f"Login took {t1-t0:.2f}s")
print(f"Login status: {r1.status_code}")

token = r1.json()['data']['access_token']

print("\nTesting chat...")
t2 = time.time()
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
    },
    timeout=30
)
t3 = time.time()
print(f"Chat took {t3-t2:.2f}s")
print(f"Chat status: {r2.status_code}")

chat_resp = r2.json()
print(f"Response code: {chat_resp.get('code')}")
if chat_resp.get('data'):
    print(f"Reply: {chat_resp['data'].get('reply')[:50]}...")
    print(f"Model: {chat_resp['data'].get('model_used')}")
else:
    print(f"No data in response!")
    print(f"Full response: {json.dumps(chat_resp, indent=2)[:500]}")
