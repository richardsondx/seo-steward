# Marketing Steward: Design

Updated: December 7, 2026. Version 1 was the SEO Steward design of December 3, 2026. This version widens the scope to full marketing care. The SEO sections below stay in full, as the design of the SEO channel module.

Run: Handover Stage 1 and Stage 2, approved by Richardson. The Dec 7, 2026 widening also ran under Stage 1 and Stage 2, approved in advance.
Roles for the SEO design: Gemini 4 Neon (architecture), GPT 6.2 Astra (first principles challenger), Opus 5.5 (AI SEO strategy).
Skill: `SKILL.md` in this repo. SEO kit: `kit/` in this repo, proven on the Fledge pilot.

## Result

Marketing Steward is a goal-driven marketing agent that works one property at a time under a charter and a renewable lease.

The owner sets one business goal, with a number and a date. Marketing Steward turns the goal into sub-goals, picks the work order, and re-plans as new data arrives. It runs one loop on every channel: Perceive, Reason, Act, Learn.

SEO is the first channel and the deepest. It keeps the design in the sections below: the charter and takeover audit, the health predicate, the check CLI, and the console work. Later channels join one at a time as gated modules: GA4 and analytics, content, email and CRM, social, community and PR, and paid. Each channel starts only after its data source passes a read test and the owner approves its charter lines.

Authority runs in four tiers, A to D, mapped per channel in `SKILL.md`. Tier A acts inside the lease. Tier B waits in a review queue. Tier C reports and waits for an approval on that one action. Tier D stops. Sends, publishes, deploys, and spend always need an owner tap, and agent-run spend stays blocked.

The owner grants a lease, with a charter, for 30 or 90 days. Marketing Steward never owns a property for an unlimited time. Handover runs the single jobs inside a lease.

## Bottleneck

No agent owns a site's search health over time. Audits happen once, fixes stall, consoles go unread, and regressions ship in silence.

One live example, checked December 3, 2026: aurenlm.com/robots.txt returns a 404 HTML page that carries a noindex tag. That site has no valid robots file and no sitemap pointer. It cannot be indexed well until that passes. A caretaker with a daily tripwire catches this the day it ships. A one-time audit catches it once.

## The two stages, changed for a standing tool

### Stage 1: Charter and takeover audit

- The owner gives one line: site, plus one goal sentence.
- SEO Steward crawls the site and reads the consoles in silence, then returns a baseline: crawl health, index state, console state, known gaps.
- It returns a Charter: what maintained means for this site, health bounds, top gaps ranked, what it will touch, what it will not touch, and the money queries the owner approves for the lease.
- The owner approves or edits the Charter in plain words.

### Stage 2: Lease and standing run

- The owner picks the approval tiers once, in the Charter: green acts alone, amber batches into the weekly digest, red stops and asks.
- SEO Steward runs a first fix on a review branch, with before and after proof.
- The lease starts after the owner merges that first fix, or waives the step in writing.
- The lease renews only after a drift check and a new Charter approval.

## Health predicate, not a finish predicate

A finish predicate says: done when X is true. A site's search health does not stay done. It regresses when a template ships a bad canonical, a sitemap goes stale, or an engine changes how it crawls.

So SEO Steward uses a health predicate: bounds the site must stay inside for the whole lease. A lease ends with a renewal report, not a done claim.

Excellent indexing means these numbers, from the Opus 5.5 review:

- Sitemap coverage: 95 percent or more of submitted valid URLs indexed in Google Search Console, intentional noindex excluded.
- Zero critical errors: no 5xx on sitemap URLs, no robots block on a page meant to rank, no noindex on a page meant to rank.
- Crawl health: 90 percent or more of crawled pages return 200. Redirects under 5 percent. 404s under 2 percent.
- Freshness: new or changed key pages indexed within 7 days, by URL Inspection sample.
- Bing parity: Bing indexed count at 90 percent or more of the Google count.
- Canonical respect: 95 percent or more of sampled pages show user canonical equals Google chosen canonical.

Below those numbers, the job is technical repair, not content. Above them, indexing is excellent and ranking becomes the bottleneck.

## Architecture (Gemini 4 Neon)

### The 5 capabilities that kill it if missing

- Verified console access. Without it, the agent flies blind while reporting stale green status.
- Deterministic site truth scanner. A crawler that checks robots.txt, sitemap, canonical, index tags, status codes, and internal links against a saved baseline.
- Safe repo fix path. Review branches only, diffs and proof shown, approval before any merge or deploy.
- Ranking and indexing ledger. Daily index coverage, query positions, clicks, and impressions per URL, so progress has a number and a date.
- AI search visibility tracker. A fixed prompt set run on ChatGPT, Perplexity, Gemini, and Claude, recording mention, link, and position.

### Components and flow

