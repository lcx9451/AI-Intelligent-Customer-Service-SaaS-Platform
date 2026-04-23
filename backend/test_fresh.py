import requests
import json

r = requests.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123456'
})
print(f"Login status: {r.status_code}")
token = r.json()['data']['access_token']

r2 = requests.post('http://localhost:8000/api/v1/chat', json={
    'content': '有什么好的产品推荐？'
}, headers={'Authorization': f'Bearer {token}'})

print(f"Chat status: {r2.status_code}")
print(f"Response: {json.dumps(r2.json(), indent=2, ensure_ascii=False)}")
