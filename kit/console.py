#!/usr/bin/env python3
"""SEO Steward console client: Google Search Console, Bing Webmaster, IndexNow.

Python 3 stdlib plus the openssl CLI only. No pip installs.

Credentials come from the environment, or from a .env file beside this script
(kit/.env, names only in kit/.env.example). Credential values are never printed.

Google auth routes:
  A: GSC_ACCESS_TOKEN, a ready access token, sent as Bearer.
  B: GOOGLE_APPLICATION_CREDENTIALS, a service account JSON. A JWT (RS256,
     signed with openssl) is exchanged at the OAuth token endpoint.
  C: GSC_CLIENT_ID, GSC_CLIENT_SECRET, GSC_REFRESH_TOKEN, exchanged at the
     same token endpoint.
Bing auth: BING_WEBMASTER_API_KEY as the apikey query param.
IndexNow: INDEXNOW_KEY, optional INDEXNOW_KEY_LOCATION.

API bases are overridable for tests: GSC_API_BASE, BING_API_BASE,
INDEXNOW_API_URL, GSC_TOKEN_URL.
"""
import base64
import datetime
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

KIT_DIR = os.path.dirname(os.path.abspath(__file__))
SITE = "https://fledgetravel.com"
GSC_PROPERTIES = ["sc-domain:fledgetravel.com", "https://fledgetravel.com/"]
SITEMAP_URL = "https://fledgetravel.com/sitemap.xml"

GSC_BASE = os.environ.get("GSC_API_BASE", "https://searchconsole.googleapis.com")
BING_BASE = os.environ.get(
    "BING_API_BASE", "https://ssl.bing.com/webmaster/api.svc/json"
)
TOKEN_URL = os.environ.get("GSC_TOKEN_URL", "https://oauth2.googleapis.com/token")
INDEXNOW_URL = os.environ.get("INDEXNOW_API_URL", "https://api.indexnow.org/indexnow")
READONLY_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
WRITE_SCOPE = "https://www.googleapis.com/auth/webmasters"


