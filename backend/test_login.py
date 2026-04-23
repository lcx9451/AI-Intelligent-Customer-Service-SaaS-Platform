import requests
r = requests.post('http://localhost:8000/api/v1/auth/login', json={'email': 'admin@example.com', 'password': 'admin123456'})
print(f"Status: {r.status_code}")
print(f"Response: {r.text}")
