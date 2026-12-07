#!/bin/bash
# Marketing Steward preflight tests. No real credentials, no live API calls.
# Starts the local mock server for the console APIs, DoH, and the Hetzner
# token test route, builds fixture configs in a temp dir, and asserts on
# preflight output lines and exit codes.
set -u
KIT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${TEST_PORT:-8796}"
LOG="/tmp/seo-steward-mock-pf-$$.log"
: > "$LOG"
PASS=0; FAIL=0
ok()   { PASS=$((PASS+1)); echo "PASS: $1"; }
bad()  { FAIL=$((FAIL+1)); echo "FAIL: $1"; }
check_contains() { # name, haystack, needle
  if printf '%s' "$2" | grep -qF -- "$3"; then ok "$1"; else bad "$1 (missing: $3)"; fi
}

python3 "$KIT/tests/mock_server.py" "$PORT" "$LOG" &
MOCK_PID=$!
trap 'kill $MOCK_PID 2>/dev/null' EXIT
for i in $(seq 1 30); do curl -s -o /dev/null "http://127.0.0.1:$PORT/webmasters/v3/sites" && break; sleep 0.2; done

MOCK="http://127.0.0.1:$PORT"
export GSC_API_BASE="$MOCK"
export BING_API_BASE="$MOCK/json"
export INDEXNOW_API_URL="$MOCK/indexnow"
export GSC_TOKEN_URL="$MOCK/token"
export PREFLIGHT_DOH_URL="$MOCK/dns-query"
export HCLOUD_API_BASE="$MOCK"
export CONSOLE_PY_NO_ENV_FILE=1

FIX="$(mktemp -d /tmp/seo-steward-preflight-XXXXXX)"
trap 'kill $MOCK_PID 2>/dev/null; rm -rf "$FIX"' EXIT

# Fixture repo: clean tree on branch main, with a local bare remote.
BARE="$FIX/remote.git"; git init -q --bare "$BARE"
REPO="$FIX/repo"; git init -q -b main "$REPO"
printf 'fixture\n' > "$REPO/file.txt"
git -C "$REPO" add file.txt
git -C "$REPO" -c user.email=test@example.com -c user.name=test commit -qm fixture
git -C "$REPO" remote add origin "$BARE"
git -C "$REPO" push -q origin main

# Fixture lease: approved query set plus approval tiers.
cat > "$FIX/lease.md" <<'EOF'
# Fixture lease
## Query set
- Status: APPROVED by the owner.
## Approval tiers
- Tier A auto, Tier B review queue, Tier C notify only, Tier D hard stop.
EOF

# Fixture signed noindex list.
cat > "$FIX/noindex.txt" <<'EOF'
/search
/sitemap
signed: Test Owner
EOF

write_config() { # outfile, query_status, expected_ip, waiver_line
  cat > "$1" <<EOF
base = $MOCK
property_dir = $FIX/property
lease_file = $FIX/lease.md
query_set_status = $2
noindex_file = $FIX/noindex.txt
host_type = hetzner
panel_host_type = hetzner
panel_domain = 127.0.0.1:$PORT
panel_app = fixture-app
server_expected = BaseHTTP
dns_expected_ip = $3
disk_free_gb = 42
host_token_envs = HCLOUD_TOKEN
repo_path = $REPO
branch_expected = main
$4
EOF
}

with_creds() {
  env GSC_ACCESS_TOKEN="fake-test-token" BING_WEBMASTER_API_KEY="fake-test-key" \
      INDEXNOW_KEY="fakeindexnowkey123" HCLOUD_TOKEN="fake-host-token" "$@"
}

PF="bash $KIT/check.sh preflight --base $MOCK"