- Charter: one file per site holds domain, repo, owner goals, target queries, banned changes, approval level.
- Lease: one file per site holds start date, renewal date, scope, stop conditions.
- Watcher: a scheduled job pulls console data, crawls the site, writes a daily snapshot to the ledger.
- Gap scanner: compares the snapshot to the Charter bounds, opens a ranked gap list with cause, evidence URL, fix cost.
- Worker: builds fixes on a review branch, runs the check CLI, attaches before and after proof.
- Checker: a separate agent reruns the checks, on the branch and on live after deploy, using fresh console and crawl data only.
- Judge: closes a gap only when the bound passes on live data.
- Digest: a weekly summary with green, amber, red items, fixes shipped, gaps open, ranking movement.
- SEOBeaver link: keyword volume and intent data flow in from SEOBeaver, content briefs flow out with target query, volume, and page owner.

Flow in one line: console and crawl data go to the ledger, the ledger goes to the gap scanner, the scanner goes to the worker, the worker goes to the checker, the checker goes to the judge, the judge goes to the digest.

### Check CLI

- `launch`: reads the Charter and lease, verifies repo access, console access, and SEOBeaver access, writes a launch report.
- `doctor`: checks robots.txt returns 200 as a valid text file, the sitemap returns 200 and parses, canonicals match live URLs, home page allows index. Doctor fails hard on a robots.txt with a non-200 status, an HTML content type, or a noindex tag in the response.
- `drive`: builds one fix on a review branch, runs tests, stops at the approval gate.
- `evidence`: collects live proof after deploy: status code, index tag, console index state, ranking change over time.
- `cleanup`: closes stale branches, archives old snapshots, lists leases near renewal.
- `watch`: runs the daily pull and crawl, flags an index drop over 2 percent in 24 hours as red.
- `rank`: reports tracked queries with position and change over 7 and 28 days.
- `ai-check`: runs the fixed AI prompt set and records named rate and cited rate.

### Cadence

- Lease term: 90 days, renewal review at day 75, auto pause at day 90 without owner approval. Pilot leases run 30 days.
- Daily watch: console pull and a light crawl of sitemap URLs.
- Weekly deep watch: full crawl, internal link check, schema check, Core Web Vitals pull, plus the weekly digest.
- Alert bounds: red at index coverage under 95 percent, amber at 95 to 98 percent, green at 98 percent or higher. Red at any new robots block on a money page. Red at any sitemap error.
- Biggest architecture risk: console access is the single point of failure. Tokens expire, property ownership changes, quotas block pulls. Mitigation: doctor checks credential age daily, watch marks data stale after 24 hours, the digest shows data age on line one, the judge refuses to close any gap on stale data.
- Build order: doctor and watch first, evidence and judge second, drive third, AI check fourth. A caretaker that sees clearly and proves fixes earns the right to ship fixes.

One conflict, resolved by the coordinator: Gemini put title length changes in green. The Astra fence wins. Titles are red, owner tap first, because a title change is a wording change.

## First principles challenge (GPT 6.2 Astra)

- Claim 1: Gaps are findable without the owner. Status: weak. Technical gaps are findable. Business gaps are not: which queries matter, which pages should make money, which topics to avoid. Test: blind audit against the owner's top 10 fixes, 70 percent match bar. Fence: the owner approves the money queries once per lease.
- Claim 2: A cheap oracle for "better SEO" exists. Status: false. Indexing is checkable in days, rankings move in weeks, revenue moves in months. Audit scores and AI grades are proxies that can rise while traffic falls. Fence: split the proof. Hard checks for health, trends only for rankings and traffic.
- Claim 3: Autonomous fixes are net-positive. Status: weak. Safe fixes exist, and risky fixes also look safe: rewriting titles, merging pages, changing internal links, deleting thin pages. Test per fix: can we undo it in 10 minutes, and would we notice harm within 7 days? If no to either, it is not autonomous. Fence: two tiers, wording changes never autonomous, every change logged with before and after values.
- Claim 4: Verifier independence is possible for SEO. Status: weak. A second model reading the same page shares the first model's blind spots. Fence: the checker uses data the builder did not use: Search Console, Bing Webmaster, and a fresh crawl. The judge decides on the data, not on model agreement.
- Claim 5: Ranking first is a controllable outcome. Status: false. Google controls ranking. Competitors, search intent, location, personalization, and AI answers sit outside the agent. Fence: the proof claims inputs and health, never rank position.
- Claim 6: Continuous watch beats weekly. Status: weak. Most SEO signals move slowly. Daily checks catch real emergencies: site down, accidental noindex, robots block, sitemap break. Daily ranking checks mostly create noise. Fence: two speeds. Daily cheap tripwires only, weekly deep work.

### What breaks when the lease runs for a year

