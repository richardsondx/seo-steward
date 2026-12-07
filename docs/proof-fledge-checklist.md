# Proof record: Marketing Steward checklist on the Fledge SEO Steward state

Date: Dec 7, 2026.
Method: run the Marketing Steward skill checklist against the live Fledge state and the SEO Steward kit on disk.
Commands run in this build: `kit/console.py doctor`, `kit/check.sh rank`, `kit/check.sh ai-check`.
Records read: `fledge/mission1/live-verification.md`, `fledge/mission1/deploy-log.md`, `kit/PROOF.md`, Fledge charter v01, Fledge lease v01.

## Results

- Result: pass. Goal contract shape. The Fledge lease holds a goal in owner words, a baseline, and health bounds.
- Result: fail. Query set approval. The Fledge lease records the query set as PENDING. Ranking trend claims stay off until the owner approves the set.
- Result: pass. Perceive step, crawl side. Live checks on Dec 7, 2026 read home 200, sitemap 3,212 URLs, robots.txt 200 and allows all. Pages pre-checked stand at 3,211 of 3,212 sitemap URLs.
- Result: fail. Perceive step, console side. `console.py doctor` printed DOCTOR RESULT: FAIL on Dec 7, 2026. Google, Bing, and IndexNow credentials are missing in the agent environment. Exit code 1.
- Result: fail. Rank step. `check.sh rank` exited 2 on Dec 7, 2026 and printed no live numbers. The guard works. The data path stays blocked on credentials.
- Result: fail. AI battery automation. `check.sh ai-check` exited 2 on Dec 7, 2026. The kit reads the 15 question battery and prints manual steps. One baseline run exists, dated Oct 23, 2026. A trend needs 3 runs.
- Result: pass. Act step, branch side. Fix batches 01 and 02, the canonical fix, and the approved internal link changes sit on the production branch. Branch head a259242, read from the Dec 7, 2026 live verification record.
- Result: fail. Act step, live side. Fixes live on the site stand at 0. Live still serves the Nov 26, 2026 build: thanks page index and follow, homepage Organization JSON-LD count 0, /food og:image count 0, /partners canonical points at the homepage.
- Result: fail. Deploy path. The Dec 7, 2026 Coolify deploy failed on disk full. The host holds 38G total with free space under the 15G gate at last measure. The next step sits with Richardson: enlarge the Hetzner disk from CAX11 38G to CAX21 80G in the Hetzner console. Steps are filed in `fledge/mission1/deploy-log.md`.
- Result: pass. Authority tiers. The Fledge charter holds green, amber, and red tiers, and the lease holds the hard blocks on merge, push, deploy, DNS, and spend.
- Result: pass. Cost discipline. The Fledge lease holds a 5 dollar hard cap per weekly run and a 30 minute owner time bar.
- Result: fail. Ledger and briefing. Fledge holds a baseline and check records. A Marketing Steward ledger file and a Monday briefing run exist in design only. Zero live briefing runs are on record.
- Result: fail. Memory file. Fledge holds charter, lease, and mission files. A per property `.memory.md` file exists in design only.

## Score line

- Pass: 5 checks.
- Fail: 7 checks.
- Each fail names its blocker and its owner in the line above.

## Verdict in plain words

- The skill file is complete against its own spec.
- The Fledge property fails the full loop today on data access and deploy.
- Both fails predate this build. This build records them and hides zero of them.
