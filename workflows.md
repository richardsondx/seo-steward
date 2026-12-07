# Marketing Steward workflows

Skill: Marketing Steward v1, `SKILL.md` in this repo.
Workflow 001 runs first on every property. Later workflows start one at a time.

## Workflow 001: the weekly SEO loop

- Channel: SEO.
- Tool: the SEO kit in `kit/` in this repo.
- Cadence: daily tripwires, one weekly cycle, Monday briefing.
- Cost cap: the lease cap for the property. Fledge pilot value: 5 dollars per weekly run.

### Success line, set before the cycle runs

- Doctor passes on the live site, or each failure opens a ranked gap.
- Console data age is 24 hours or less, or the cycle reports stale on line one.
- Each tracked query has a position for this week and last week, or the gap names the missing source.
- Each gap carries a cause, a live evidence URL, a fix cost, and a tier.

### Steps

1. Perceive: run `check.sh watch` for tripwires. Run `check.sh doctor` on the live site. Pull console data with `console.py`. Record source, time, and data age per input.
2. Reason: run `check.sh rank` on the approved query set. Compare with baselines and last cycle in the ledger. Rank gaps by gain, evidence, and cost. Write the cycle plan with tier per action.
3. Act: build Tier A fixes on a review branch with `check.sh drive`. Place Tier B items in the review queue. Send Tier C items as notices. Record Tier D blocks.
4. Verify: a checker agent reruns doctor and the console reads on the branch. The checker uses data the builder skipped.
5. Learn: collect proof with `check.sh evidence`. Write result rows into the ledger with before and after figures. Update baselines on a clean close. Append one lesson line to `.memory.md`.
6. Brief: write the Monday briefing from the ledger, with before and after charts per sub-goal.
7. Monthly add-on: run `check.sh ai-check` battery steps where the kit supports them, record named rate and cited rate apart.

### Loop control

- Iteration ceiling: 5 cycles.
- Retry: one retry per failed step, with changed input, source, or method.
- Big drop rule: a drop over 5 positions triggers a second read after 2 hours before any alert.
- Partial failure: deliver finished parts, label the missing part, name the failed source and time.
- Stop: ceiling hit, cap hit, or Tier D block on the only open work.

### Current known state on Fledge, Dec 7, 2026

- Doctor passes on live Fledge crawl checks.
- Console reads fail in the agent environment: Google, Bing, and IndexNow credentials are missing.
- Rank runs as a guarded exit with no live numbers while credentials stay missing.
- AI check runs as a stub: it reads the 15 question battery and prints manual steps.
- Fix batches 01 and 02 sit on the production branch. Zero fixes are live. Host disk full blocked the last two deploys.

## Workflow queue

Each workflow starts after its data source passes a read test and the owner approves its charter lines.

| Order | Workflow | Channel | First job | Start gate |
| --- | --- | --- | --- | --- |
| 002 | Analytics baseline and drop watch | GA4 | Baseline traffic and conversion per landing page, weekly drop read | GA4 read access granted |
| 003 | Content gap to brief | Content | Striking distance queries to ranked briefs | Query set approved, workflow 001 live |
| 004 | Content refresh cycle | Content | Refresh plan for pages with falling clicks | Workflow 003 live, CMS draft access |
| 005 | AI visibility battery, automated | SEO | Monthly battery with stored raw answers | Battery runner built, engine access route picked |
| 006 | Email list health and campaign drafts | Email and CRM | List health report, one draft campaign | Platform read access granted |
| 007 | Social draft queue | Social | Weekly post drafts from shipped work | Accounts named in charter |
| 008 | Citation and prospect list | Community and PR | Prospect list with evidence per prospect | Targets named in charter |
| 009 | Paid spend watch | Paid | Daily spend read, anomaly flags, no spend action | Ad account read access granted |

## Workflow record rule

- Each workflow gets one spec file before it runs.
- Each spec states: channel, tool, cadence, cap, success line, steps, loop control, start gate.
- A workflow with no spec stays in this queue as a plan line.
