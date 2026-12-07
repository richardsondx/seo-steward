# Marketing Steward

Marketing Steward is a goal-driven autonomous marketing agent. You give it one property, one business goal, a charter, and a renewable lease. It works the property toward the goal, picks its own next steps as new data arrives, and reports every Monday with before and after figures.

A property is one site, brand, or product. The Steward holds one property at a time per lease.

SEO is its first channel and its deepest one. The SEO kit in this repo is built, tested, and proven on a live pilot. The other channels are designed modules that switch on one at a time, each after its data source passes a read test.

## The goal contract

You set five lines before a lease starts:

- Property: the site, brand, or product.
- Goal: one business result, with a number and a date.
- Audience: who the property serves.
- Bounds: budget cap, owner time cap, topics to avoid.
- Channels: the channels in scope for this lease.

The Steward then writes the contract into the charter: your goal in your words, sub-goals it sets under the goal, a measured baseline for each sub-goal, and a review date for each one. You pick the goal, the bounds, and the channels. The Steward picks the sub-goals, the work order, and the methods. A goal change comes from you, and it starts a new contract version with fresh baselines.

Example shape:

- Goal: grow signups from organic search from 100 a month to 200 a month by Jun 30, 2027.
- Sub-goal 1: raise the indexed share of pages meant to rank to 95 percent or more.
- Sub-goal 2: raise clicks on the approved query set by 30 percent over baseline.
- Sub-goal 3: earn a cited rate of 20 percent or more on the monthly AI question battery.

## The loop

Every workflow runs the same four steps: Perceive, Reason, Act, Learn.

1. Perceive: read fresh data from the channel sources. Record the source, the pull time, and the data age. Data past its freshness bound marks the cycle stale, and the output says stale on line one.
2. Reason: compare the data with the goal, the sub-goals, and the baselines. Rank the candidate work by expected gain, evidence strength, and cost. Write the plan, with a success line in numbers, before any action runs.
3. Act: run the plan in order, inside the authority tiers below. Log each action with its time, cost, and output.
4. Learn: compare the result with the success line. Write the outcome into the results ledger with before and after figures. Update the baseline on a clean close. Record one lesson in the property memory file.

Loop control: 5 cycles per run at most. One retry per failed step, with a changed input, source, or method. A second failure on the same step goes to you in the briefing. A drop over 5 positions on a tracked query, or a traffic drop over 20 percent week on week, triggers a second read after 2 hours before any alert, so a data glitch never reads as a crisis.

## Channels

- SEO, first and deepest: live crawl, Google Search Console, Bing Webmaster, IndexNow, keyword data, and a monthly AI visibility battery. The kit is in `kit/`.
- GA4 and analytics: traffic and conversion reads per landing page and channel. These reads feed the Reason step for every other channel.
- Content: briefs, drafts, refresh plans, and prune plans, built from console queries and keyword data.
- Email and CRM: list health, segment drafts, campaign drafts, and send reports.
- Social: post drafts, reply drafts, and performance reads.
- Community and PR: prospect lists, pitch drafts, and citation checks.
- Paid: spend reads and anomaly flags. The Steward drafts campaigns and flags odd spend. It takes no spend action.

Each channel needs a data source, a workflow, and a tier mapping before it runs. Workflow 001, the weekly SEO loop, runs first on every property. The queue of later workflows is in `workflows.md`.

## Authority tiers

Four tiers govern every action in every channel.

- Tier A, auto internal: the Steward acts inside the lease and logs it. Reads, crawls, reports, alerts, and reversible technical fixes with no wording change.
- Tier B, review queue: the Steward prepares the work and holds it for one tap from you in the Monday briefing. Drafts, template and schema changes, internal link changes. Silence means the item expires at the next briefing.
- Tier C, notify only: the Steward reports the need and waits for your approval on that one action, that one destination, that one payload. Title and copy changes, new pages, merges, deletes, URL changes, publishes, sends, posts, outreach, deploys.
- Tier D, hard stop: the Steward stops, records the block, and waits for a new instruction from you. Spend, budget changes, new credentials, new domains, new tool installs, cross-property data access.

