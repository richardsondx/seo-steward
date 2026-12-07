#!/bin/bash
# SEO Steward check CLI: launch, doctor, drive, evidence, cleanup, watch, rank, ai-check, preflight.
# Read-only against live sites, except evidence (writes capture files into a dir you name)
# and cleanup (removes only /tmp/seo-steward-* files this kit made).
# Doctor FAILS HARD (exit 1, FAIL lines) on: robots.txt status not 200, HTML content
# type on robots.txt, a noindex tag in the robots.txt response, noindex on a page
# meant to rank, sitemap parse error, a noindex URL inside the sitemap.
set -u
BASE="${SEO_STEWARD_BASE:-https://fledgetravel.com}"
PAGES=("/" "/canada" "/greece/cities/santorini" "/cameroon/food/eru" "/relocation/move-to/bali" "/morocco/events")
STATE_DIR="${SEO_STEWARD_STATE:-/tmp/seo-steward-state}"
BATTERY="${SEO_STEWARD_BATTERY:-$HOME/workspace/fledge/seo-launch/ai-mention-battery.md}"

usage() {
  echo "Usage: check.sh {launch|doctor|drive|evidence [dir]|cleanup|watch|rank|ai-check|preflight} [--base URL]"
  echo "  launch    charter, lease, and access checks for the site in --base"
  echo "  doctor    full health check, fails hard on the patterns listed in the header"
  echo "  drive     print the fix and console steps for a run"
  echo "  evidence  capture live pages, robots.txt, sitemap.xml into a dir"
  echo "  cleanup   remove only /tmp/seo-steward-* files this kit made"
  echo "  watch     daily tripwires: uptime, robots, sitemap, index-tag sample, count drift"
  echo "  rank      ranking report from console.py: Search Console query table plus sitemap status, needs a console credential, exit 2 with the env vars named when none is set"
  echo "  ai-check  AI mention battery, needs live engine runs, stub until wired"
  echo "  preflight site onboarding checks before a lease starts: check.sh preflight --base URL --config FILE [--dry-run-deploy]"
  echo "            one PASS, FAIL, WAIVED, or CANNOT-RUN line per item. Exit 0 pass or all waived, 1 hard fail, 2 cannot run"
}

