# ICP step 2: Research (free)

Look the brand up before asking anything, so each question carries options
specific to it. **Free only. Spend no Apollo credits.** Stop early when the
answer is clear. Budget: 6 web fetches, 2 web searches, 16 Apollo calls.

## 0. Reuse the engine's brand research

The zepapay-gtm brand step ("Understand the brand") saves what it found to
`gtm-runs/_brands/<brand>.md` in the work folder, and the buyer type the rep
picked to `gtm-runs/<list>/buyer_type.md`. If the brand file is there and
less than 30 days old (its "Researched" date), read it first and skip rows
1 to 4 below for anything it already answers: what the brand sells, who it
serves, problems, proof, competitors and limits, each with its source. A
picked `buyer_type.md` is the Recommended answer to the buyers question.
Say so in one bullet ("Research: reused the brand step's profile of 3 Dec").
Do not write to either file: they belong to the engine.

## 1. The budget, in this order

| # | Action | Tool | Limit | Feeds |
|---|---|---|---|---|
| 1 | Read the home page | WebFetch | 1 | what it does, lead feature options, promo, CTA URLs |
| 2 | Read up to 4 linked pages: about, product or features, pricing, partners or contact | WebFetch | 4 | segments named on the site, proof facts with URLs, forms and booking links |
| 3 | Search the brand name + "news" or "launch" | WebSearch | 1 | proof facts, launch dates |
| 4 | Search 2-3 competitors ("<what it does> alternatives") | WebSearch | 1 | lookalike seeds, leave-outs (directories) |
| 5 | Read `highrisk-cold-email/references/brands.md` (Glob `**/highrisk-cold-email/**/references/brands.md` under `~/.claude/plugins`) | Read | 1 | `brand.email_skill_status`: active, not_cold_email, unknown |
| 6 | Pick the pack (rule below) | local | n/a | segments, ladders, signals |
| 7 | If Apollo is connected: look up the brand's own domain | `apollo_organizations_lookup` | 1 | its Apollo id, for the exclusions |
| 8 | Self-test the `to_verify` params the draft will use (section 3) | `apollo_mixed_people_api_search`, per_page 1 | up to 6 | `apollo.param_checks` |
| 9 | Counts: up to 3 candidate segments, then regions for the top one (6 labels) | `apollo_mixed_people_api_search`, per_page 1, read `total_entries` | up to 9 | counts in the Buyers, Regions and Size options |

Never call `apollo_mixed_companies_search`, `apollo_people_bulk_match`, any
`apollo_agent_*` tool, or anything that creates lists, contacts or accounts.

If the rep's own words or a pasted brief already answer a row, skip it.

## 2. Pick the pack

Count the distinct `applies_when.terms` of each pack found on the home page and
linked pages (case-insensitive). Use the pack with the most hits if it has at
least 3 distinct specific terms (`min_hits`); otherwise `generic`. Generic words such as "merchant", "gateway" or "payment" alone never pick a pack. A brand found in `brands.md`, or a brief that names a
payments vertical, picks `payments` directly. Say which pack and why in one
bullet, in plain words ("payments pack: the site mentions acquiring, payfacs and card issuing"), not a count.

## 3. Counts and self-tests

Counts use the engine's method (the zepapay-gtm plugin's `flows/research-market.md`): keyword
tags from the segment, the titles of the recommended ladder,
`include_similar_titles: false`, `organization_num_employees_ranges` from the
recommended size. They are senior people at matching companies, labelled
"Apollo estimate". Never present the size of a company list as known.

Self-test protocol (`data/apollo-params.json`): run the same people search with
and without the param, per_page 1, and compare `total_entries`. Equal means
`ignored`. Record `apollo.param_checks[param] = {result, date}`. If
`q_organization_keyword_tags` is ignored on people search, show no counts and say
"Apollo counts unavailable" in the options. Without Apollo, skip rows 7 to 9 and
say so.

## 4. Output (kept in memory, then `research.md` on save)

```
research = {what_it_does_candidates[], lead_feature_candidates[], segments_named[],
  proof_facts[{text,url}], promo_found, cta_urls[], competitors[{name,url}], pack,
  email_skill_status, apollo: {connected, own_org_id, param_checks, counts}}
```

`research.md` holds company-level public facts with URLs. **No people.** Never
write a fact you did not read on a page.

Run `icp.py claims-precheck "<promo text>"` on any promo found.

## 5. Reply (5-8 bullets, then the next-step question)

```
ICP step 2 of 5: Research. Done.

- Site: invoicing software for small accountancies; a free trial is offered
- Industry pack: generic (no specific industry terms found)
- Email skill: does not know this brand yet (pre-run check needed)
- Apollo: connected; the keyword filter on people search works; ~3,900 senior people at matching firms (estimate)
- Proof found: no sourced facts; lookalike source suggested by the site: none

[question tool: "What should we do after the research?" (ns.research)
 1. Start the questions (Recommended): <200-300 characters of context>
 2. Switch quick or advanced: <200-300 characters of context>
 3. Fix the research first: <200-300 characters of context>]
```

Close with `ns.research` from `questions/next-steps.json`. In Claude chat, print
the same options as a numbered list with the same context text.

In refine mode, research only checks what could have changed (the site, the pack,
data review dates) and the reply says so.
