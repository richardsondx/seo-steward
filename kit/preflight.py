#!/usr/bin/env python3
"""Marketing Steward preflight: site onboarding checks before a lease starts.

Run through check.sh:  check.sh preflight --base URL --config FILE
Direct use works too:  preflight.py --base URL --config FILE

One line per item, each PASS, FAIL, WAIVED, or CANNOT-RUN, plus a JSON copy
of the lines on stdout after the text block (lines starting with { are the
JSON record, one per item).

Exit codes, matching the kit convention:
  0  every item PASS or WAIVED
  1  at least one hard FAIL
  2  the command cannot run (no config, no base), or items remain
     CANNOT-RUN with no FAIL

Config file: JSON object, or plain key=value lines. Relative paths resolve
against the config file folder. Keys:
  base               site URL (the --base flag wins)
  property_dir       folder for the reporting pack and baseline
                     (default: the config file folder)
  lease_file         lease or charter file, read for the query set status
                     and the approval map
  query_set_status   APPROVED or PENDING (wins over the lease file)
  noindex_file       the signed intentional noindex list
  noindex_list       the list inline, comma separated (file wins)
  host_type          host named in the charter, for example hetzner
  panel_host_type    host type named in the hosting panel config
  panel_domain       domain named in the hosting panel app
  panel_app          app name in the hosting panel
  server_expected    text the live Server header must contain
  dns_expected_ip    one A record the domain must resolve to
  disk_gate_gb       free disk gate, default 15
  disk_free_gb       measured free disk in GB (or env HOST_DISK_FREE_GB)
  host_token_envs    comma list of token env vars, default
                     COOLIFY_API_TOKEN,HCLOUD_TOKEN
  repo_path          git repo to check (default: the repo holding this kit)
  branch_expected    branch the repo must sit on
  waiver_file        waiver file, see below

Waiver file: one item name per line (a leading "waive:" is fine), plus a
signature line "signed: <owner name>". A signed waiver turns a FAIL on a
named item into WAIVED. An unsigned waiver changes nothing.

Token test routes: HCLOUD_TOKEN is tested against the Hetzner servers list
(HCLOUD_API_BASE overrides the base, for tests). Any other token is tested
against the URL in the env var <NAME>_TEST_URL when set, and otherwise
counts as present with no test route. Values are never printed.

DoH route: PREFLIGHT_DOH_URL overrides the DNS-over-HTTPS endpoint, for
tests. Default is Cloudflare.

--dry-run-deploy: prints a note only. A dry run deploy changes a live site,
so it needs a separate owner tap for each use. This command never deploys.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

KIT_DIR = os.path.dirname(os.path.abspath(__file__))
DOH_URL = os.environ.get(
    "PREFLIGHT_DOH_URL", "https://cloudflare-dns.com/dns-query"
)
HCLOUD_BASE = os.environ.get("HCLOUD_API_BASE", "https://api.hetzner.cloud")

PASS, FAIL, WAIVED, CANNOT = "PASS", "FAIL", "WAIVED", "CANNOT-RUN"


def load_config(path):
    with open(path) as f:
        raw = f.read()
    if raw.strip().startswith("{"):
        return json.loads(raw)
    cfg = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        cfg[key.strip()] = val.strip()
    return cfg


def resolve(cfg, cfg_dir, key):
    val = cfg.get(key)
    if not val:
        return None
    val = str(val)
    if os.path.isabs(val):
        return val
    return os.path.join(cfg_dir, val)


def http_get(url, headers=None, timeout=25):
    req = urllib.request.Request(url, method="GET")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.headers, resp.read().decode("utf-8", "replace")


def console_run(*args):
    """Run console.py, return (exit_code, combined_output)."""
    proc = subprocess.run(
        [sys.executable, os.path.join(KIT_DIR, "console.py"), *args],
        capture_output=True, text=True, timeout=120,
    )
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def item_gsc(_cfg, ctx):
    route_vars = ("GSC_ACCESS_TOKEN", "GOOGLE_APPLICATION_CREDENTIALS",
                  "GSC_CLIENT_ID")
    if not any(os.environ.get(v) for v in route_vars):
        return FAIL, ("no Google credential set. Set one of GSC_ACCESS_TOKEN, "
                      "GOOGLE_APPLICATION_CREDENTIALS, or the GSC_CLIENT_ID "
                      "plus GSC_CLIENT_SECRET plus GSC_REFRESH_TOKEN set")
    rc, out = console_run("gsc", "sites")
    if rc != 0:
        return FAIL, f"gsc sites live read failed: {first_line(out)}"
    ctx["gsc_sites"] = out.strip()
    rc, out = console_run("gsc", "query", "--days", "28", "--limit", "5")
    if rc != 0:
        return FAIL, f"gsc query live read failed: {first_line(out)}"
    ctx["gsc_query_rows"] = out.strip()
    return PASS, "credential present, sites and query live reads returned"


def item_bing(_cfg, _ctx):
    if not os.environ.get("BING_WEBMASTER_API_KEY"):
        return FAIL, "BING_WEBMASTER_API_KEY is not set"
    rc, out = console_run("bing", "sites")
    if rc != 0:
        return FAIL, f"bing sites live read failed: {first_line(out)}"
    return PASS, "API key present, sites live read returned"


def item_indexnow(_cfg, _ctx):
    if os.environ.get("INDEXNOW_KEY"):
        return PASS, "INDEXNOW_KEY is set (value not printed)"
    return FAIL, ("INDEXNOW_KEY is not set. IndexNow submissions stay off "
                  "until the key exists and its key file ships on the site")


def doh_a_records(domain):
    url = DOH_URL + "?" + urllib.parse.urlencode({"name": domain, "type": "A"})
    _, _, raw = http_get(url, headers={"Accept": "application/dns-json"})
    data = json.loads(raw)
    return [a.get("data", "") for a in data.get("Answer", [])
            if a.get("type") == 1]


def item_deploy_target(cfg, ctx):
    base = ctx["base"]
    domain = urllib.parse.urlparse(base).netloc
    ctx["domain"] = domain
    try:
        ips = doh_a_records(domain)
    except Exception as e:
        return CANNOT, f"DoH lookup failed: {type(e).__name__}: {e}"
    if not ips:
        return FAIL, f"DoH lookup returned no A records for {domain}"
    expected_ip = cfg.get("dns_expected_ip")
    if expected_ip and str(expected_ip) not in ips:
        return FAIL, (f"DNS mismatch: {domain} resolves to "
                      f"{', '.join(ips)}, config expects {expected_ip}")
    try:
        _, headers, _ = http_get(base + "/")
        server = headers.get("Server", "")
    except urllib.error.HTTPError as e:
        # A status error still carries the live Server header.
        server = e.headers.get("Server", "") if e.headers else ""
        if not server:
            return CANNOT, f"live site header read failed: HTTP {e.code}"
    except Exception as e:
        return CANNOT, f"live site header read failed: {type(e).__name__}: {e}"
    ctx["server_header"] = server
    expected_server = cfg.get("server_expected")
    if expected_server and str(expected_server).lower() not in server.lower():
        return FAIL, (f"server header mismatch: live site sends "
                      f"'{server}', config expects '{expected_server}'")
    panel_domain = cfg.get("panel_domain")
    panel_app = cfg.get("panel_app")
    if not panel_domain or not panel_app:
        return CANNOT, ("hosting panel config missing in the config file "
                        "(panel_domain, panel_app). DNS and server header "
                        "agree so far, panel agreement is unproven")
    if str(panel_domain) != domain:
        return FAIL, (f"panel mismatch: panel app serves {panel_domain}, "
                      f"the site domain is {domain}")
    host_type = cfg.get("host_type")
    panel_host = cfg.get("panel_host_type")
    if host_type and panel_host and str(host_type) != str(panel_host):
        return FAIL, (f"host mismatch: charter config says {host_type}, "
                      f"panel config says {panel_host}")
    return PASS, (f"DNS ({', '.join(ips)}), server header ({server}), and "
                  f"panel app {panel_app} for {domain} all agree")


def item_disk(cfg, _ctx):
    gate = float(cfg.get("disk_gate_gb", 15))
    raw = os.environ.get("HOST_DISK_FREE_GB") or cfg.get("disk_free_gb")
    if raw is None or str(raw) == "":
        return CANNOT, ("no host check route exists in this run: set "
                        "HOST_DISK_FREE_GB from a host read, or store a "
                        "host token so the disk can be measured. The "
                        "pre-deploy disk check still runs before each deploy")
    free = float(raw)
    if free >= gate:
        return PASS, f"{free}G free, gate is {gate}G"
    return FAIL, f"{free}G free, gate is {gate}G"


def token_test_url(name):
    if name == "HCLOUD_TOKEN":
        return HCLOUD_BASE + "/v1/servers"
    return os.environ.get(f"{name}_TEST_URL")


def item_tokens(cfg, _ctx):
    names = [n.strip() for n in str(
        cfg.get("host_token_envs", "COOLIFY_API_TOKEN,HCLOUD_TOKEN")
    ).split(",") if n.strip()]
    missing, untested, failed = [], [], []
    for name in names:
        val = os.environ.get(name)
        if not val:
            missing.append(name)
            continue
        url = token_test_url(name)
        if not url:
            untested.append(name)
            continue
        try:
            status, _, _ = http_get(
                url, headers={"Authorization": f"Bearer {val}"})
            if status >= 400:
                failed.append(f"{name} (HTTP {status})")
        except urllib.error.HTTPError as e:
            failed.append(f"{name} (HTTP {e.code})")
        except Exception as e:
            failed.append(f"{name} ({type(e).__name__})")
    if missing:
        return FAIL, "tokens missing: " + ", ".join(missing)
    if failed:
        return FAIL, "token test calls failed: " + ", ".join(failed)
    if untested:
        return PASS, ("tokens present: " + ", ".join(names) +
                      ". No test route configured for: " +
                      ", ".join(untested))
    return PASS, "tokens present and test calls passed: " + ", ".join(names)


def item_query_set(cfg, ctx):
    status = cfg.get("query_set_status")
    if not status and ctx.get("lease_text"):
        text = ctx["lease_text"]
        m = re.search(
            r"query set.{0,800}?status:\s*(pending|approved)",
            text, re.IGNORECASE | re.DOTALL)
        if m:
            status = m.group(1).upper()
    if not status:
        return CANNOT, ("no query set status in the config and none found "
                        "in the lease file")
    if str(status).upper() == "PENDING":
        return FAIL, ("query set status is PENDING. Ranking claims stay off "
                      "until the owner approves the set")
    if str(status).upper() == "APPROVED":
        return PASS, "query set status is APPROVED"
    return CANNOT, f"query set status '{status}' is not recognised"


def item_noindex(cfg, cfg_dir):
    path = resolve(cfg, cfg_dir, "noindex_file")
    text = ""
    if path and os.path.isfile(path):
        with open(path) as f:
            text = f.read()
    elif cfg.get("noindex_list"):
        text = str(cfg["noindex_list"])
    entries = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or ln.lower().startswith("signed"):
            continue
        entries.extend(p.strip() for p in ln.split(",") if p.strip())
    if not entries:
        return FAIL, "no intentional noindex list found in the config"
    if "signed:" not in text.lower() and "signed by" not in text.lower():
        return FAIL, (f"noindex list holds {len(entries)} entries but "
                      "carries no owner signature line")
    return PASS, f"signed noindex list on file, {len(entries)} entries"


def git(repo, *args):
    proc = subprocess.run(["git", "-C", repo, *args],
                          capture_output=True, text=True, timeout=60)
    return proc.returncode, (proc.stdout or "").strip(), (proc.stderr or "").strip()


def item_repo(cfg, _ctx):
    repo = cfg.get("repo_path") or os.path.dirname(KIT_DIR)
    repo = str(repo)
    if not os.path.isdir(os.path.join(repo, ".git")):
        return CANNOT, f"repo path is not a git repo: {repo}"
    rc, branch, _ = git(repo, "branch", "--show-current")
    if rc != 0 or not branch:
        return FAIL, f"cannot read the current branch in {repo}"
    expected = cfg.get("branch_expected")
    if expected and branch != str(expected):
        return FAIL, f"repo sits on branch {branch}, config expects {expected}"
    rc, dirty, _ = git(repo, "status", "--porcelain")
    if rc != 0:
        return FAIL, f"git status failed in {repo}"
    if dirty:
        count = len(dirty.splitlines())
        return FAIL, f"working tree is dirty, {count} changed paths"
    rc, remotes, _ = git(repo, "remote")
    if rc != 0 or not remotes:
        return CANNOT, "repo has no git remote configured, reachability unproven"
    remote = remotes.splitlines()[0]
    rc, _, err = git(repo, "ls-remote", remote, "HEAD")
    if rc != 0:
        return FAIL, f"remote {remote} is not reachable: {first_line(err)}"
    return PASS, f"clean tree on branch {branch}, remote {remote} reachable"


def item_approval_map(cfg, ctx):
    if cfg.get("approval_map"):
        return PASS, "approval map present in the config"
    text = ctx.get("lease_text") or ""
    low = text.lower()
    if "approval" in low and "tier" in low:
        return PASS, "approval tiers found in the lease file"
    if not text:
        return CANNOT, "no lease file and no approval map in the config"
    return FAIL, "lease file carries no approval map or tiers"


def item_reporting_pack(cfg, ctx):
    prop = ctx["property_dir"]
    os.makedirs(prop, exist_ok=True)
    created, present = [], []
    files = {
        "ledger.tsv": "date\tsub_goal\taction\tcost\tbefore\tafter\tsource\n",
        ".memory.md": "# Property memory\n",
        "progress.md": "# Progress\n",
    }
    for name, seed in files.items():
        path = os.path.join(prop, name)
        if os.path.isfile(path):
            present.append(name)
        else:
            with open(path, "w") as f:
                f.write(seed)
            created.append(name)
    note = []
    if present:
        note.append("on file: " + ", ".join(present))
    if created:
        note.append("created by preflight: " + ", ".join(created))
    return PASS, "; ".join(note)


def item_baseline(cfg, ctx):
    if "gsc_sites" not in ctx:
        return FAIL, ("baseline not captured: the Google live read did not "
                      "pass, so no console baseline can be written")
    rc, out = console_run("gsc", "sitemaps")
    if rc != 0:
        return FAIL, f"baseline capture failed at sitemaps: {first_line(out)}"
    prop = ctx["property_dir"]
    os.makedirs(prop, exist_ok=True)
    path = os.path.join(prop, "baseline-preflight.md")
    today = datetime.date.today().isoformat()
    with open(path, "w") as f:
        f.write(f"# Preflight baseline, {today}\n\n")
        f.write(f"Base: {ctx['base']}\n\n")
        f.write("## Properties visible to the credential\n\n")
        f.write(ctx["gsc_sites"] + "\n\n")
        f.write("## Sitemaps\n\n")
        f.write(out.strip() + "\n\n")
        f.write("## Query read, first rows\n\n")
        f.write(ctx.get("gsc_query_rows", "") + "\n")
    return PASS, f"baseline written to {path}"


def first_line(text):
    for ln in (text or "").splitlines():
        if ln.strip():
            return ln.strip()[:200]
    return "no output"


def load_waiver(path):
    """Return (signed_name_or_None, set_of_item_names)."""
    if not path or not os.path.isfile(path):
        return None, set()
    signed, items = None, set()
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            low = line.lower()
            if low.startswith("signed:"):
                name = line.split(":", 1)[1].strip()
                signed = name or None
            elif low.startswith("owner:"):
                items.add("__owner__:" + line.split(":", 1)[1].strip())
            elif low.startswith("waive:"):
                items.add(line.split(":", 1)[1].strip())
            else:
                items.add(line)
    return signed, items


def main(argv):
    args = argv[1:]
    base, config_path, dry_deploy = "", "", False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--base" and i + 1 < len(args):
            base = args[i + 1]; i += 2
        elif a == "--config" and i + 1 < len(args):
            config_path = args[i + 1]; i += 2
        elif a == "--dry-run-deploy":
            dry_deploy = True; i += 1
        else:
            i += 1
    if not config_path:
        print("CANNOT-RUN: preflight needs --config FILE", file=sys.stderr)
        return 2
    if not os.path.isfile(config_path):
        print(f"CANNOT-RUN: config file not found: {config_path}",
              file=sys.stderr)
        return 2
    try:
        cfg = load_config(config_path)
    except Exception as e:
        print(f"CANNOT-RUN: config file does not parse: {e}", file=sys.stderr)
        return 2
    cfg_dir = os.path.dirname(os.path.abspath(config_path))
    base = base or str(cfg.get("base", ""))
    if not base:
        print("CANNOT-RUN: no base URL in --base or the config",
              file=sys.stderr)
        return 2

    ctx = {"base": base.rstrip("/")}
    prop = cfg.get("property_dir")
    ctx["property_dir"] = (resolve(cfg, cfg_dir, "property_dir")
                           if prop else cfg_dir)
    lease_path = resolve(cfg, cfg_dir, "lease_file")
    ctx["lease_text"] = ""
    if lease_path and os.path.isfile(lease_path):
        with open(lease_path) as f:
            ctx["lease_text"] = f.read()

    waiver_path = resolve(cfg, cfg_dir, "waiver_file")
    signed, waived_names = load_waiver(waiver_path)

    checks = [
        ("gsc-credential", lambda: item_gsc(cfg, ctx)),
        ("bing-credential", lambda: item_bing(cfg, ctx)),
        ("indexnow-key", lambda: item_indexnow(cfg, ctx)),
        ("deploy-target", lambda: item_deploy_target(cfg, ctx)),
        ("host-disk", lambda: item_disk(cfg, ctx)),
        ("host-tokens", lambda: item_tokens(cfg, ctx)),
        ("query-set", lambda: item_query_set(cfg, ctx)),
        ("noindex-list", lambda: item_noindex(cfg, cfg_dir)),
        ("repo-state", lambda: item_repo(cfg, ctx)),
        ("approval-map", lambda: item_approval_map(cfg, ctx)),
        ("reporting-pack", lambda: item_reporting_pack(cfg, ctx)),
        ("baseline-capture", lambda: item_baseline(cfg, ctx)),
    ]
    results = []
    for name, fn in checks:
        try:
            status, detail = fn()
        except Exception as e:
            status, detail = CANNOT, f"check errored: {type(e).__name__}: {e}"
        if status == FAIL and signed and name in waived_names:
            status = WAIVED
            detail += f" (waived by {signed})"
        results.append((name, status, detail))

    if waiver_path and os.path.isfile(waiver_path):
        if signed:
            used = [n for n, s, _ in results if s == WAIVED]
            w_status = PASS
            w_detail = (f"waiver file signed by {signed}, "
                        f"{len(used)} item(s) waived: "
                        + (", ".join(used) if used else "none needed"))
        else:
            w_status = FAIL
            w_detail = ("waiver file exists but carries no signature line "
                        "'signed: <owner name>', so it waives nothing")
    else:
        w_status = PASS
        w_detail = "no waiver file in use, nothing waived"
    results.append(("waiver", w_status, w_detail))

    print(f"== preflight: {base} ==")
    for name, status, detail in results:
        print(f"{status}: {name}: {detail}")
    if dry_deploy:
        print("NOTE: --dry-run-deploy was passed. No deploy ran. A dry run "
              "deploy changes a live site and needs a separate owner tap "
              "for each use.")
    else:
        print("NOTE: no deploy ran. The dry run deploy stays behind "
              "--dry-run-deploy plus a separate owner tap for each use.")
    fails = sum(1 for _, s, _ in results if s == FAIL)
    cannots = sum(1 for _, s, _ in results if s == CANNOT)
    waived = sum(1 for _, s, _ in results if s == WAIVED)
    if fails:
        verdict, code = f"FAIL ({fails} hard failures)", 1
    elif cannots:
        verdict, code = f"CANNOT-RUN ({cannots} items could not run)", 2
    else:
        verdict, code = f"PASS ({waived} waived)", 0
    print(f"PREFLIGHT RESULT: {verdict}")
    for name, status, detail in results:
        print(json.dumps({"item": name, "status": status,
                          "detail": detail}))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
