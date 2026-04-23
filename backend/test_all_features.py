import requests
import json

print("=" * 50)
print("  AI 客服系统功能测试")
print("=" * 50)

# 1. 测试健康检查
print("\n[1/5] 测试后端健康检查...")
try:
    r = requests.get('http://localhost:8000/health', timeout=10)
    print(f"  ✅ 后端运行中 (状态: {r.status_code})")
except Exception as e:
    print(f"  ❌ 后端未运行: {e}")
    exit(1)

# 2. 测试登录
print("\n[2/5] 测试用户登录...")
r = requests.post('http://localhost:8000/api/v1/auth/login', json={
    'email': 'admin@example.com',
    'password': 'admin123'
}, timeout=10)
if r.status_code == 200:
    login_data = r.json()
    if login_data.get('code') == 0:
        token = login_data['data']['access_token']
        print(f"  ✅ 登录成功 (用户: admin@example.com)")
    else:
        print(f"  ❌ 登录失败: {login_data.get('message')}")
        exit(1)
else:
    print(f"  ❌ 登录请求失败 (状态: {r.status_code})")
    exit(1)

# 3. 测试 AI 对话 (增加超时到60秒)
print("\n[3/5] 测试 AI 对话...")
r = requests.post('http://localhost:8000/api/v1/chat', json={
    'content': '你好',
    'language': 'zh-CN',
    'channel': 'website'
}, headers={'Authorization': f'Bearer {token}'}, timeout=60)

if r.status_code == 200:
    chat_data = r.json()
    if chat_data.get('code') == 0 and chat_data.get('data'):
        data = chat_data['data']
        print(f"  ✅ AI 回复成功")
        print(f"     模型: {data.get('model_used')}")
        print(f"     意图: {data.get('intent')}")
        print(f"     置信度: {data.get('confidence')}%")
        print(f"     回复: {data.get('reply')[:60]}...")
    else:
        print(f"  ❌ 对话失败: {chat_data.get('message')}")
else:
    print(f"  ❌ 对话请求失败 (状态: {r.status_code})")

# 4. 测试不同意图识别
print("\n[4/5] 测试意图识别...")
test_cases = [
    ('我要退货', 'after_sales'),
    ('这东西太垃圾了', 'complaint'),
    ('有优惠活动吗', 'marketing'),
]
for msg, expected_intent in test_cases:
    r = requests.post('http://localhost:8000/api/v1/chat', json={
        'content': msg,
        'language': 'zh-CN',
        'channel': 'website'
    }, headers={'Authorization': f'Bearer {token}'}, timeout=60)
    
    if r.status_code == 200:
        data = r.json().get('data', {})
        intent = data.get('intent', '')
        status = '✅' if expected_intent in intent else '⚠️'
        print(f"  {status} '{msg}' → 识别为: {intent}")
    else:
        print(f"  ❌ '{msg}' → 请求失败")

# 5. 测试前端可访问性
print("\n[5/5] 测试前端可访问性...")
try:
    r = requests.get('http://localhost:5173', timeout=5)
    if r.status_code == 200:
        print(f"  ✅ 前端运行中 (http://localhost:5173)")
    else:
        print(f"  ⚠️ 前端返回状态: {r.status_code}")
except Exception:
    print(f"  ❌ 前端未运行")

print("\n" + "=" * 50)
print("  测试完成")
print("=" * 50)
