import requests
import json

# Login first
r = requests.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
token = r.json()['data']['access_token']
print(f'Login OK, token: {token[:30]}...')

# Send chat message exactly like frontend does
r2 = requests.post('http://localhost:8000/api/v1/chat', json={
    'session_id': None,
    'content': '你好',
    'language': 'zh-CN',
    'channel': 'website'
}, headers={'Authorization': f'Bearer {token}'})

print(f'Chat Status: {r2.status_code}')
resp = r2.json()
print(f'Response: {json.dumps(resp, indent=2, ensure_ascii=False)[:500]}')
