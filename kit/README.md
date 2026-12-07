# SEO Steward kit

This kit is the SEO channel module of Marketing Steward. The full agent, its goal contract, its loop, and its authority tiers live in `SKILL.md` at the repo root.
Field: SEO caretaker for one delegated site. Pilot site: fledgetravel.com.
Status: draft until the verifier and judge reports in the run folder pass. Proof record: kit/PROOF.md.
Path: workspace/handover-seo-caretaker-2026-12-03/kit/
Base material: Fledge indexing kit, draft, workspace/handover-fledge-indexing-2026-11-23/kit/

## What it covers
- Charter and lease for one site: charter template in the run folder, fledge/charter-v01.md is the pilot copy.
- Live site checks: robots.txt, sitemap.xml, sample page robots meta, canonicals, status codes.
- Daily tripwires: uptime, robots, sitemap count drift over 2 percent, homepage index tag.
- Gap workflow: ranked gaps with tier green, amber, or red. Green acts alone, amber batches into the weekly digest, red stops and asks.
- Console workflow: drive prints the exact Search Console and Bing steps. kit/console.py talks to both console APIs directly, see the Consoles section below. Credentials live in the environment or kit/.env, never in code, never printed.
- AI battery: ai-check reads the fixed battery file and prints the run steps. Engine runs happen in a browser session, not in this CLI.

## Check CLI, kit/check.sh
- `check.sh launch [--base URL]`: site reachable, charter on file, access gaps named.
- `check.sh doctor [--base URL]`: full health check. Fails hard, exit 1, on robots.txt status not 200, HTML content type on robots.txt, a noindex tag in the robots response, a sitemap parse error, a noindex URL inside a small sitemap, or a noindex or non-200 sample page on the pilot site.
- `check.sh drive`: prints the fix workflow and the console steps for a run.
- `check.sh evidence [dir]`: captures sample pages, robots.txt, and sitemap.xml into the dir.
- `check.sh watch`: daily tripwires, saves the sitemap count snapshot under /tmp/seo-steward-state.
- `check.sh rank`: wired to console.py. With a Google credential it prints the Search Console query table (striking-distance rows at positions 4 to 20 marked) plus sitemap status. With no credential it exits 2 and names the exact env vars to set. Never prints fake rankings.
- `check.sh ai-check`: stub, not wired to an engine runner. Exit 2. Reads the battery file, prints question count and the run steps.
- `check.sh cleanup`: removes only /tmp/seo-steward-* files this kit made.
- `check.sh preflight --base URL --config FILE [--dry-run-deploy]`: site onboarding checks, run before a lease starts. One line per item, each PASS, FAIL, WAIVED, or CANNOT-RUN, plus a JSON copy of each line. Exit 0 when every item passes or carries a waiver, exit 1 on any hard fail, exit 2 when the command cannot run or an item could not run. It never deploys: the dry run deploy stays behind `--dry-run-deploy` plus a separate owner tap for each use, and this command only prints that note.

## Preflight, kit/preflight.py
Preflight exists because the Fledge pilot lease started on paper trust: the consoles, the deploy host, and the host disk were never tested before the lease, and each blocker surfaced only when its step ran. Preflight tests all of them up front. The lease does not start until every item passes, or the owner signs a waiver that names each failed item.

Checks, in order:
- `gsc-credential`: a Google credential is set, and live reads return for sites and one query pull.
- `bing-credential`: BING_WEBMASTER_API_KEY is set, and a live sites read returns.
- `indexnow-key`: INDEXNOW_KEY is set. Its key file on the site is still a site change that needs an owner tap.
- `deploy-target`: DNS A records read over public DNS-over-HTTPS, the live Server header, and the hosting panel app named in the config must all agree. A mismatch is a FAIL. This is the check that would have caught a charter naming the wrong host.
- `host-disk`: measured free disk against the gate in the config, default 15G. With no host check route in the run, the item is CANNOT-RUN and names the reason. The pre-deploy disk check still runs before each deploy, because preflight reads a snapshot on a shared host.
- `host-tokens`: the host and deploy tokens named in the config are present, and tested where a test route exists. Values are never printed.
- `query-set`: the query set status from the config or the lease file. PENDING is a FAIL.
- `noindex-list`: the signed intentional noindex list is on file.
- `repo-state`: the repo is on the expected branch, the working tree is clean, and the remote answers.
- `approval-map`: an approval map or tiers exist in the config or the lease file.
- `reporting-pack`: ledger.tsv, .memory.md, and progress.md exist in the property folder, or preflight creates them there.
- `baseline-capture`: with the Google live read passing, a day-zero baseline file lands in the property folder.
- `waiver`: a waiver file with a `signed: <owner name>` line turns a FAIL on each named item into WAIVED. An unsigned waiver waives nothing.

