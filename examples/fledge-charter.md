> A real charter from the Fledge pilot lease, site facts only, no credentials.
> This lease is the SEO pilot lease under Marketing Steward. It started as the SEO Steward pilot on Dec 4, 2026, and it now runs as the SEO channel of Marketing Steward.

# Fledge charter v01
Site: https://fledgetravel.com
Source repo: ~/workspace/fledge/site/ (Next.js static export, Netlify)
Owner: Richardson Dackam
Caretaker: Marketing Steward, SEO channel, pilot lease
Date: Dec 3, 2026
Predicate: pred-seo-steward-fledge-v01 (Stage 1 package section 3)

## What maintained means for this site
- Every page meant to rank stays crawlable, indexable, and listed in the sitemap.
- No page meant to rank carries noindex, a robots block, or a wrong canonical.
- Search Console and Bing Webmaster stay verified, with the sitemap submitted and read.
- The weekly digest reports health, fixes shipped, gaps open, and ranking trend on the approved query set.
- The AI battery runs monthly. Named rate and cited rate stay apart.

## Health bounds for the lease
- Sitemap coverage: 95 percent or more of submitted valid URLs indexed in Search Console, intentional noindex excluded.
- Zero critical errors: no 5xx on sitemap URLs, no robots block on a page meant to rank, no noindex on a page meant to rank.
- Crawl health: 90 percent or more of crawled pages return 200. Redirects under 5 percent. 404s under 2 percent.
- Freshness: new or changed key pages indexed within 7 days, by URL Inspection sample.
- Bing parity: Bing indexed count at 90 percent or more of the Google count.
- Canonical respect: 95 percent or more of sampled pages show user canonical equals Google chosen canonical.

## Touch list
- Green, caretaker acts alone: reversible technical fixes with no wording change. Broken sitemap entry, broken redirect, valid robots.txt restored from the approved template.
- Amber, one tap in the weekly digest: template changes, schema changes, internal link changes.
- Red, stop and ask first: title or copy changes, page merges, page deletes, URL changes, new pages, robots or canonical template changes, any spend.

## No-touch list
- No merge, push, or deploy without a separate owner approval.
- No DNS change.
- No change to the deliberate noindex set without an owner call: /travel-index, /stays, /search, the /sitemap page, /food-embed. The Travel Index stays noindex per the owner call of Oct 23, 2026.
- No invented facts, prices, or dates in any page work. Source data lives in lib/ in the repo.

## Query set
- Owner approves the money queries once per lease. Status: not yet approved, this is a lease start blocker.
- Candidate source, not yet approved: Search Console queries at positions 4 to 20, sized by SEOBeaver volume, plus the targets in ~/workspace/fledge/seo-launch/page-index.csv.

## Lease terms for the pilot
- Pilot lease: 30 days. It starts only after Richardson merges the first green fix or waives that step in writing.
- Cadence: daily tripwires, weekly deep work and digest, monthly AI battery.
- Cost cap: $5 per weekly lease run, hard.
- Owner time bar: 30 minutes per week or less.
- Renewal: re-approve the query set, re-baseline traffic, prune pages the caretaker added, re-check the kit against current search behavior.
