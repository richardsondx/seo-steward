# Console wiring test results
Date: Dec 3, 2026, 22:45 UTC
Script: kit/tests/run-tests.sh, mock at kit/tests/mock_server.py
Rule: no real credentials used, no live API call made with fake credentials. The mock runs on localhost and console.py points at it through GSC_API_BASE and BING_API_BASE.

## Result
- 32 pass, 0 fail.

## Test lines, verbatim from the run
- PASS: gsc query exits 0
- PASS: gsc query prints canned query
- PASS: gsc query marks striking distance
- PASS: striking row carries the star
- PASS: gsc sitemaps exits 0
- PASS: gsc sitemaps prints 3212
- PASS: gsc sites prints the property
- PASS: gsc inspect prints coverage
- PASS: bing sites exits 0
- PASS: bing sites prints the site
- PASS: bing feeds exits 0
- PASS: bing feeds prints 3212
- PASS: bing query-stats prints canned query
- PASS: doctor with mock credentials exits 0
- PASS: doctor reports GSC live read pass
- PASS: doctor reports Bing live read pass
- PASS: gsc submit-sitemap without --yes exits 3
- PASS: bing submit-feed without --yes exits 3
- PASS: bing submit-url without --yes exits 3
- PASS: indexnow without --yes exits 3
- PASS: guarded writes made no request (mock log line count unchanged across all 4 guarded calls)
- PASS: gsc submit-sitemap --yes exits 0
- PASS: mock saw the sitemap PUT
- PASS: bing submit-feed --yes exits 0
- PASS: mock saw SubmitFeed
- PASS: indexnow --yes exits 0
- PASS: mock saw the IndexNow POST
- PASS: doctor with no credentials exits non-zero
- PASS: doctor names the Google env vars
- PASS: doctor names the Bing env var
- PASS: check.sh rank with no credentials exits 2
- PASS: check.sh rank names the env vars

## Extra checks run by hand, same day
- check.sh rank with mock credentials: exit 0. It printed the canned query table with the striking-distance star on the santorini row at position 7.3, plus the sitemap line with 3,212 discovered.
- check.sh launch in the normal environment: exit 0, site 200, and the console line now prints the console.py doctor output for both consoles in place of the old NOT WIRED line.

## Live smoke test, doctor with no credentials, verbatim output
Command: python3 kit/console.py doctor, with an empty environment and no kit/.env file.
Exit code: 1

```
Google Search Console: credential MISSING. Set one of: GSC_ACCESS_TOKEN, GOOGLE_APPLICATION_CREDENTIALS, GSC_CLIENT_ID+GSC_CLIENT_SECRET+GSC_REFRESH_TOKEN
Bing Webmaster: credential MISSING. Set BING_WEBMASTER_API_KEY
IndexNow: key MISSING. Set INDEXNOW_KEY (optional, URL submission only)
DOCTOR RESULT: FAIL
```

No credential value appears anywhere in this output, and no live API call was attempted, because no credential is present.
