import requests
import json

# Login first with exact credentials
r = requests.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
print(f'Login Status: {r.status_code}')

if r.status_code != 200:
    print(f'Login failed: {r.text}')
    exit(1)

token = r.json()['data']['access_token']
print(f'Got token: {token[:30]}...')

# Now simulate what browser does - with session storage token
session = requests.Session()
session.headers.update({'Authorization': f'Bearer {token}'})

# Send chat message like frontend does
r2 = session.post('http://localhost:8000/api/v1/chat', json={
    'session_id': None,
    'content': '你好',
    'language': 'zh-CN',
    'channel': 'website'
})

print(f'\nChat Status: {r2.status_code}')
print(f'Chat Response Headers:')
for k, v in r2.headers.items():
    if k.lower() in ['content-type', 'content-length']:
        print(f'  {k}: {v}')

resp = r2.json()
print(f'\nChat Response:')
print(json.dumps(resp, indent=2, ensure_ascii=False))
