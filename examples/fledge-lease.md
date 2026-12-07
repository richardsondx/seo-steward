> A real lease from the Fledge pilot lease, site facts only, no credentials.
> This lease is the SEO pilot lease under Marketing Steward. It started as the SEO Steward pilot on Dec 4, 2026, and it now runs as the SEO channel of Marketing Steward.

# Fledge pilot lease v01, SEO channel under Marketing Steward
Site: https://fledgetravel.com
Owner: Richardson Dackam
Caretaker: Marketing Steward, SEO channel
Predicate: pred-seo-steward-fledge-v01 (Stage 1 package v01, sections 3 and 5)
Charter: charter-v01.md in this folder

## Term
- Lease start: Dec 4, 2026, the day Richardson approved fix batch 01 and the lease start in chat
- Lease end: Jan 3, 2027 (30 days)
- Renewal review: Dec 29, 2026
- First fix batch: branch seo-steward/fix-batch-01, three commits, local only. No merge, no push, no deploy under this lease paperwork. Deploy needs a separate owner approval after the owner reviews the branch.

## Health bounds (Stage 1 section 3, copied)
A lease is healthy when all of these hold, checked on live data:
- Sitemap coverage: 95 percent or more of submitted valid URLs indexed in Google Search Console, intentional noindex excluded.
- Zero critical errors: no 5xx on sitemap URLs, no robots block on a page meant to rank, no noindex on a page meant to rank.
- Crawl health: 90 percent or more of crawled pages return 200. Redirects under 5 percent. 404s under 2 percent.
- Freshness: new or changed key pages indexed within 7 days, by URL Inspection sample.
- Bing parity: Bing indexed count at 90 percent or more of the Google count.
- Canonical respect: 95 percent or more of sampled pages show user canonical equals Google chosen canonical.
- AI battery: one fixed question set per site, run monthly on ChatGPT, Perplexity, Gemini, and Claude. Named rate and cited rate reported apart. No pass claim from one run. Direction counts over 3 runs.
- Rankings: reported as trends on the approved query set only. No rank claim is a pass condition.
Claims this lease must never make:
- The site ranks first, or will rank first, on any query.
- SEO is excellent because an audit score or an AI grade is high.
- A change caused a traffic gain without a before period, an after period, and console data for both.

## Approval tiers (Stage 1 section 5, copied)
- Green, caretaker acts alone: reversible technical fixes with no wording change. Fix a broken sitemap entry, fix a broken redirect, restore a valid robots.txt from the approved template.
- Amber, batched into the weekly digest for one tap: template changes, schema changes, internal link changes.
- Red, stops and asks first: title or copy changes, page merges, page deletes, URL changes, new pages, robots or canonical template changes, any spend.
- Data staleness rule: console data older than 24 hours marks the site status stale. No gap closes on stale data.

## Cadence
- Daily tripwires: uptime, robots, noindex, sitemap fetch, index coverage drop.
- Weekly deep work and digest.
- Weekly digest day: Friday.
- Monthly AI battery.
- Cost cap: $5 per weekly lease run, hard.
- Owner time bar: 30 minutes per week or less.

## Query set
- Status: PENDING owner approval.
- The owner approves the money queries once per lease. No queries are approved yet, and none are invented here.
- Candidate striking-distance queries can only be listed from console data. No console data exists in the run folder yet (baseline U3 is a gap), so this section stays pending until console access lands and the owner approves the set.
- Until the set is approved, the caretaker reports health only, with no ranking trend claims.

## Tracked lease items
- Bing parity gap: Bing indexed 94 pages of 3,212 sitemap URLs, measured Dec 3, 2026 in Bing Webmaster. The health bound is Bing at 90 percent or more of the Google count, and the Google count is still unknown, so parity cannot be scored yet. Tracked weekly once console and API access land.
- Console access: Google Search Console and Bing Webmaster numbers are still a gap (Gap 1 in gaps-v01.md). Bing Webmaster is connected in the owner browser, sitemap Success, 3.2K URLs discovered. The Bing API key was generated in the owner browser on Dec 3, 2026 and still needs to be pasted into secure storage by the owner before CLI pulls work.
- Fix batch 01 proof: fixes are proven in the built output only. Live pages change only after deploy approval, a branch review, and a merge, none of which this lease authorizes on its own.

## Renewal
- Renewal review on Dec 29, 2026 covers: re-approve the query set, re-baseline traffic, prune any pages the caretaker added, re-check the kit against current search behavior, and score the health bounds above on live data.
