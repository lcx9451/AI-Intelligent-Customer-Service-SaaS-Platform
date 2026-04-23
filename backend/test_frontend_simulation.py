import requests
import json

# Simulate frontend request EXACTLY as axios does it
session = requests.Session()

# Step 1: Login
r1 = session.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
})
print(f"Login Status: {r1.status_code}")
login_json = r1.json()

# This is how frontend extracts token
# const data = response.data  // axios wraps the response
# apiRes = data  // response.data is the actual JSON from server
# token = apiRes.data.access_token

token = login_json['data']['access_token']
print(f"Token obtained: {token[:30]}...")

# Step 2: Chat request (exactly like frontend does)
# sendChatMessage posts to /chat with the data object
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

print(f"\nChat Status: {r2.status_code}")
chat_json = r2.json()
print(f"Chat Response code: {chat_json.get('code')}")
print(f"Chat Response message: {chat_json.get('message')}")

# Frontend accesses: response.data.data
# In Python requests: chat_json['data']
if 'data' in chat_json and chat_json['data']:
    data = chat_json['data']
    print(f"\n=== SUCCESS ===")
    print(f"Session ID: {data.get('session_id')}")
    print(f"Reply: {data.get('reply')}")
    print(f"Model: {data.get('model_used')}")
    print(f"Intent: {data.get('intent')}")
    print(f"Confidence: {data.get('confidence')}")
else:
    print(f"\n=== ERROR: No data ===")
    print(f"Full response: {json.dumps(chat_json, indent=2)[:300]}")