def load_env_file():
    if os.environ.get("CONSOLE_PY_NO_ENV_FILE"):
        return
    path = os.path.join(KIT_DIR, ".env")
    if not os.path.isfile(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            os.environ.setdefault(key, val)


load_env_file()


# ---------------------------------------------------------------- HTTP layer

class HttpError(Exception):
    def __init__(self, code, body):
        self.code = code
        self.body = body[:400] if body else ""
        super().__init__(f"HTTP {code}: {self.body}")


def http(method, url, headers=None, data=None, timeout=30):
    req = urllib.request.Request(url, data=data, method=method)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace") if e.fp else ""
        raise HttpError(e.code, raw)
    except urllib.error.URLError as e:
        raise HttpError(0, f"connection error: {e.reason}")


def http_json(method, url, headers=None, payload=None):
    data = None
    hdrs = dict(headers or {})
    if payload is not None:
        data = json.dumps(payload).encode()
        hdrs["Content-Type"] = "application/json"
    status, raw = http(method, url, headers=hdrs, data=data)
    if not raw.strip():
        return status, {}
    return status, json.loads(raw)


# ---------------------------------------------------------------- Google auth

def google_route():
    """Return (route_name, env_var_names) or (None, [...]) if no credential."""
    if os.environ.get("GSC_ACCESS_TOKEN"):
        return "route A", ["GSC_ACCESS_TOKEN"]
    if os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
        return "route B", ["GOOGLE_APPLICATION_CREDENTIALS"]
    if (
        os.environ.get("GSC_CLIENT_ID")
        and os.environ.get("GSC_CLIENT_SECRET")
        and os.environ.get("GSC_REFRESH_TOKEN")
    ):
        return "route C", ["GSC_CLIENT_ID", "GSC_CLIENT_SECRET", "GSC_REFRESH_TOKEN"]
    return None, [
        "GSC_ACCESS_TOKEN",
        "GOOGLE_APPLICATION_CREDENTIALS",
        "GSC_CLIENT_ID+GSC_CLIENT_SECRET+GSC_REFRESH_TOKEN",
    ]


def b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def service_account_token(sa_path, scope):
    cache_key = hashlib.sha256(f"{sa_path}|{scope}".encode()).hexdigest()[:16]
    cache_file = os.path.join(tempfile.gettempdir(), f"seo-steward-gsc-{cache_key}.json")
    if os.path.isfile(cache_file):
        try:
            with open(cache_file) as f:
                cached = json.load(f)
            if cached.get("expires_at", 0) > datetime.datetime.now().timestamp() + 60:
                return cached["access_token"]
        except Exception:
            pass
    with open(sa_path) as f:
        sa = json.load(f)
    now = int(datetime.datetime.now().timestamp())
    header = {"alg": "RS256", "typ": "JWT"}
    claims = {
        "iss": sa["client_email"],
        "scope": scope,
        "aud": TOKEN_URL,
        "iat": now,
        "exp": now + 3600,
    }
    unsigned = (
        b64url(json.dumps(header).encode()) + "." + b64url(json.dumps(claims).encode())
    )
    with tempfile.TemporaryDirectory() as td:
        key_path = os.path.join(td, "key.pem")
        msg_path = os.path.join(td, "msg.txt")
        sig_path = os.path.join(td, "sig.bin")
        with open(key_path, "w") as f:
            f.write(sa["private_key"])
        os.chmod(key_path, 0o600)
        with open(msg_path, "wb") as f:
            f.write(unsigned.encode())
        subprocess.run(
            ["openssl", "dgst", "-sha256", "-sign", key_path, "-out", sig_path, msg_path],
            check=True, capture_output=True,
        )
        with open(sig_path, "rb") as f:
            signature = f.read()
    jwt_token = unsigned + "." + b64url(signature)
    body = urllib.parse.urlencode(
        {
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": jwt_token,
        }
    ).encode()
    _, raw = http(
        "POST", TOKEN_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"}, data=body,
    )
    token = json.loads(raw)
    with open(cache_file, "w") as f:
        json.dump(
            {
                "access_token": token["access_token"],
                "expires_at": now + int(token.get("expires_in", 3600)),
            },
            f,
        )
    return token["access_token"]


def refresh_token_exchange(scope):
    body = urllib.parse.urlencode(
        {
            "client_id": os.environ["GSC_CLIENT_ID"],
            "client_secret": os.environ["GSC_CLIENT_SECRET"],
            "refresh_token": os.environ["GSC_REFRESH_TOKEN"],
            "grant_type": "refresh_token",
            "scope": scope,
        }
    ).encode()
    _, raw = http(
        "POST", TOKEN_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"}, data=body,
    )
    return json.loads(raw)["access_token"]


def google_token(write=False):
    route, _ = google_route()
    if route is None:
        return None
    if route == "route A":
        return os.environ["GSC_ACCESS_TOKEN"]
    scope = WRITE_SCOPE if write else READONLY_SCOPE
    if route == "route B":
        return service_account_token(os.environ["GOOGLE_APPLICATION_CREDENTIALS"], scope)
    return refresh_token_exchange(scope)


def gsc_headers(write=False):
    token = google_token(write=write)
    if token is None:
        return None
    return {"Authorization": f"Bearer {token}"}


def require_google():
    route, names = google_route()
    if route is None:
        print(
            "Google Search Console: no credential. Set one of: "
            + ", ".join(names),
            file=sys.stderr,
        )
        sys.exit(2)
    return route


# ---------------------------------------------------------------- GSC calls

def gsc_sites(headers):
    _, data = http_json("GET", f"{GSC_BASE}/webmasters/v3/sites", headers=headers)
    return data.get("siteEntry", data.get("entries", []))


def gsc_call_with_fallback(fn):
    """Try the domain property first, then the URL-prefix property."""
    last = None
    for prop in GSC_PROPERTIES:
        try:
            return prop, fn(prop)
        except HttpError as e:
            last = e
            if e.code not in (400, 403, 404):
                raise
    raise last


def cmd_gsc_sites(_args):
    require_google()
    entries = gsc_sites(gsc_headers())
    if not entries:
        print("No properties visible to this credential.")
        return 0
    for e in entries:
        print(f"{e.get('siteUrl', '?')}\t{e.get('permissionLevel', '?')}")
    return 0


def cmd_gsc_query(args):
    require_google()
    days = int(opt(args, "--days", "28"))
    limit = int(opt(args, "--limit", "25"))
    end = datetime.date.today()
    start = end - datetime.timedelta(days=days)
    payload = {
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "dimensions": ["query", "page"],
        "rowLimit": limit,
        "orderBy": [{"field": "impressions", "sortOrder": "DESCENDING"}],
    }

    def run(prop):
        enc = urllib.parse.quote(prop, safe="")
        _, data = http_json(
            "POST",
            f"{GSC_BASE}/webmasters/v3/sites/{enc}/searchAnalytics/query",
            headers=gsc_headers(), payload=payload,
        )
        return data

    prop, data = gsc_call_with_fallback(run)
    rows = sorted(
        data.get("rows", []), key=lambda r: r.get("impressions", 0), reverse=True
    )
    print(f"Search Analytics, property {prop}, {start} to {end}")
    print(f"{'query':40} {'clicks':>7} {'impr':>8} {'CTR':>7} {'pos':>6}  page")
    marked = False
    for r in rows:
        keys = r.get("keys", ["", ""])
        query, page = (keys + ["", ""])[:2]
        pos = float(r.get("position", 0))
        star = ""
        if 4 <= pos <= 20:
            star = " *"
            marked = True
        ctr = float(r.get("ctr", 0)) * 100
        print(
            f"{query[:40]:40} {int(r.get('clicks', 0)):>7} "
            f"{int(r.get('impressions', 0)):>8} {ctr:>6.2f}% {pos:>6.1f}  {page}{star}"
        )
    if marked:
        print("* striking distance: position 4 to 20")
    if not rows:
        print("No rows returned for this period.")
    return 0


def cmd_gsc_sitemaps(_args):
    require_google()

    def run(prop):
        enc = urllib.parse.quote(prop, safe="")
        _, data = http_json(
            "GET", f"{GSC_BASE}/webmasters/v3/sites/{enc}/sitemaps",
            headers=gsc_headers(),
        )
        return data

    prop, data = gsc_call_with_fallback(run)
    print(f"Sitemaps, property {prop}")
    entries = data.get("sitemap", [])
    if not entries:
        print("No sitemaps listed.")
    for s in entries:
        submitted = sum(
            int(c.get("submitted", 0)) for c in s.get("contents", [])
        )
        indexed = sum(int(c.get("indexed", 0)) for c in s.get("contents", []))
        print(
            f"{s.get('path', '?')}  errors={s.get('errors', 0)} "
            f"warnings={s.get('warnings', 0)} discovered(submitted)={submitted} "
            f"indexed={indexed} lastSubmitted={s.get('lastSubmitted', '?')} "
            f"pending={s.get('isPending', False)}"
        )
    return 0


def cmd_gsc_submit_sitemap(args):
    if "--yes" not in args:
        print(
            f"WOULD DO: PUT submit {SITEMAP_URL} to property "
            f"{GSC_PROPERTIES[0]} (fallback {GSC_PROPERTIES[1]}). "
            "No request made. Re-run with --yes to do it."
        )
        return 3
    require_google()

    def run(prop):
        enc = urllib.parse.quote(prop, safe="")
        feed = urllib.parse.quote(SITEMAP_URL, safe="")
        http(
            "PUT",
            f"{GSC_BASE}/webmasters/v3/sites/{enc}/sitemaps/{feed}",
            headers=gsc_headers(write=True),
        )
        return True

    prop, _ = gsc_call_with_fallback(run)
    print(f"Submitted {SITEMAP_URL} to {prop}")
    return 0


def cmd_gsc_inspect(args):
    urls = [a for a in args if not a.startswith("--")]
    if not urls:
        print("Usage: console.py gsc inspect <url>", file=sys.stderr)
        return 2
    url = urls[0]
    require_google()

    def run(prop):
        _, data = http_json(
            "POST", f"{GSC_BASE}/v1/urlInspection/index:inspect",
            headers=gsc_headers(),
            payload={
                "inspectionUrl": url,
                "siteUrl": prop,
                "languageCode": "en-US",
            },
        )
        return data

    prop, data = gsc_call_with_fallback(run)
    result = data.get("inspectionResult", {})
    idx = result.get("indexStatusResult", {})
    print(f"URL Inspection, property {prop}, url {url}")
    for label, key in [
        ("verdict", "verdict"),
        ("coverage", "coverageState"),
        ("robots", "robotsTxtState"),
        ("indexing", "indexingState"),
        ("google canonical", "googleCanonical"),
        ("user canonical", "userCanonical"),
        ("crawled as", "crawledAs"),
        ("last crawl", "lastCrawlTime"),
    ]:
        if key in idx:
            print(f"{label}: {idx[key]}")
    if not idx:
        print(json.dumps(result, indent=2)[:800])
    return 0


# ---------------------------------------------------------------- Bing calls

def require_bing():
    if not os.environ.get("BING_WEBMASTER_API_KEY"):
        print(
            "Bing Webmaster: no credential. Set BING_WEBMASTER_API_KEY.",
            file=sys.stderr,
        )
        sys.exit(2)
    return os.environ["BING_WEBMASTER_API_KEY"]


def bing_call(method, params=None, key=None):
    key = key or require_bing()
    qs = {"apikey": key}
    qs.update(params or {})
    url = f"{BING_BASE}/{method}?" + urllib.parse.urlencode(qs)
    _, data = http_json("GET", url)
    return data.get("d", data)


def cmd_bing_sites(_args):
    key = require_bing()
    sites = bing_call("GetSiteList", key=key)
    if isinstance(sites, dict):
        sites = [sites]
    for s in sites or []:
        print(f"{s.get('Url', '?')}\t{s.get('Name', '')}")
    if not sites:
        print("No sites visible to this API key.")
    return 0


def feed_url_for(site):
    return site.rstrip("/") + "/sitemap.xml"


def cmd_bing_feeds(args):
    site = positional(args, 0)
    if not site:
        print("Usage: console.py bing feeds <siteUrl>", file=sys.stderr)
        return 2
    key = require_bing()
    data = bing_call(
        "GetFeedDetails", {"siteUrl": site, "feedUrl": feed_url_for(site)}, key=key
    )
    if isinstance(data, list):
        data = data[0] if data else {}
    for label, k in [
        ("feed", "Url"), ("type", "Type"), ("status", "Status"),
        ("urls discovered", "UrlCount"), ("submitted", "Submitted"),
        ("last crawled", "LastCrawled"),
    ]:
        if k in data:
            print(f"{label}: {data[k]}")
    if not data:
        print("No feed details returned.")
    return 0


def cmd_bing_submit_feed(args):
    site = positional(args, 0)
    if "--yes" not in args:
        print(
            f"WOULD DO: SubmitFeed for {feed_url_for(site) if site else '?'} "
            f"on {site or '?'}. No request made. Re-run with --yes to do it."
        )
        return 3
    if not site:
        print("Usage: console.py bing submit-feed <siteUrl> --yes", file=sys.stderr)
        return 2
    key = require_bing()
    bing_call(
        "SubmitFeed", {"siteUrl": site, "feedUrl": feed_url_for(site)}, key=key
    )
    print(f"Submitted feed {feed_url_for(site)} for {site}")
    return 0


def cmd_bing_query_stats(args):
    site = positional(args, 0)
    if not site:
        print("Usage: console.py bing query-stats <siteUrl>", file=sys.stderr)
        return 2
    key = require_bing()
    rows = bing_call("GetQueryStats", {"siteUrl": site}, key=key)
    if isinstance(rows, dict):
        rows = [rows]
    print(f"{'query':40} {'clicks':>7} {'impr':>8} {'avg pos':>8}")
    for r in (rows or [])[:25]:
        print(
            f"{str(r.get('Query', ''))[:40]:40} {int(r.get('Clicks', 0)):>7} "
            f"{int(r.get('Impressions', 0)):>8} "
            f"{float(r.get('AvgImpressionPosition', 0)):>8.1f}"
        )
    if not rows:
        print("No query stats returned.")
    return 0


def cmd_bing_submit_url(args):
    site = positional(args, 0)
    url = positional(args, 1)
    if "--yes" not in args:
        print(
            f"WOULD DO: SubmitUrl {url or '?'} on {site or '?'}. "
            "No request made. Re-run with --yes to do it."
        )
        return 3
    if not site or not url:
        print(
            "Usage: console.py bing submit-url <siteUrl> <url> --yes",
            file=sys.stderr,
        )
        return 2
    key = require_bing()
    bing_call("SubmitUrl", {"siteUrl": site, "url": url}, key=key)
    print(f"Submitted URL {url} for {site}")
    return 0


# ---------------------------------------------------------------- IndexNow

def cmd_indexnow(args):
    urls = [a for a in args if not a.startswith("--")]
    if "--yes" not in args:
        print(
            f"WOULD DO: POST {len(urls)} URL(s) to IndexNow: "
            + ", ".join(urls)
            + ". No request made. Re-run with --yes to do it."
        )
        return 3
    if not urls:
        print("Usage: console.py indexnow <url> [<url>...] --yes", file=sys.stderr)
        return 2
    key = os.environ.get("INDEXNOW_KEY")
    if not key:
        print("IndexNow: no credential. Set INDEXNOW_KEY.", file=sys.stderr)
        return 2
    first = urllib.parse.urlparse(urls[0])
    host = first.netloc
    key_location = os.environ.get(
        "INDEXNOW_KEY_LOCATION", f"{first.scheme}://{host}/{key}.txt"
    )
    payload = {
        "host": host,
        "key": key,
        "keyLocation": key_location,
        "urlList": urls,
    }
    status, _ = http_json("POST", INDEXNOW_URL, payload=payload)
    print(f"IndexNow: submitted {len(urls)} URL(s) for {host}, HTTP {status}")
    return 0


# ---------------------------------------------------------------- doctor

def cmd_doctor(_args):
    ok = True
    route, names = google_route()
    if route is None:
        ok = False
        print(
            "Google Search Console: credential MISSING. Set one of: "
            + ", ".join(names)
        )
    else:
        print(f"Google Search Console: credential present ({route})")
        try:
            entries = gsc_sites(gsc_headers())
            print(
                f"Google Search Console: live read PASS, "
                f"{len(entries)} properties visible"
            )
        except HttpError as e:
            ok = False
            print(f"Google Search Console: live read FAIL, HTTP {e.code}: {e.body}")
        except Exception as e:
            ok = False
            print(f"Google Search Console: live read FAIL, {type(e).__name__}: {e}")
    if not os.environ.get("BING_WEBMASTER_API_KEY"):
        ok = False
        print("Bing Webmaster: credential MISSING. Set BING_WEBMASTER_API_KEY")
    else:
        print("Bing Webmaster: credential present (BING_WEBMASTER_API_KEY)")
        try:
            sites = bing_call("GetSiteList")
            if isinstance(sites, dict):
                sites = [sites]
            print(f"Bing Webmaster: live read PASS, {len(sites or [])} sites visible")
        except HttpError as e:
            ok = False
            print(f"Bing Webmaster: live read FAIL, HTTP {e.code}: {e.body}")
        except Exception as e:
            ok = False
            print(f"Bing Webmaster: live read FAIL, {type(e).__name__}: {e}")
    if not os.environ.get("INDEXNOW_KEY"):
        print("IndexNow: key MISSING. Set INDEXNOW_KEY (optional, URL submission only)")
    else:
        print("IndexNow: key present (INDEXNOW_KEY)")
    print("DOCTOR RESULT: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


# ---------------------------------------------------------------- arg helpers

def opt(args, name, default):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default


def positional(args, n):
    vals = []
    skip = False
    for a in args:
        if skip:
            skip = False
            continue
        if a in ("--days", "--limit"):
            skip = True
            continue
        if a.startswith("--"):
            continue
        vals.append(a)
    return vals[n] if n < len(vals) else None


USAGE = """Usage: console.py <group> <command> [args]
  gsc sites
  gsc query [--days 28] [--limit 25]
  gsc sitemaps
  gsc submit-sitemap [--yes]          write, needs --yes
  gsc inspect <url>
  bing sites
  bing feeds <siteUrl>
  bing submit-feed <siteUrl> [--yes]  write, needs --yes
  bing query-stats <siteUrl>
  bing submit-url <siteUrl> <url> [--yes]  write, needs --yes
  indexnow <url> [<url>...] [--yes]   write, needs --yes
  doctor                              credential check, both consoles
Write commands without --yes print what they would do and exit 3, no request made.
"""


def main(argv):
    if len(argv) < 2 or argv[1] in ("--help", "-h", "help"):
        print(USAGE)
        return 0 if len(argv) >= 2 else 2
    group = argv[1]
    rest = argv[2:]
    try:
        if group == "doctor":
            return cmd_doctor(rest)
        if group == "indexnow":
            return cmd_indexnow(rest)
        if group == "gsc" and rest:
            cmd, args = rest[0], rest[1:]
            return {
                "sites": cmd_gsc_sites,
                "query": cmd_gsc_query,
                "sitemaps": cmd_gsc_sitemaps,
                "submit-sitemap": cmd_gsc_submit_sitemap,
                "inspect": cmd_gsc_inspect,
            }[cmd](args)
        if group == "bing" and rest:
            cmd, args = rest[0], rest[1:]
            return {
                "sites": cmd_bing_sites,
                "feeds": cmd_bing_feeds,
                "submit-feed": cmd_bing_submit_feed,
                "query-stats": cmd_bing_query_stats,
                "submit-url": cmd_bing_submit_url,
            }[cmd](args)
    except KeyError:
        print(f"unknown command: {' '.join(argv[1:])}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    except HttpError as e:
        print(f"ERROR: HTTP {e.code}: {e.body}", file=sys.stderr)
        return 1
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
