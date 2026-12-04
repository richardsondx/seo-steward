# SEO Steward

SEO Steward is a site caretaker: you give it a website and a goal, and it keeps that site's search health inside agreed bounds, on a renewable lease, with every fix proposed on a review branch.

It audits the site, works Google Search Console and Bing Webmaster Tools, fixes what the lease allows, and reports weekly. It is built on [Steward](https://github.com/richardsondx/steward), the repo caretaker, and on [Handover](https://github.com/richardsondx/handover), which runs the single jobs inside a lease.

## Say this

Delegate a site:

```text
Use SEO Steward to take care of SEO for https://example.com.
Goal: get indexing excellent and hold it there.
Start with Stage 1. Do not change anything on the site yet.
```

Renew or pause a lease:

```text
Use SEO Steward to renew the lease on example.com for 30 days, with a drift check first.
Or: Use SEO Steward to pause the lease on example.com. Stop all watch runs. Keep the decision log.
```

## How it works

SEO Steward runs in two stages, then loops.

**Stage 1: Charter and takeover audit.** SEO Steward crawls the site in silence: robots.txt, sitemap, canonicals, index tags, status codes, schema, page templates. It reads the consoles. It returns a baseline and a draft Charter. The Charter states what "maintained" means for this site, the health bounds, the top gaps in rank order, what it may touch, and what it may not touch. Nothing runs until you approve or edit the Charter. You also approve the money queries for the lease at this stage: the caretaker diagnoses alone, it does not pick target queries alone.

**Stage 2: Lease and standing run.** The lease runs 30 days for a pilot, 90 days after that, with a renewal review before it ends. Daily tripwires watch for emergencies. Weekly deep work and a weekly digest follow. The lease starts after you merge the first fix, or waive that step in writing.

```mermaid
flowchart LR
    A[Owner] --> B[Stage 1: Charter<br/>takeover audit and baseline]
    B --> C[Stage 2: Lease<br/>30 or 90 days]
    C --> D[Weekly loop]
    D --> D1[Watch: consoles, crawl,<br/>sitemap, index coverage]
    D1 --> D2[Audit gap: live evidence,<br/>cause, fix cost]
    D2 --> D3[Fix on a review branch]
    D3 --> D4[Verify: checker uses console<br/>and crawl data, judge rules]
    D4 --> D5[Report: weekly digest]
    D5 --> D
    D --> E[Lease ends]
    E --> F[Drift check and renewal<br/>or pause]
    F --> C
```

## What it watches

- **Indexing.** Sitemap coverage in Search Console, index status of key pages, pages that drop out of the index.
- **Crawl health.** Status codes, redirects, 404s, robots.txt, pages blocked that should rank, pages marked noindex that should rank.
- **Sitemaps.** The sitemap parses, every listed URL returns 200 and is indexable, no listed URL is a noindex page, dates carry a real change signal.
- **Consoles.** Google Search Console and Bing Webmaster: verification state, sitemap status, coverage errors, indexed counts, the gap between the two engines.
- **Rankings.** Clicks, impressions, and positions on the approved query set only, reported as trends over time.
- **AI citations.** A fixed set of questions, run monthly on ChatGPT, Perplexity, Gemini, and Claude. Each run records whether the brand is named, whether it is cited with a link, and which competitors are named instead.

## Your control panel

Three approval tiers, set in the Charter. They replace a settings form.

- **Green: the caretaker acts alone.** Reversible technical fixes with no wording change. A broken sitemap entry, a broken redirect, a valid robots.txt restored from the approved template.
- **Amber: one tap in the weekly digest.** Template changes, schema changes, internal link changes. Silence on an amber item means it expires. It does not apply.
- **Red: it stops and asks first.** Title or copy changes, page merges, page deletes, URL changes, new pages, robots or canonical template changes, any spend.

## What you will see weekly

```text
SEO Steward weekly digest: fledgetravel.com, lease day 14 of 30

Health: sitemap coverage 96 percent indexed. Critical errors 0. Bing parity 88 percent.
Shipped: 2 fixes merged. 3 gaps closed. 0 reverts.
Blocked: 1 gap parked. Console API access still missing, recheck on renewal.
Next 3: add entity schema to hub pages, fix the /food og:image, prune thin dish pages.
One decision for you: approve the new description for /press? Reply A or B.
Cost this week: [recorded in the ledger, per fix].
```

Each claim in a digest links to a crawl, a console read, or a commit. A digest asks for at most one decision.

## Approvals and safety

- **Branches only.** Fixes land on review branches. SEO Steward never merges, pushes, or deploys without your approval.
- **Consoles are read first.** Console writes, such as a sitemap submission, are listed in the run plan with a limit and a condition, and the CLI guards every write behind an explicit confirmation flag.
- **Stale data never reads green.** Console data older than 24 hours marks the site status stale. The judge closes no gap on stale data.
- **Separate powers.** The agent that makes a fix never verifies it. The checker works from console data, Bing data, and a fresh crawl, data the builder did not use. The judge rules on that data, not on model agreement.
- **Consent expires.** Approval covers one lease. Renewal re-approves the query set, re-baselines traffic, prunes pages the caretaker added, and re-checks the kit against current search behavior.
- **Rollback.** Any lease can be paused in one instruction. Fixes made under a lease can be reverted as a set, and the decision log shows what to revert and why.

## Goals you can give it

- "Fix indexing on this new site until Search Console shows excellent coverage, then hold it."
- "Hold this mature site's search health for 90 days. Tell me only when a bound breaks."
- "Close the Bing parity gap on this site. Bing has 94 pages indexed of 3,212 in the sitemap. Find out why."
- "Grow the striking-distance queries: the ones sitting at positions 4 to 20 in Search Console. One cluster, one page, at a time."
- "Get this brand cited when buyers ask ChatGPT and Perplexity about [category]. Measure it monthly, named and cited counted apart."

## Under the hood

- **Coordinator.** Owns the Charter, the lease, the plan, and the decision log. It routes work and combines results.
- **Gap scanner.** Compares each new snapshot against the Charter bounds and opens a ranked gap list. Each gap carries a cause, a live evidence URL, and a fix cost.
- **Worker.** Builds one fix on one review branch, runs the check CLI, and attaches before and after proof.
- **Independent checker.** Reruns the checks on the branch and on the live site after deploy, using console data and a fresh crawl only.
- **Judge.** Closes a gap only when the health bound passes on live data. It cannot turn a gap into a pass.

The check CLI lives in `kit/`. Its commands are `launch`, `doctor`, `drive`, `evidence`, `cleanup`, `watch`, `rank`, and `ai-check`, plus a console client for Google Search Console, Bing Webmaster, and IndexNow. Doctor fails hard on the patterns that break indexing: a robots.txt that is not a valid text file, a noindex tag on a page meant to rank, a sitemap that does not parse, a noindex URL listed in the sitemap.

## Honest limits

- SEO Steward cannot promise rank first on any query. Google, competitors, search intent, and location sit outside its control. A promise of first place would corrupt every other measure, so the proof claims health and trend, never position. The aim stays first place on your approved queries. The claim stays honest.
- It cannot call SEO excellent because an audit score or an AI grade is high. Excellence is the health bounds in the Charter, measured on console data.
- It cannot claim a change caused a traffic gain without a before period, an after period, and console data for both.
- AI citation runs are samples, not truth. Answers change with location, login, model version, and time. Direction counts over three or more monthly runs.
- Request indexing has no Google API. That button stays a browser step.

## Status

Honest status, December 4, 2026:

- Design v1 is written and approved. It is in `DESIGN.md` in this repo.
- The kit is built and proven on one real pilot: fledgetravel.com. 13 proof tests pass, and all 5 known bad cases are caught, including a live site whose robots.txt returns a 404 HTML page with a noindex tag.
- The first pilot lease, on fledgetravel.com, started December 4, 2026, for 30 days. Its Charter is in `examples/fledge-charter.md`.
- Console API wiring is built and tested against a mock console (32 tests pass). Live console numbers still need the owner's one-time credential setup per site.
- No site fix has been deployed by SEO Steward yet. The first fix batch sits on a review branch, waiting for the owner.

## FAQ

**Does SEO Steward replace an SEO agency?**
It replaces the standing work: audits, console watching, technical fixes, and reporting. Strategy calls, target queries, and copy direction stay with the owner, approved once per lease.

**What happens when it gets stuck?**
It tries a second route, then a third. After three distinct routes fail on the same gap, it parks the gap with a recheck date and the reason, and moves to the next gap. A parked gap is reported as parked, never as done.

**Can it work on a site with no code access?**
Partly. It can audit, read consoles, and report. Fixes need a repo or a CMS it may touch, named in the Charter. Without one, every fix becomes a red item for the owner.

**How do I stop it?**
Say "pause the lease on [site]". Watch runs stop, open branches stay as they are, and the decision log stays readable. Say "end the lease" to close it with a final report.

**Which sites suit it first?**
Sites where indexing is measurable in a console and fixes ship through a repo. The weaker the data, the lower the autonomy in the Charter.

## Quickstart

The kit is in `kit/`. Start with its README:

```text
kit/README.md     what the kit does, console setup, and the check CLI
kit/check.sh      launch, doctor, drive, evidence, cleanup, watch, rank, ai-check
kit/console.py    Google Search Console, Bing Webmaster, and IndexNow client
kit/PROOF.md      the proof tests and their results
examples/         a real Charter from the pilot lease
```

Run `kit/check.sh doctor` against a site. If doctor passes and the consoles read fresh, the site can hold a lease. If doctor fails, the failures are your first gap list.

## License

MIT.
