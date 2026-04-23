import requests

r = requests.get('http://localhost:8000/health')
print(r.status_code, r.text)