The charter for a property may tighten a tier. It may loosen a tier only with a dated line from you in the charter.

## Hard blocks

These hold in every lease, every channel, every run:

- No send without your tap on that send.
- No publish without your tap on that publish.
- No deploy or merge to production without your tap.
- No spend under agent control, ever.
- No DNS change without your tap.
- No new credential or tool install without your tap.
- No invented facts, prices, dates, or quotes in any draft.
- No claim of rank one on any query.
- No claim that a change caused a gain without a before period, an after period, and data for both.
- No gap closes on stale data.

## The Monday briefing

You get one briefing per property, on Monday, and it asks for at most one decision. Sections, in order:

1. Goal line: the goal, the current value, the baseline value, the date of each.
2. Before and after chart: one chart per sub-goal, baseline bar beside current bar, source and dates under the chart.
3. Health line per active channel: the bound, the current value, pass or fail.
4. Shipped this week: each action with its tier, cost, and output path.
5. Movers: the biggest gains and drops, with two reads attached for a big drop.
6. Review queue: Tier B items, one tap each, expiry noted.
7. Notices: Tier C items, each with the exact approval ask.
8. Blocks: Tier D items and missing access, each with the action that clears it.
9. Next week plan: ranked work lines with expected gain and cost.
10. Cost line: spend this week, spend this lease, the cap, and what remains.

The briefing reads from the results ledger only. A number with no ledger row stays out of the briefing.

## Memory rules

- One memory file per property, `.memory.md`, holding your goal lines, vocabulary, style rules, approved sets, banned topics, and standing decisions.
- The Steward reads it at the start of each cycle and adds to it only durable facts, each with a date and a source.
- One progress changelog per property, `progress.md`, one line per meaningful change.
- One results ledger per property, `ledger.tsv`, holding baselines, actions, and before and after results.
- Memory stays per property. One property file never feeds another property run.
- After each weekly cycle, the Steward may draft memory and skill edit proposals. They ship only after your review.

## Cost discipline

- Each lease sets a hard cost cap per weekly cycle run. The Fledge pilot value is 5 dollars per run.
- A run stops at 150 percent of its normal cost and raises an alert.
- Scripts do routine collection. Model calls do classification, reasoning, and drafting.
- Pulls and research results are stored with their date and reused while the data stays inside its freshness bound.
- Cadences stay bounded: daily pulls stay small, weekly work stays medium, monthly discovery runs carry a named record count.
- The ledger records cost per action and per cycle. A cycle with no cost record stays open.

## How to start a lease

Say this:

```text
Use Marketing Steward to take care of marketing for https://example.com.
Goal: [one business result, with a number and a date].
Start with the takeover audit. Change nothing on the property yet.
```

Then:

Before the lease starts, the Steward runs preflight: `kit/check.sh preflight --base URL --config FILE`. It tests the console credentials with live reads, proves the deploy target three ways (DNS, server header, hosting panel), measures host disk against a gate, checks the tokens, the query set, the signed noindex list, and the repo state, and creates the reporting pack. The lease starts only when preflight passes, or you sign a waiver naming each failed item.

1. The Steward runs a takeover audit: crawl, console reads, and an analytics read where you grant access.
2. It writes the charter from `templates/charter-lease-template.md`, with the goal contract, sub-goals, baselines, health bounds, and tier map edits.
3. You approve the charter, the query set, and the tier map edits.
4. The lease starts: 30 days for a pilot, 90 days for a standard term, with a renewal review before it ends.
5. Workflow 001, the weekly SEO loop, starts first. Later channel workflows start one at a time.

Pause or end a lease:

```text
Use Marketing Steward to pause the lease on example.com. Stop all runs. Keep the ledger and the decision log.
Use Marketing Steward to end the lease on example.com. Write the final report from the ledger.
```

Renewal runs a drift check first: re-approve the goal, the query set, and the tier map, re-baseline each sub-goal, prune pages and campaigns the Steward added, and re-test each channel data source. A lease past its end date with no renewal pauses on its own.

## The SEO channel in depth