- Query drift: the approved money queries go stale, and the agent optimizes last year's goals well.
- Change pile-up: hundreds of small edits, and nobody can say which one helped or hurt.
- Content bloat: the agent keeps adding pages to show progress, and the site gets thinner.
- Console debt: console warnings accumulate faster than fixes get verified.
- Trust decay: the owner stops reading reports, approvals become rubber stamps, the red fence fails in practice.
- Platform shift: Google changes AI answers or ranking rules, and the kit keeps scoring the old game.
- Fix: renewal every 90 days re-approves queries, re-baselines traffic, prunes pages the agent added, and re-checks the kit against current search behavior.

### Three claims the proof must never make

- The site ranks first, or will rank first, on any query.
- SEO is excellent because an audit score, an AI grade, or a page count is high.
- A change caused a traffic or ranking gain, without a before period, an after period, and console data for both.

## AI SEO strategy (Opus 5.5)

### Order of work

- Stage A: crawl and index health. Robots.txt returns 200, no accidental noindex, sitemap valid and submitted in both consoles, canonicals self-referencing, money pages return 200. A page that is not indexed cannot rank, and cannot be cited.
- Stage B: classic ranking. Win impressions and clicks in Google and Bing for the target queries. ChatGPT search and Copilot lean on Bing. Perplexity and Gemini lean on their own indexes plus Google signals. Ranking pages get cited far more than unranked pages.
- Stage C: AI citation visibility. Only after A and B, test whether AI answers name the brand for category questions. Citations are a lagging effect of authority and ranking, not a separate channel.
- Gate rule: the agent reports no AI progress while Stage A has any critical fail.

### Measuring AI visibility honestly

- A fixed battery: 15 fixed questions, same wording, 4 engines: ChatGPT, Perplexity, Gemini, Claude.
- Three fields per answer: brand named yes or no, brand cited with a link yes or no, competitors named.
- Citation rate is cited answers divided by total answers, reported per engine and total. Named and cited count apart: a mention without a link drives no traffic.
- Run monthly, not daily. Store raw answers so a later run can be checked.
- Limits: answers change with location, login, model version, and time, so one run is a sample, not truth. Claude and Gemini often answer from memory, not live search. 15 questions cannot prove market share. Direction counts over 3 or more runs.

### What moves AI mentions, and what is folklore

What works:

- One clear page per intent that answers the question fully, with original data, prices, dates, or examples competitors do not have.
- Consistent entity facts everywhere: same brand name, same description, same facts on the site, business profiles, and directories.
- Citations from other trusted sites: reviews, comparisons, lists, local press. Third party proof moves mentions more than your own pages.
- Clean structure: descriptive headings as questions, short answer first, then detail. Extractable answers get quoted.
- Schema that matches visible content: Organization, Product, FAQPage, Article, BreadcrumbList. It helps only if the facts are already strong.
- AI crawlers allowed where you want citations.

Folklore, named and skipped:

- llms.txt as a ranking lever. No major engine confirms it drives citations. Add it if cheap, expect nothing.
- FAQ schema on every page to force AI answers. Duplicated or hidden FAQ is ignored and can be flagged.
- Keyword stuffing for AI, or sections written "for ChatGPT". Engines detect and discount it.
- Mass AI content at scale. It dilutes authority and risks a spam action.
- Bought mentions on low quality listicles. Short spike, long term trust loss.

### Keyword strategy

- Start from Search Console, not volume alone: queries at positions 4 to 20 with real impressions are striking distance. A small push often moves them to page 1.
- Use SEOBeaver volumes to size and sort. Keep a striking-distance query only if volume and intent justify the work.
- Cluster by intent, one cluster per page: informational, commercial, transactional. Never mix intents on one page.
- Build clusters around one head term and 5 to 15 close variants. One keyword per page causes thin duplicates.
- Check Bing separately. Bing rewards exact match titles and older authority signals more, and Bing wins feed Copilot visibility.
- Kill list each quarter: pages with impressions but zero clicks after position improves, and pages with no impressions after 90 days. Merge or cut them.
- A large sitemap with weak clusters is a consolidation job before it is a writing job.

## First proof run

- Site: fledgetravel.com, because it has a live console, a 3,212 URL sitemap, and a known gap list from an October 2026 audit to recheck against.
- Lease: 30 days, review branches only, no deploy without the owner.
- Bars: blind audit match with owner top fixes at 70 percent or more, revert rate 0 in the pilot, owner time at 30 minutes per week or less, health bounds in the Charter.
- Result so far: the kit passed its proof on live data, 13 tests, all 5 known bad cases caught. The first fix batch sits on a review branch. Console numbers wait on the owner's one-time credential setup.

## Gaps

- Live console data needs a credential per console per owner. The CLI is built and mock-tested. The live read is queued behind that setup.
- The AI battery has run once as a baseline, on Fledge in October 2026. A trend needs 3 monthly runs.
- Continuous watch stays unproven. Default is daily tripwires plus weekly deep work.

## Cost and envelope for the design run

- Cost: $0 in tool spend recorded, inside the $2 hard cap.
- Allowed: design only, in the run workspace folder.
- Blocked: site changes, console submissions, deploys, contact.