Config: JSON, or plain key=value lines. Keys and test hooks are documented at the top of kit/preflight.py. Tests: kit/tests/run-preflight-tests.sh, 21 pass, 0 fail, on the local mock.

Preflight limits, stated plainly:
- It cannot do owner actions inside consoles: a host resize purchase, token generation, or a Search Console permission grant. It reports the missing piece, a person does the grant.
- It cannot make owner decisions: query set approval, spend, copy, the IndexNow key file.
- It cannot guarantee disk at deploy time. Other apps share the host and caches regrow, so the pre-deploy disk check stays.
- It cannot keep an access route alive over time, and it cannot run the AI battery engines, which need a browser session.

## Consoles, kit/console.py
Python 3 stdlib plus the openssl CLI only. Credentials come from the environment or from kit/.env (names only in kit/.env.example). No command ever prints a credential value.

Commands:
- `console.py doctor`: for each console, credential present or missing (env var named), and if present, one live read result, pass or the exact HTTP error. Exit 0 only when both consoles pass.
- `console.py gsc sites`: properties the credential can see.
- `console.py gsc query [--days 28] [--limit 25]`: Search Analytics for sc-domain:fledgetravel.com (URL-prefix property as fallback), dimensions query plus page, sorted by impressions. Striking-distance rows, position 4 to 20, carry a star.
- `console.py gsc sitemaps`: sitemaps with errors, warnings, and discovered counts.
- `console.py gsc submit-sitemap [--yes]`: submits https://fledgetravel.com/sitemap.xml. Write command: without --yes it prints what it would do and exits 3, no request made.
- `console.py gsc inspect <url>`: URL Inspection, index status, coverage, canonicals, robots state.
- `console.py bing sites`: GetSiteList.
- `console.py bing feeds <siteUrl>`: GetFeedDetails for the site sitemap feed.
- `console.py bing submit-feed <siteUrl> [--yes]`: SubmitFeed, same --yes guard.
- `console.py bing query-stats <siteUrl>`: GetQueryStats.
- `console.py bing submit-url <siteUrl> <url> [--yes]`: SubmitUrl, same --yes guard.
- `console.py indexnow <url> [<url>...] [--yes]`: one POST to IndexNow, same --yes guard.

Google auth, three routes:
- Route A: GSC_ACCESS_TOKEN, a ready access token. Short lived, good for a quick manual run.
- Route B, recommended: GOOGLE_APPLICATION_CREDENTIALS points to a service account JSON. console.py builds a JWT, signs it with openssl, and exchanges it at the Google token endpoint (readonly scope for reads, full webmasters scope for submit-sitemap; token cached in /tmp only). One-time owner step: in Search Console, Settings, Users and permissions, add the service account email as a Full user. After that the CLI runs headless, no browser, no Authenticator.
- Route C: GSC_CLIENT_ID, GSC_CLIENT_SECRET, GSC_REFRESH_TOKEN, exchanged at the same token endpoint.

Bing auth: BING_WEBMASTER_API_KEY, sent as the apikey query param. Owner step: in Bing Webmaster Tools, open Settings, API access, and copy the API key. One key covers every site verified under that account. The Fledge Bing property still needs its verification finished before the API returns its data.

IndexNow: INDEXNOW_KEY, with the key file served at https://fledgetravel.com/<key>.txt, or INDEXNOW_KEY_LOCATION set to the exact key file URL.

Tests: kit/tests/run-tests.sh runs a local mock server and asserts on canned GSC and Bing data, the write guards, and the no-credential doctor. kit/tests/run-preflight-tests.sh covers preflight on the same mock. Results in kit/tests/RESULTS.md: 32 pass, 0 fail for the console suite, 21 pass, 0 fail for preflight.

## Known bad test set
- Live AurenLM robots pattern: doctor --base https://aurenlm.com must fail.
- Fledge travel-index pattern, fixture: kit/fixtures/bad-travel-index/, serve on port 8791, doctor must fail.
- Synthetic noindex sitemap, fixture: kit/fixtures/bad-sitemap-noindex/, serve on port 8792, doctor must fail.
- Serve a fixture with: python3 -m http.server PORT, run from inside the fixture folder.

## Limits
- Doctor checks every sitemap URL for noindex only when the sitemap holds 60 URLs or fewer. A large sitemap gets the sample page check in doctor, and the full check belongs to the weekly deep crawl, which is not built yet.
- Rank is wired to the Search Console API through console.py, but a lease must not claim ranking numbers until a real credential is in kit/.env and a live read passes. ai-check is still a stub with no engine runner wired in, so no AI numbers may be claimed from this kit yet.