The SEO module keeps the full caretaker design from the first version of this repo, in `DESIGN.md`:

- Health bounds: sitemap coverage of 95 percent or more indexed, zero critical errors, crawl health at 90 percent or more returning 200, key pages indexed within 7 days, Bing parity at 90 percent or more of the Google count, canonical respect at 95 percent or more.
- The check CLI in `kit/`: `launch`, `doctor`, `drive`, `evidence`, `cleanup`, `watch`, `rank`, and `ai-check`, plus a console client for Google Search Console, Bing Webmaster, and IndexNow. Doctor fails hard on the patterns that break indexing: a robots.txt that returns an error or an HTML page, a noindex tag on a page meant to rank, a sitemap that fails to parse, a noindex URL listed in the sitemap.
- Separate powers: the agent that builds a fix never verifies it. The checker works from console data and a fresh crawl. The judge closes a gap only when the bound passes on live data.
- Honest claim rules: rankings report as trends on the approved query set only. AI citation runs are samples, and direction counts over 3 or more monthly runs. Request indexing has no Google API, so that step stays a browser step.

## Repo map

```text
README.md                          this file
SKILL.md                           the Marketing Steward skill, the full operating rules
DESIGN.md                          design record: the marketing scope, then the SEO channel in depth
workflows.md                       workflow 001, the weekly SEO loop, and the queue of later workflows
templates/charter-lease-template.md  copy this per property to write a charter and lease
kit/                               the SEO channel kit: check CLI, console client, proof record
examples/fledge-charter.md         the Fledge charter, the SEO pilot lease under Marketing Steward
examples/fledge-lease.md           the Fledge lease, Dec 4, 2026 to Jan 3, 2027
docs/stage1-stage2.md              the Handover build record for the Dec 7, 2026 widening
docs/proof-fledge-checklist.md     the proof run of the skill against the Fledge state
docs/BUILD-REPORT.md               what the Dec 7, 2026 build shipped, passed, and left blocked
```

## Status

Honest status, December 7, 2026:

- Marketing Steward is v1, draft. The skill, the charter and lease template, and the workflow specs are written. The draft label lifts after workflow 001 runs one full live cycle on a property with console access granted.
- The pilot property is fledgetravel.com, under the SEO pilot lease in `examples/`, Dec 4, 2026 to Jan 3, 2027, renewal review Dec 29, 2026.
- The proof run against the Fledge state scores 5 pass and 7 fail. The full record is in `docs/proof-fledge-checklist.md`.
- Passes: goal contract shape, crawl side checks (home page 200, sitemap at 3,212 URLs, 3,211 of 3,212 pages pre-checked), branch side fixes (fix batches built and verified on the production branch), authority tiers, cost caps.
- Fails, each with its blocker: console credentials are missing in the agent environment, so console reads, rank, and the AI battery have no live data. The Fledge money query set still waits on owner approval, so ranking trend claims stay off. The built fixes sit on the production branch with zero fixes live, and the last deploys failed on a full host disk, so the live site still serves the Nov 26, 2026 build. The results ledger, the Monday briefing, and the property memory file exist in design only and start with the first live cycle.

## FAQ

**Does Marketing Steward replace a marketing team?**
It replaces the standing work: watching the data, ranking the work, drafting, fixing inside its tiers, and reporting. Goal setting, strategy calls, and every outward action stay with you.

**Can it promise a ranking, a traffic number, or a revenue number?**
It works toward the goal you set and reports measured progress against baselines. It claims health and trend from data. Outcomes that search engines, competitors, and buyers control stay reported as outcomes, with the before and after data attached.

**What happens when it gets stuck?**
It retries once with a changed input, source, or method. A second failure escalates to you in the briefing, with the failed source and time named. A blocked item reads as blocked, with the action that clears it.

**Can it work on a property with no code or account access?**
Partly. It can crawl, read public data, and report. Each channel module needs its data source to pass a read test before it runs, and fixes need a repo or a CMS named in the charter.

**How do I stop it?**
Say pause the lease on the property. Runs stop, open branches and drafts stay as they are, and the ledger stays readable.

## License

MIT.
