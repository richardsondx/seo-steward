# Kit proof record
Date: Dec 3, 2026
Runner: coordinator, run stage2-seo-caretaker-fledge-pilot-2026-12-03-01
CLI: kit/check.sh

## Test 1, doctor on live Fledge, want PASS and exit 0
- Command: kit/check.sh doctor
- Result: PASS. Robots valid, sitemap parses with 3,212 URLs, all 6 sample pages 200 and indexable.
- Exit code: 0

## Test 2, known bad case A, live AurenLM robots pattern, want FAIL and exit 1
- Command: kit/check.sh doctor --base https://aurenlm.com
- Result: FAIL, 4 failures. Robots status 404, content type text/html, noindex tag in the response, HTML page body.
- Exit code: 1

## Test 3, known bad case B, Fledge travel-index pattern as a local fixture, want FAIL and exit 1
- Fixture: kit/fixtures/bad-travel-index/, built from the Oct 23, 2026 audit facts: a noindex, nofollow page at /travel-index listed in the sitemap.
- Serve: python3 -m http.server 8791, from inside the fixture folder.
- Command: kit/check.sh doctor --base http://127.0.0.1:8791
- Result: FAIL, 1 failure. Sitemap lists a noindex URL: http://127.0.0.1:8791/travel-index.
- Exit code: 1

## Test 4, known bad case C, synthetic sitemap with a noindex URL, want FAIL and exit 1
- Fixture: kit/fixtures/bad-sitemap-noindex/, one page at /thin with a noindex tag, listed in the sitemap.
- Serve: python3 -m http.server 8792, from inside the fixture folder.
- Command: kit/check.sh doctor --base http://127.0.0.1:8792
- Result: FAIL, 1 failure. Sitemap lists a noindex URL: http://127.0.0.1:8792/thin.
- Exit code: 1

## Test 5, launch, want PASS and exit 0
- Command: kit/check.sh launch
- Result: PASS. Site 200, charter path printed, console access gap named in the output.
- Exit code: 0

## Test 6, watch, two runs, want PASS both runs
- Command: kit/check.sh watch, run twice.
- Result run 1: PASS, snapshot saved, sitemap 3,212 URLs.
- Result run 2: PASS, drift check reads 3,212 to 3,212, within 2 percent.
- Exit code: 0 both runs

## Test 7, evidence, want exit 0 and files on disk
- Command: kit/check.sh evidence evidence/run1, from the run folder.
- Result: 6 sample pages, robots.txt, and sitemap.xml captured. All 6 pages read index, follow. Sitemap count 3,212.
- Exit code: 0

## Test 8, rank stub, want exit 2 and no fake numbers
- Command: kit/check.sh rank
- Result: exit 2. Output names the Search Console data source it needs. No ranking numbers printed.
- Exit code: 2

## Test 9, ai-check stub, want exit 2 and the battery facts
- Command: kit/check.sh ai-check
- Result: exit 2. Output names the battery file, counts 15 questions, prints the Oct 23, 2026 baseline run line, and lists the engine run steps.
- Exit code: 2

## Test 10, drive, want the steps printed
- Command: kit/check.sh drive
- Result: fix workflow and console steps printed, with the branch name, the commit rule, and the no merge, no push, no deploy stop.
- Exit code: 0

## Test 11, sitemap parse error fixture, want FAIL and exit 1
- Fixture: kit/fixtures/bad-sitemap-parse/, sitemap.xml holds broken XML, served on port 8793.
- Command: kit/check.sh doctor --base http://127.0.0.1:8793
- Result: FAIL, 1 failure. Sitemap.xml does not parse as XML. This closes the verifier scope note on the parse path.
- Exit code: 1

## Test 12, cleanup, want exit 0 and only kit temp files removed
- Command: kit/check.sh cleanup
- Result: exit 0. /tmp/seo-steward-state no longer exists after the run. Run folder evidence untouched.
- Exit code: 0

## Test 13, sample-page noindex branch, fix cycle 1, want FAIL and exit 1
- Why: the judge ruled U2 not done. The sample-page noindex path held no live proof.
- Change: check.sh takes a --pages list. The sample check now runs on any base when --pages names the sample set.
- Fixture: kit/fixtures/bad-sample-noindex/, served on port 8794. The sitemap lists only the indexable home page. The /landing page carries noindex and sits outside the sitemap, so only the sample branch can catch it.
- Command: kit/check.sh doctor --base http://127.0.0.1:8794 --pages /,/landing
- Result: FAIL, 1 failure, on the sample branch line for /landing. Home page passes.
- Regression: kit/check.sh doctor on live Fledge still reads DOCTOR RESULT: PASS.
- Exit code: 1

## Test 14, console client against a local mock, GSC reads, want canned values printed
- Setup: kit/tests/mock_server.py on localhost, console.py pointed at it with GSC_API_BASE, plus a fake GSC_ACCESS_TOKEN. No real credential, no live call.
- Commands: console.py gsc sites, gsc query, gsc sitemaps, gsc inspect.
- Result: PASS. Sites prints sc-domain:fledgetravel.com. Query prints the canned rows and marks the position 7.3 row as striking distance with a star. Sitemaps prints 3,212 discovered. Inspect prints Submitted and indexed.
- Exit code: 0 for each read

## Test 15, console client against the mock, Bing reads, want canned values printed
- Commands: console.py bing sites, bing feeds, bing query-stats, with BING_API_BASE at the mock and a fake BING_WEBMASTER_API_KEY.
- Result: PASS. Sites prints https://fledgetravel.com/, feeds prints 3,212 URLs, query-stats prints the canned query.
- Exit code: 0 for each read

## Test 16, write guards, want exit 3 and no request without --yes
- Commands: console.py gsc submit-sitemap, bing submit-feed, bing submit-url, indexnow, each without --yes, mock log watched.
- Result: PASS. Each prints what it would do and exits 3. The mock request log line count does not change across all 4 calls.
- With --yes added, each write reaches the mock and exits 0: the sitemap PUT, SubmitFeed, and the IndexNow POST all appear in the log.
- Exit code: 3 without --yes, 0 with --yes

## Test 17, doctor with no credentials, want both missing named and a non-zero exit
- Command: console.py doctor in an empty environment, no kit/.env file.
- Result: PASS. Google line names GSC_ACCESS_TOKEN, GOOGLE_APPLICATION_CREDENTIALS, and the route C trio. Bing line names BING_WEBMASTER_API_KEY. IndexNow line names INDEXNOW_KEY. No live call attempted, no value printed.
- Exit code: 1

## Test 18, check.sh rank, both states, want honest behaviour in each
- No credential: exit 2, output names the exact env vars to set, no numbers printed.
- Mock credential: exit 0, prints the canned query table with the striking-distance star, plus the sitemap status line.
- Full record: kit/tests/RESULTS.md, 32 pass and 0 fail across the console test script.
