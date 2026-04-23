import requests
import json

# Login
r = requests.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
token = r.json()['data']['access_token']

# Send chat
r2 = requests.post('http://localhost:8000/api/v1/chat', json={
    'session_id': None,
    'content': '你好',
    'language': 'zh-CN',
    'channel': 'website'
}, headers={'Authorization': f'Bearer {token}'})

print(f'Status: {r2.status_code}')

# Check content-type
print(f'Content-Type: {r2.headers.get("content-type")}')

# Check if response is valid JSON
try:
    resp = r2.json()
    print(f'Valid JSON: Yes')
    print(f'Code: {resp.get("code")}')
    print(f'Data keys: {list(resp.get("data", {}).keys()) if resp.get("data") else None}')
except Exception as e:
    print(f'Invalid JSON: {e}')
    print(f'Raw content: {r2.text[:200]}')