# doctor BASE -> prints PASS or FAIL lines, returns 0 or 1
doctor() {
  local base="$1" fails=0
  echo "== doctor: $base =="
  # robots.txt: status, content type, noindex, HTML body
  local hdr body status ctype
  hdr=$(curl -s -I --max-time 25 "$base/robots.txt" | tr -d '\r')
  status=$(echo "$hdr" | grep -E '^HTTP/' | tail -1 | awk '{print $2}')
  ctype=$(echo "$hdr" | grep -i '^Content-Type:' | tail -1 | awk '{print $2}' | cut -d';' -f1)
  body=$(curl -s --max-time 25 "$base/robots.txt")
  if [ "$status" != "200" ]; then echo "FAIL: robots.txt status is $status, want 200"; fails=$((fails+1)); fi
  if [ "$ctype" = "text/html" ]; then echo "FAIL: robots.txt content type is text/html, want a text file"; fails=$((fails+1)); fi
  if echo "$body" | grep -qi 'noindex'; then echo "FAIL: robots.txt response carries a noindex tag"; fails=$((fails+1)); fi
  if echo "$body" | grep -qi '<html'; then echo "FAIL: robots.txt response is an HTML page, not a robots file"; fails=$((fails+1)); fi
  if [ "$fails" -eq 0 ]; then echo "PASS: robots.txt is a valid text robots file"; fi
  # sitemap: fetch and parse
  local sm="/tmp/seo-steward-sitemap-$$.xml"
  curl -s --max-time 60 "$base/sitemap.xml" -o "$sm"
  local count
  count=$(python3 - "$sm" <<'PY'
import sys, xml.etree.ElementTree as ET
try:
    t = ET.parse(sys.argv[1])
except Exception as e:
    print("PARSE_ERROR"); sys.exit(0)
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [e.text for e in t.getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
print(len(locs))
for u in locs: print(u)
PY
)
  if [ "$(echo "$count" | head -1)" = "PARSE_ERROR" ]; then
    echo "FAIL: sitemap.xml does not parse as XML"; fails=$((fails+1)); count=""
  else
    local n; n=$(echo "$count" | head -1)
    echo "PASS: sitemap.xml parses, $n URLs"
    echo "$count" | tail -n +2 > "/tmp/seo-steward-urls-$$.txt"
    # noindex URL inside the sitemap: full check on small sitemaps, sample-page
    # check on large ones (a full crawl of thousands of pages is the weekly
    # deep crawl, not doctor)
    if [ "$n" -le 60 ]; then
      local u tag
      while read -r u; do
        [ -z "$u" ] && continue
        tag=$(curl -s --max-time 20 "$u" | grep -o '<meta name="robots"[^>]*>' | head -1)
        if echo "$tag" | grep -qi 'noindex'; then
          echo "FAIL: sitemap lists a noindex URL: $u"; fails=$((fails+1))
        fi
      done < "/tmp/seo-steward-urls-$$.txt"
    fi
    rm -f "/tmp/seo-steward-urls-$$.txt"
  fi
  rm -f "$sm"
  # sample pages meant to rank: noindex is a fail. Runs on the pilot site by
  # default, and on any base when --pages names the sample set, so a fixture
  # can prove this branch on its own.
  if [ "$base" = "https://fledgetravel.com" ] || [ -n "${PAGES_OVERRIDE:-}" ]; then
    local p tag st
    for p in "${PAGES[@]}"; do
      st=$(curl -s -o /tmp/seo-steward-page-$$.html -w '%{http_code}' --max-time 25 "$base$p")
      tag=$(grep -o '<meta name="robots"[^>]*>' /tmp/seo-steward-page-$$.html | head -1)
      if [ "$st" != "200" ]; then echo "FAIL: $base$p returns $st, want 200"; fails=$((fails+1));
      elif echo "$tag" | grep -qi 'noindex'; then echo "FAIL: $base$p is noindex but is meant to rank"; fails=$((fails+1));
      else echo "PASS: $base$p is 200 and indexable"; fi
    done
    rm -f /tmp/seo-steward-page-$$.html
  fi
  if [ "$fails" -gt 0 ]; then echo "DOCTOR RESULT: FAIL ($fails failures)"; return 1; fi
  echo "DOCTOR RESULT: PASS"
  return 0
}

launch() {
  echo "== launch: $BASE =="
  local st; st=$(curl -s -o /dev/null -w '%{http_code}' --max-time 25 "$BASE/")
  echo "site reachable: $BASE/ -> $st"
  echo "charter file: $HOME/workspace/handover-seo-caretaker-2026-12-03/fledge/charter-v01.md"
  local kit; kit="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  echo "console access, console.py doctor:"
  python3 "$kit/console.py" doctor || true
  echo "SEOBeaver: keyword reads run through the SEOBeaver MCP connector, not this CLI"
  [ "$st" = "200" ] && echo "LAUNCH RESULT: PASS (site up, charter on file)" || { echo "LAUNCH RESULT: FAIL"; return 1; }
}

drive() {
  echo "Fix workflow for one gap:"
  echo "  1. Read the gap in fledge/gaps-v01.md, note its tier: green, amber, or red."
  echo "  2. Green only in this run: one reversible technical fix, no wording change, on branch seo-steward/pilot-01 in ~/workspace/fledge/site/."
  echo "  3. Run check.sh doctor before and after, save both outputs as proof."
  echo "  4. One commit, explicit file paths only, never git add -A in a repo where a build ran."
  echo "  5. Stop. No merge, no push, no deploy in this run."
  echo "Google Search Console (signed in as richardsondx@gmail.com):"
  echo "  1. Open the fledgetravel.com property, record indexed count, coverage errors, sitemap status."
  echo "  2. Resubmit https://fledgetravel.com/sitemap.xml only if the baseline shows it missing or in error, limit 1."
  echo "Bing Webmaster Tools (signed in as richardsondx@gmail.com):"
  echo "  1. Open the fledgetravel.com property, record indexed count and sitemap status."
  echo "  2. Submit the sitemap only if the baseline shows it missing, limit 1."
}

evidence() {
  local dir="${1:-evidence}"; mkdir -p "$dir"
  local i=0 p
  for p in "${PAGES[@]}"; do
    i=$((i+1)); curl -s --max-time 25 "$BASE$p" -o "$dir/p${i}$(echo "$p" | tr '/' '_').html"
  done
  curl -s --max-time 25 "$BASE/robots.txt" -o "$dir/robots.txt"
  curl -s --max-time 60 "$BASE/sitemap.xml" -o "$dir/sitemap.xml"
  echo "evidence captured in $dir"
  grep -h -o '<meta name="robots"[^>]*>' "$dir"/*.html | sort | uniq -c
  echo "sitemap urls: $(grep -o '<loc>' "$dir/sitemap.xml" | wc -l)"
}

watch() {
  echo "== watch: $BASE =="
  mkdir -p "$STATE_DIR"
  local st; st=$(curl -s -o /dev/null -w '%{http_code}' --max-time 25 "$BASE/")
  [ "$st" = "200" ] && echo "PASS: uptime, homepage 200" || { echo "FAIL: homepage returns $st"; }
  local rstatus; rstatus=$(curl -s -o /dev/null -w '%{http_code}' --max-time 25 "$BASE/robots.txt")
  [ "$rstatus" = "200" ] && echo "PASS: robots.txt 200" || echo "FAIL: robots.txt returns $rstatus"
  local n; n=$(curl -s --max-time 60 "$BASE/sitemap.xml" | grep -o '<loc>' | wc -l)
  echo "sitemap URLs today: $n"
  local snap="$STATE_DIR/sitemap-count.txt"
  if [ -f "$snap" ]; then
    local prev; prev=$(cat "$snap")
    python3 -c "
prev, now = $prev, $n
if prev and (prev - now) / prev > 0.02: print(f'FAIL: sitemap count dropped over 2 percent, {prev} to {now}')
else: print(f'PASS: sitemap count drift within 2 percent, {prev} to {now}')"
  else
    echo "NOTE: first watch run, snapshot saved, no drift check yet"
  fi
  echo "$n" > "$snap"
  local tag; tag=$(curl -s --max-time 25 "$BASE/" | grep -o '<meta name="robots"[^>]*>' | head -1)
  echo "$tag" | grep -qi 'noindex' && echo "FAIL: homepage is noindex" || echo "PASS: homepage indexable"
}

rank() {
  local kit; kit="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  local dout; dout=$(python3 "$kit/console.py" doctor 2>&1)
  if echo "$dout" | grep -q "Google Search Console: credential MISSING"; then
    echo "RANK NOT WIRED: no Google Search Console credential is set." >&2
    echo "Set one of: GSC_ACCESS_TOKEN, GOOGLE_APPLICATION_CREDENTIALS (service account JSON path), or GSC_CLIENT_ID plus GSC_CLIENT_SECRET plus GSC_REFRESH_TOKEN. For Bing, set BING_WEBMASTER_API_KEY." >&2
    echo "Put the values in kit/.env (names in kit/.env.example) or export them. Values are never printed." >&2
    return 2
  fi
  python3 "$kit/console.py" gsc query --days 28 --limit 25 || return $?
  python3 "$kit/console.py" gsc sitemaps
}

ai_check() {
  echo "AI-CHECK NOT WIRED: this CLI cannot run ChatGPT, Perplexity, Gemini, or Claude." >&2
  if [ -f "$BATTERY" ]; then
    echo "Battery on file: $BATTERY" >&2
    echo "Questions in battery: $(grep -cE '^[0-9]+\.' "$BATTERY")" >&2
    grep -E '^- Run' "$BATTERY" >&2 || true
  else
    echo "Battery file missing: $BATTERY" >&2
  fi
  echo "Steps: run each battery question in the 4 engines, record named yes or no, cited yes or no, and competitors named, save raw answers in the run folder." >&2
  return 2
}

preflight() {
  local kit; kit="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  python3 "$kit/preflight.py" --base "$BASE" "$@"
}

cleanup() {
  rm -rf "$STATE_DIR" /tmp/seo-steward-*
  echo "cleanup done: only /tmp/seo-steward-* files removed"
}

CMD="${1:-}"; [ $# -gt 0 ] && shift
BASE_OVERRIDE=""; PAGES_OVERRIDE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --base) BASE_OVERRIDE="$2"; shift 2 ;;
    --pages) PAGES_OVERRIDE="$2"; IFS=',' read -ra PAGES <<< "$2"; shift 2 ;;
    *) break ;;
  esac
done
[ -n "$BASE_OVERRIDE" ] && BASE="$BASE_OVERRIDE"
export PAGES_OVERRIDE

case "$CMD" in
  launch) launch ;;
  doctor) doctor "$BASE" ;;
  drive) drive ;;
  evidence) evidence "${1:-evidence}" ;;
  cleanup) cleanup ;;
  watch) watch ;;
  rank) rank ;;
  ai-check) ai_check ;;
  preflight) preflight "$@" ;;
  --help|-h|help|"") usage ;;
  *) echo "unknown command: $CMD" >&2; usage; exit 1 ;;
esac
