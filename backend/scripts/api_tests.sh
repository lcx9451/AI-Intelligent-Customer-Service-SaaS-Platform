#!/bin/bash
# AI Customer Service API - Curl Self-Test Scripts
# Usage: bash scripts/api_tests.sh

BASE_URL="http://localhost:8000/api/v1"
CT="Content-Type: application/json"

echo "=== AI Customer Service API Tests ==="

echo -e "\n[1] Health Check:"
curl -s http://localhost:8000/health | python3 -m json.tool

echo -e "\n[2] Login:"
RESP=$(curl -s -X POST "${BASE_URL}/auth/login" -H "$CT" -d '{"email":"admin@example.com","password":"admin123456"}')
echo "$RESP" | python3 -m json.tool
TOKEN=$(echo "$RESP" | python3 -c "import sys,json;print(json.load(sys.stdin).get('data',{}).get('access_token',''))" 2>/dev/null)
[ -z "$TOKEN" ] && echo "  WARN: Login failed. Set TOKEN manually." && exit 1
AUTH="Authorization: Bearer ${TOKEN}"

echo -e "\n[3] Get Current User:"
curl -s -H "$AUTH" "${BASE_URL}/auth/me" | python3 -m json.tool

echo -e "\n[4] Create Session:"
SESS=$(curl -s -X POST "${BASE_URL}/sessions" -H "$CT" -H "$AUTH" -d '{"customer_id":"cust_001","language":"de","channel":"whatsapp"}')
echo "$SESS" | python3 -m json.tool
SID=$(echo "$SESS" | python3 -c "import sys,json;print(json.load(sys.stdin).get('data',{}).get('id',''))" 2>/dev/null)

echo -e "\n[5] List Sessions:"
curl -s -H "$AUTH" "${BASE_URL}/sessions?page=1&limit=20" | python3 -m json.tool

echo -e "\n[6] Get Session Detail:"
[ -n "$SID" ] && curl -s -H "$AUTH" "${BASE_URL}/sessions/${SID}" | python3 -m json.tool

echo -e "\n[7] Update Session Status:"
[ -n "$SID" ] && curl -s -X PATCH "${BASE_URL}/sessions/${SID}/status" -H "$CT" -H "$AUTH" -d '{"status":"closed"}' | python3 -m json.tool

echo -e "\n[8] Create Ticket:"
TKT=$(curl -s -X POST "${BASE_URL}/tickets" -H "$CT" -H "$AUTH" -d '{"customer_id":"cust_001","title":"Order issue","description":"Not arrived","category":"logistics","priority":"p1"}')
echo "$TKT" | python3 -m json.tool
TID=$(echo "$TKT" | python3 -c "import sys,json;print(json.load(sys.stdin).get('data',{}).get('id',''))" 2>/dev/null)

echo -e "\n[9] List Tickets:"
curl -s -H "$AUTH" "${BASE_URL}/tickets?page=1&limit=20" | python3 -m json.tool

echo -e "\n[10] Get Ticket Detail:"
[ -n "$TID" ] && curl -s -H "$AUTH" "${BASE_URL}/tickets/${TID}" | python3 -m json.tool

echo -e "\n[11] Update Ticket:"
[ -n "$TID" ] && curl -s -X PATCH "${BASE_URL}/tickets/${TID}?status=in_progress" -H "$AUTH" | python3 -m json.tool

echo -e "\n[12] Logout:"
curl -s -X POST "${BASE_URL}/auth/logout" -H "$AUTH" | python3 -m json.tool

echo -e "\n=== All tests completed ==="
