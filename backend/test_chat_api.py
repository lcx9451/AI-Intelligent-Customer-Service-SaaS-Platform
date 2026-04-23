import requests
import json

r = requests.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
print(f"Login Status: {r.status_code}")
if r.status_code != 200:
    print(f"Login failed: {r.text}")
    exit(1)

token = r.json()['data']['access_token']
print(f"Token: {token[:40]}...")

r2 = requests.post('http://localhost:8000/api/v1/chat', json={
    'content': '你好，有什么好的产品推荐？'
}, headers={'Authorization': f'Bearer {token}'})

print(f"Chat Status: {r2.status_code}")
if r2.status_code == 200:
    data = r2.json()['data']
    print(f"Model: {data.get('model_used')}")
    print(f"Reply: {data.get('reply')}")
    print(f"Intent: {data.get('intent')}")
    print(f"Confidence: {data.get('confidence')}")
else:
    print(f"Error: {r2.text[:500]}")
