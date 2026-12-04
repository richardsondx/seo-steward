#!/bin/bash
# SEO Steward console wiring tests. No real credentials, no live API calls.
# Starts a local mock server, points console.py at it via the base env vars,
# and asserts on output and on the mock request log.
set -u
KIT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${TEST_PORT:-8795}"
LOG="/tmp/seo-steward-mock-$$.log"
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

export GSC_API_BASE="http://127.0.0.1:$PORT"
export BING_API_BASE="http://127.0.0.1:$PORT/json"
export INDEXNOW_API_URL="http://127.0.0.1:$PORT/indexnow"
export GSC_ACCESS_TOKEN="fake-test-token"
export BING_WEBMASTER_API_KEY="fake-test-key"
export INDEXNOW_KEY="fakeindexnowkey123"
export CONSOLE_PY_NO_ENV_FILE=1

C="python3 $KIT/console.py"

# 1. gsc query prints canned rows and marks the striking-distance row
OUT=$($C gsc query --days 28 --limit 25); RC=$?
[ $RC -eq 0 ] && ok "gsc query exits 0" || bad "gsc query exits 0 (got $RC)"
check_contains "gsc query prints canned query" "$OUT" "best time to visit santorini"
check_contains "gsc query marks striking distance" "$OUT" "striking distance"
LINE=$(printf '%s\n' "$OUT" | grep "best time to visit santorini")
check_contains "striking row carries the star" "$LINE" "*"

# 2. gsc sitemaps prints the canned count
OUT=$($C gsc sitemaps); RC=$?
[ $RC -eq 0 ] && ok "gsc sitemaps exits 0" || bad "gsc sitemaps exits 0 (got $RC)"
check_contains "gsc sitemaps prints 3212" "$OUT" "3212"

# 3. gsc sites and inspect against the mock
OUT=$($C gsc sites)
check_contains "gsc sites prints the property" "$OUT" "sc-domain:fledgetravel.com"
OUT=$($C gsc inspect https://fledgetravel.com/)
check_contains "gsc inspect prints coverage" "$OUT" "Submitted and indexed"

# 4. bing sites and feeds print canned values
OUT=$($C bing sites); RC=$?
[ $RC -eq 0 ] && ok "bing sites exits 0" || bad "bing sites exits 0 (got $RC)"
check_contains "bing sites prints the site" "$OUT" "https://fledgetravel.com/"
OUT=$($C bing feeds https://fledgetravel.com/); RC=$?
[ $RC -eq 0 ] && ok "bing feeds exits 0" || bad "bing feeds exits 0 (got $RC)"
check_contains "bing feeds prints 3212" "$OUT" "3212"
OUT=$($C bing query-stats https://fledgetravel.com/)
check_contains "bing query-stats prints canned query" "$OUT" "best time to visit santorini"

# 5. doctor with credentials present passes on mock reads
OUT=$($C doctor); RC=$?
[ $RC -eq 0 ] && ok "doctor with mock credentials exits 0" || bad "doctor with mock credentials exits 0 (got $RC)"
check_contains "doctor reports GSC live read pass" "$OUT" "Google Search Console: live read PASS"
check_contains "doctor reports Bing live read pass" "$OUT" "Bing Webmaster: live read PASS"

# 6. write guards: no --yes means exit 3 and no request in the mock log
BEFORE=$(wc -l < "$LOG")
$C gsc submit-sitemap >/dev/null; RC=$?
[ $RC -eq 3 ] && ok "gsc submit-sitemap without --yes exits 3" || bad "gsc submit-sitemap without --yes exits 3 (got $RC)"
$C bing submit-feed https://fledgetravel.com/ >/dev/null; RC=$?
[ $RC -eq 3 ] && ok "bing submit-feed without --yes exits 3" || bad "bing submit-feed without --yes exits 3 (got $RC)"
$C bing submit-url https://fledgetravel.com/ https://fledgetravel.com/canada >/dev/null; RC=$?
[ $RC -eq 3 ] && ok "bing submit-url without --yes exits 3" || bad "bing submit-url without --yes exits 3 (got $RC)"
$C indexnow https://fledgetravel.com/canada >/dev/null; RC=$?
[ $RC -eq 3 ] && ok "indexnow without --yes exits 3" || bad "indexnow without --yes exits 3 (got $RC)"
AFTER=$(wc -l < "$LOG")
[ "$BEFORE" = "$AFTER" ] && ok "guarded writes made no request" || bad "guarded writes made no request (log grew $BEFORE to $AFTER)"

# 7. writes with --yes do reach the mock
$C gsc submit-sitemap --yes >/dev/null; RC=$?
[ $RC -eq 0 ] && ok "gsc submit-sitemap --yes exits 0" || bad "gsc submit-sitemap --yes exits 0 (got $RC)"
grep -q "PUT .*sitemaps" "$LOG" && ok "mock saw the sitemap PUT" || bad "mock saw the sitemap PUT"
$C bing submit-feed https://fledgetravel.com/ --yes >/dev/null; RC=$?
[ $RC -eq 0 ] && ok "bing submit-feed --yes exits 0" || bad "bing submit-feed --yes exits 0 (got $RC)"
grep -q "SubmitFeed" "$LOG" && ok "mock saw SubmitFeed" || bad "mock saw SubmitFeed"
$C indexnow https://fledgetravel.com/canada --yes >/dev/null; RC=$?
[ $RC -eq 0 ] && ok "indexnow --yes exits 0" || bad "indexnow --yes exits 0 (got $RC)"
grep -q "POST /indexnow" "$LOG" && ok "mock saw the IndexNow POST" || bad "mock saw the IndexNow POST"

kill $MOCK_PID 2>/dev/null; trap - EXIT

# 8. doctor with no credentials: both missing, non-zero exit, no live call
OUT=$(env -i PATH="$PATH" HOME="$HOME" CONSOLE_PY_NO_ENV_FILE=1 python3 "$KIT/console.py" doctor); RC=$?
[ $RC -ne 0 ] && ok "doctor with no credentials exits non-zero" || bad "doctor with no credentials exits non-zero (got 0)"
check_contains "doctor names the Google env vars" "$OUT" "GSC_ACCESS_TOKEN"
check_contains "doctor names the Bing env var" "$OUT" "BING_WEBMASTER_API_KEY"
echo "--- doctor, no credentials, verbatim ---"
printf '%s\n' "$OUT"
echo "--- end doctor output ---"

# 9. check.sh rank with no credentials: honest exit 2, names the env vars
OUT=$(env -i PATH="$PATH" HOME="$HOME" CONSOLE_PY_NO_ENV_FILE=1 bash "$KIT/check.sh" rank 2>&1); RC=$?
[ $RC -eq 2 ] && ok "check.sh rank with no credentials exits 2" || bad "check.sh rank with no credentials exits 2 (got $RC)"
check_contains "check.sh rank names the env vars" "$OUT" "BING_WEBMASTER_API_KEY"

echo "RESULTS: $PASS pass, $FAIL fail"
[ $FAIL -eq 0 ]