# 1. All-pass fixture: exit 0, key items PASS, baseline written.
write_config "$FIX/good.conf" APPROVED 203.0.113.10 ""
OUT=$(with_creds $PF --config "$FIX/good.conf" 2>&1); RC=$?
[ $RC -eq 0 ] && ok "all-pass fixture exits 0" || bad "all-pass fixture exits 0 (got $RC)"
check_contains "all-pass gsc item passes" "$OUT" "PASS: gsc-credential"
check_contains "all-pass deploy target passes" "$OUT" "PASS: deploy-target"
check_contains "all-pass repo item passes" "$OUT" "PASS: repo-state"
check_contains "all-pass query set passes" "$OUT" "PASS: query-set"
check_contains "all-pass result line" "$OUT" "PREFLIGHT RESULT: PASS"
[ -f "$FIX/property/baseline-preflight.md" ] && ok "baseline file written" || bad "baseline file written"
[ -f "$FIX/property/ledger.tsv" ] && ok "reporting pack ledger created" || bad "reporting pack ledger created"
[ -f "$FIX/property/.memory.md" ] && ok "reporting pack memory created" || bad "reporting pack memory created"

# 2. No credentials: gsc item FAIL, exit 1.
write_config "$FIX/nocreds.conf" APPROVED 203.0.113.10 ""
OUT=$(env -i PATH="$PATH" HOME="$HOME" CONSOLE_PY_NO_ENV_FILE=1 \
  PREFLIGHT_DOH_URL="$MOCK/dns-query" HCLOUD_API_BASE="$MOCK" \
  GSC_API_BASE="$MOCK" BING_API_BASE="$MOCK/json" \
  bash "$KIT/check.sh" preflight --base "$MOCK" --config "$FIX/nocreds.conf" 2>&1); RC=$?
[ $RC -eq 1 ] && ok "no credentials exits 1" || bad "no credentials exits 1 (got $RC)"
check_contains "no credentials gsc item fails" "$OUT" "FAIL: gsc-credential"
check_contains "no credentials bing item fails" "$OUT" "FAIL: bing-credential"

# 3. PENDING query set: query-set item FAIL, exit 1.
write_config "$FIX/pending.conf" PENDING 203.0.113.10 ""
OUT=$(with_creds $PF --config "$FIX/pending.conf" 2>&1); RC=$?
[ $RC -eq 1 ] && ok "pending query set exits 1" || bad "pending query set exits 1 (got $RC)"
check_contains "pending query set item fails" "$OUT" "FAIL: query-set"

# 4. Deploy target mismatch: wrong expected IP, item FAIL, exit 1.
write_config "$FIX/mismatch.conf" APPROVED 198.51.100.99 ""
OUT=$(with_creds $PF --config "$FIX/mismatch.conf" 2>&1); RC=$?
[ $RC -eq 1 ] && ok "deploy target mismatch exits 1" || bad "deploy target mismatch exits 1 (got $RC)"
check_contains "deploy target mismatch item fails" "$OUT" "FAIL: deploy-target"

# 5. Waiver converts the one FAIL to WAIVED: exit 0.
cat > "$FIX/waiver.txt" <<'EOF'
waive: query-set
signed: Test Owner
EOF
write_config "$FIX/waived.conf" PENDING 203.0.113.10 "waiver_file = $FIX/waiver.txt"
OUT=$(with_creds $PF --config "$FIX/waived.conf" 2>&1); RC=$?
[ $RC -eq 0 ] && ok "waived fixture exits 0" || bad "waived fixture exits 0 (got $RC)"
check_contains "waiver turns query set to WAIVED" "$OUT" "WAIVED: query-set"
check_contains "waiver line names the signer" "$OUT" "signed by Test Owner"

# 6. Missing config: exit 2, cannot run.
OUT=$(bash "$KIT/check.sh" preflight --base "$MOCK" --config "$FIX/nope.conf" 2>&1); RC=$?
[ $RC -eq 2 ] && ok "missing config exits 2" || bad "missing config exits 2 (got $RC)"

# 7. --dry-run-deploy prints the owner tap note and runs no deploy.
write_config "$FIX/good.conf" APPROVED 203.0.113.10 ""
OUT=$(with_creds $PF --config "$FIX/good.conf" --dry-run-deploy 2>&1); RC=$?
check_contains "dry-run-deploy note printed" "$OUT" "No deploy ran"

echo "RESULTS: $PASS pass, $FAIL fail"
[ $FAIL -eq 0 ]
