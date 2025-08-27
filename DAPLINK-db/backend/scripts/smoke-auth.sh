#!/usr/bin/env bash
set -euo pipefail

BACKEND="${BACKEND_URL:-http://localhost:3000}"
echo "[smoke] BACKEND = $BACKEND"

# Small helper to run a curl and capture status/body
run() {
  local method="$1"; shift
  local url="$1"; shift
  local data="${1:-}"
  local tmp_body
  tmp_body="$(mktemp)"
  if [[ -n "$data" ]]; then
    status=$(curl -sS -o "$tmp_body" -w '%{http_code}' -X "$method" "$url" \
      -H 'Content-Type: application/json' \
      -d "$data")
  else
    status=$(curl -sS -o "$tmp_body" -w '%{http_code}' -X "$method" "$url")
  fi
  echo "$status" "$tmp_body"
}

expect() {
  local want="$1"; shift
  local got="$1"; shift
  local label="$1"
  if [[ "$got" == "$want" ]]; then
    echo "PASS $label ($got)"
  else
    echo "FAIL $label (got=$got want=$want)"
    exit 1
  fi
}

echo "[smoke] 1) GET /healthz"
read -r st body <<<"$(run GET "$BACKEND/healthz")"
expect 200 "$st" "healthz"
cat "$body" && echo

echo "[smoke] 2) GET /auth/_alive"
read -r st body <<<"$(run GET "$BACKEND/auth/_alive")"
expect 200 "$st" "auth/_alive"
cat "$body" && echo

# Randomize email/username to avoid 409
suffix="$(date +%s)"
email="ivy_smoke_${suffix}@example.com"
username="ivy_smoke_${suffix}"

echo "[smoke] 3) POST /auth/register"
payload_reg=$(jq -nc \
  --arg u "$username" \
  --arg e "$email" \
  '{"username":$u,"email":$e,"password":"123456","organization":{"name":"DAPLINK","company_size":"1-10"}}')
read -r st body <<<"$(run POST "$BACKEND/auth/register" "$payload_reg")"
expect 201 "$st" "auth/register (201 Created)"
cat "$body" && echo

echo "[smoke] 4) POST /auth/login"
payload_login=$(jq -nc --arg e "$email" '{"identifier":$e,"password":"123456"}')
read -r st body <<<"$(run POST "$BACKEND/auth/login" "$payload_login")"
expect 200 "$st" "auth/login (200 OK)"
cat "$body" && echo

echo "[smoke] ✅ All checks passed."

echo ""
echo "[smoke] Manual test commands (for reference):"
echo "# Random suffix to avoid duplicates"
echo "suffix=\$(date +%s)"
echo ""
echo "# Test registration"
echo "curl -si -X POST http://localhost:3000/auth/register \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d \"{\\\"username\\\":\\\"u_\${suffix}\\\",\\\"email\\\":\\\"e_\${suffix}@example.com\\\",\\\"password\\\":\\\"123456\\\",\\\"organization\\\":{\\\"name\\\":\\\"DAPLINK\\\",\\\"company_size\\\":\\\"1-10\\\"}}\""
echo ""
echo "# Expected: HTTP/1.1 201 Created, body contains { user_id, organization_id }"
echo ""
echo "# Test login"
echo "curl -si -X POST http://localhost:3000/auth/login \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d \"{\\\"identifier\\\":\\\"e_\${suffix}@example.com\\\",\\\"password\\\":\\\"123456\\\"}\""
echo ""
echo "# Expected: HTTP/1.1 200 OK, returns user info"


