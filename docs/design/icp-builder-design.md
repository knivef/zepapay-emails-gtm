# ICP Builder: design

Author: Oracle (Chief Strategist), Lodestar Syndicate. Date: 2026-12-10.
Status: design for Forge to build. Binding inputs: `docs/plan.md` (the user's 9
decisions), the reps' briefs (ApeCard draft, RampMatch v1, RampMatch v3), the
two research ledgers, and the `zepapay-gtm` engine (defaults v8).

Companion files:
- `docs/design/question-banks.md`: every question, every option text, templates.
- `docs/design/profile-schema.md`: `profile.json` JSON Schema, the RampMatch v3
  example, `local.json`, required fields by mode.

Source keys used below: **FW-Sn** = `icp-frameworks-ledger.md` source n;
**PA §n** = `payments-icp-apollo-ledger.md` section n; **v3 / v1 / ApeCard** =
the reps' briefs; **ENG <file>** = the zepapay-gtm engine; **HCE** =
`highrisk-cold-email` references; **D1-D9** = the user's decisions in plan.md.

---

## 0. Decision index (one line each)

| # | Decision | Reason | Source |
|---|---|---|---|
| 1 | One skill folder `skills/icp-builder/`, five flows, JSON data, one stdlib Python script | Sales reps have no PyYAML; the engine already ships stdlib scripts | ENG scripts/leads.py |
| 2 | All machine files are JSON, never YAML | Python stdlib reads JSON; nothing to install | design |
| 3 | `apollo` blocks are compiled from the rest of the profile by `icp.py build-apollo`, never edited by hand | One truth; the brief and the Apollo filters cannot drift apart | D3 |
| 4 | The brief and run prompt are rendered by `icp.py render` from templates | "Rendered from the profile, never the other way round" | D3 |
| 5 | Five ICP steps, header `ICP step N of 5: <name>.`, one step per reply, three numbered replies | Same reply shape as the engine, with a prefix that cannot be confused with engine steps 1-9 | ENG SKILL.md |
| 6 | Research before the first question, free only, budget 6 web fetches + 2 web searches + 16 Apollo calls | Lets each MCQ carry brand-specific options; free keeps it consistent with the engine's credit rule | D3, ENG research-market.md |
| 7 | Quick = 6 content questions + 1 defaults confirmation (7 MCQs), in 3 tool calls | Inside the user's 5-7; signals and exclusions are defaulted, as FW §9 suggested | FW §9, plan "Team defaults" |
| 8 | Advanced = 39 questions in 10 rounds of at most 4, ordered so no question depends on another in its own round | Within 25-40; no re-asking because of dependencies inside one round | design |
| 9 | Every option description 200-300 characters, checked by `icp.py check-options` before every question tool call | The user's rule; the script makes it a gate rather than a habit | TEAM.md rule 2 |
| 10 | Pack format = JSON with segments, role ladders, signals, leave-outs, facets, quick fallbacks; `payments` and `generic` ship | Industry-agnostic core (D5); payments first | D5 |
| 11 | Region labels expand from `data/regions.json` to Apollo country strings, at build time, into the profile | Apollo has no region tokens | PA §1 |
| 12 | Hard and soft country tiers, each entry with `status: verified|to_verify`; FATF grey list ships `to_verify` and applied | D6, D8; soft entries are excluded by default even while unverified, because excluding is the safe error | D6, D8 |
| 13 | Consent by region in `data/consent.json`: Canada soft-excluded, US and UK limited companies open, others need a logged legitimate-interest note, flagged for counsel above 500 leads per region per run | D7; 500 matches the split size both briefs use | D7, v3, ApeCard |
| 14 | Parameters Apollo does not document for a given tool are marked `to_verify` and self-tested for free during research; failures fall back to post-filters | `q_organization_keyword_tags` on people search and several params on the free lookup are unverified | PA §0, §1 |
| 15 | Role changes are stored as `people.categories_mode` and surfaced as "RULES FOR THIS RUN ONLY", never written to `defaults.md` or `my-rules.md` | D9 and the v3 brief's own wording | D9, v3 |
| 16 | Fit score 0-100 = fit 75 (buyer type 40, size 20, region 15) + timing 25; tiers A/B/C | Clay's fit-vs-intent split and Rework's A/B/C; weights are ours, labelled as such | FW-S3, S9, S23 |
| 17 | Completeness = 32 checks that make up the "v3 bar" + 2 extras (pains, triggers); 13 checks are blockers for export | The v3 table in plan.md, turned into checks | plan.md, v3 |
| 18 | Refine: below 100 delivered per segment no rate-based change; 100-749 directional; 750+ comparisons allowed; one variable per segment per version | Rework's sample-size maths | FW-S23 |
| 19 | Versions are integers (v1, v2, v3), matching the reps' own vocabulary; git is the version store, no snapshot copies | Reps already say "v3"; copies drift | v1/v3, D2 |
| 20 | No personal data in `icp-profiles/`: sender names, mailbox addresses and test recipients live in git-ignored `local.json` (pending user question Q1) | D2 says "no personal data" | D2 |
| 21 | The skill never spends credits, never creates anything in Apollo, Smartlead or Notion, and never commits without the rep's yes; it never pushes | The engine's lines not to cross, applied to a planning skill | ENG SKILL.md |
| 22 | No Notion log rows from the ICP builder while standalone; the profile version appears in the engine's version release after the hook | The log's Step and Tag values are fixed; adding values needs the user | ENG log.md |
| 23 | One profile per brand: `icp-profiles/<brand>/profile.json`. A second audience later becomes a second brand folder by explicit user request | Matches D2's path; segments already cover several buyer types | D2 |
| 24 | Pre-run conflicts with `highrisk-cold-email` (brand status, 2 vs 3 contacts, link in email 1, % in promos) are shown as open items in the brief, not resolved by the profile | The email skill owns claims and brands | ENG write-emails.md, HCE |

---

## 1. Skill architecture

### 1.1 File tree

```
skills/icp-builder/
  SKILL.md                         # under 300 lines (outline in 2.6)
  flows/
    start.md                       # ICP step 1: brand + mode entry question
    research-brand.md              # ICP step 2: free research, pack pick, option pre-fill, Apollo self-tests
    quick.md                       # ICP step 3 (quick): 2 rounds + defaults screen
    advanced.md                    # ICP step 3 (advanced): 10 rounds
    refine.md                      # ICP step 3 (refine): inputs, rules, 2 rounds
    review.md                      # ICP step 4: build-apollo, validate, score, render brief, show gaps
    export.md                      # ICP step 5: save files, git commit on yes, hand off run prompt
  questions/
    entry.json                     # Q0 brand, Q00 mode
    quick.json                     # 7 questions (question-banks.md §2)
    advanced.json                  # 39 questions (question-banks.md §3)
    refine.json                    # 6 questions (question-banks.md §4)
    option-rules.md                # how runtime options are built and length-fixed (question-banks.md §1)
  packs/
    README.md                      # pack format (section 5.1 of this doc)
    payments.json                  # first industry pack (section 5.2)
    generic.json                   # fallback pack (section 5.3)
  schema/
    profile.schema.json            # profile-schema.md §2
    local.schema.json              # profile-schema.md §4
  data/
    regions.json                   # region label -> Apollo country strings + anchor timezone (section 6.1)
    exclusions.json                # hard/soft tiers, status verified|to_verify (section 6.2)
    consent.json                   # consent rules by region (section 6.3)
    blackouts.json                 # recurring send blackouts (section 6.4)
    engine-defaults.json           # snapshot of zepapay-gtm defaults.md v8 values (section 6.5)
    apollo-params.json             # allowed params, tool, documented?, cost, verify status (section 6.6)
    scoring.json                   # fit rubric weights and tier cutoffs (section 7.1)
    completeness.json              # the 32 + 2 checks (section 7.2)
    claims-precheck.json           # patterns for the promo/proof/pain pre-check (section 6.7)
  templates/
    brief.md.tmpl                  # rep-readable brief (section 9.3)
    run-prompt.md.tmpl             # paste-ready zepapay-gtm prompt (section 9.4)
    changelog-entry.md.tmpl        # one CHANGELOG.md entry (section 8.5)
  examples/
    rampmatch/profile.json         # RampMatch v3 re-expressed (profile-schema.md §3)
    rampmatch/brief.md             # rendered by icp.py render
    rampmatch/run-prompt.md        # rendered by icp.py render
  scripts/
    icp.py                         # stdlib only, Python 3.9+ (section 10)
  evals/
    <6 cases>/prompt.md, case.yaml, graders/*.md   (section 11)
```

Profiles live outside the skill, at the repo root:

```
icp-profiles/
  <brand>/                   # brand slug: lowercase, letters and digits only ("ApeCard" -> apecard)
    profile.json             # the primary artifact
    brief.md                 # rendered
    run-prompt.md            # rendered
    CHANGELOG.md             # rendered from meta.changelog
    research.md              # company-level public facts found in ICP step 2, with URLs; no people
    local.json               # git-ignored: sender names, mailbox addresses, test recipients
```

Forge adds `icp-profiles/*/local.json` and `gtm-runs/` to the repo `.gitignore`.

### 1.2 Why this shape

| Choice | Reason | Source |
|---|---|---|
| Flows split by ICP step, not by topic | The engine's pattern: work out the step, read one file | ENG SKILL.md |
| Question banks as data, not prose in flows | The script can check option lengths; flows stay short | TEAM.md rule 2 |
| Packs separate from banks | Banks are generic (D5); packs carry industry vocabulary | D5 |
| Data files carry dates and status | Lists change: the FATF plenary meets three times a year, the EU adds packages | PA §4 |
| `examples/rampmatch` | It is the v3 quality bar; evals and Forge both compare against it | plan.md |

---

## 2. The run flow

### 2.1 The five ICP steps

| ICP step | Name | Flow file | What happens | Ends with |
|---|---|---|---|---|
| 1 | Brand and mode | `flows/start.md` | Work out the brand and mode from the rep's message. Ask only what is missing (Q0 brand, Q00 mode) in one tool call | Question tool |
| 2 | Research | `flows/research-brand.md` | Free research, pack choice, Apollo self-tests and counts, pre-filled recommendations. Report the findings in 5-8 bullets | 3 numbered replies |
| 3 | Questions | `quick.md` / `advanced.md` / `refine.md` | Question rounds (at most 4 per tool call). Quick ends with the defaults screen | Question tool per round |
| 4 | Review | `flows/review.md` | `build-apollo`, `validate`, `diff-defaults`, `score`, `render`. Show the brief summary, completeness, blockers, open items | 3 numbered replies |
| 5 | Save and hand off | `flows/export.md` | Write files, show the git diff summary, commit on the rep's yes, give the run prompt | 3 numbered replies |

Header line: `ICP step 3 of 5: Quick questions, round 1 of 2.` Each question round
is one reply (one tool call). Steps 2, 4 and 5 are one reply each.

### 2.2 ICP step 1: entry

1. Parse the rep's message for: brand name, website, mode words ("quick",
   "advanced", "refine", "update", "results"), and an attached or pasted brief.
2. Look for `icp-profiles/<slug>/profile.json`.
3. Ask only the missing pieces, in **one** question tool call:
   - **Q0 Brand** (header `Brand`), asked only if no brand was named. Options are built at runtime: existing profiles, newest first, then
     active brands from HCE `references/brands.md`, up to 4. A new brand is entered through "Other"
     (name and website). Static fallback: ApeCard, RampMatch. Texts are in question-banks.md §2.0.
   - **Q00 Mode** (header `Mode`), asked only if no mode was named. Recommended option: Refine if a profile
     exists, otherwise Quick.
4. If the rep pasted a brief (like v1 or v3), mode becomes **import**: parse it
   into a profile draft, then run Quick mode but ask only the questions whose fields
   the brief left empty. The defaults screen still runs. Source answers are
   recorded as `{"q": "<id>", "choice": "from_brief"}`.
5. If the website is missing for a new brand, ask for it through Q0's Other.
   Without a website, research falls back to the rep's own words and the static
   options. Say so in the step 2 report.

### 2.3 ICP step 2: research, free (`flows/research-brand.md`)

Budget, in this order. Stop early when the answer is clear.

| # | Action | Tool | Limit | Feeds |
|---|---|---|---|---|
| 1 | Read the home page | WebFetch | 1 | what_it_does, lead feature options, promo, CTA URLs |
| 2 | Read up to 4 linked pages: about, product or features, pricing, partners or contact | WebFetch | 4 | segments named on the site, proof facts with URLs, forms and booking links |
| 3 | Search the brand name + "news" or "launch" | WebSearch | 1 | proof facts, launch dates |
| 4 | Search for 2-3 competitors ("<what it does> alternatives") | WebSearch | 1 | lookalike seeds, leave-outs (directories) |
| 5 | Read HCE `references/brands.md` (Glob `**/highrisk-cold-email/**/references/brands.md` under `~/.claude/plugins`) | Read | 1 | `brand.email_skill_status`: active, not_cold_email, unknown |
| 6 | Pick the pack (rule below) | local | n/a | which segments, ladders and signals feed the options |
| 7 | If Apollo is connected: look up the brand's own domain | `apollo_organizations_lookup` | 1 | its Apollo id, which goes into the exclusions |
| 8 | Apollo self-test of `to_verify` params the draft profile will use (rule in 6.6) | `apollo_mixed_people_api_search` per_page 1, or the lookup page-1 ids | up to 6 | `apollo.param_checks` |
| 9 | Apollo counts: candidate segments (up to 3), then regions for the top segment (6 labels) | `apollo_mixed_people_api_search`, per_page 1, `total_entries` | up to 9 | count lines in the Buyers, Regions and Size options |

Never call `apollo_mixed_companies_search`, `apollo_people_bulk_match`, any
`apollo_agent_*` tool, or anything that creates lists, contacts or accounts.

**Pack pick rule:** count the distinct `applies_when.terms` of each pack found
in the home page and linked pages (case-insensitive). Use the pack with the most
hits if it has 3 or more. Otherwise use `generic`. A brand found in HCE
`brands.md`, or a brief that names a payments vertical, picks `payments`
directly. The step 2 report says which pack was picked and why in one bullet.

**Counts:** the same method as ENG `research-market.md`: keyword tags from
the segment, the titles of the recommended ladder, `include_similar_titles:
false`, `organization_num_employees_ranges` from the recommended size. Counts
are senior people at matching companies, labelled "Apollo estimate". If
self-test 8 shows `q_organization_keyword_tags` is ignored on people search,
show no counts and say "Apollo counts unavailable" in the options. Do not
present the size of a company list as known.

**Output of step 2** (in memory, plus `research.md` on save):
`research = {what_it_does_candidates[], lead_feature_candidates[], segments_named[], proof_facts[{text,url}], promo_found, cta_urls[], competitors[{name,url}], pack, email_skill_status, apollo: {connected, own_org_id, param_checks, counts}}`.

Report shape (example):

```
ICP step 2 of 5: Research. Done.

- Site: directory that connects merchants to PSPs; free listing offered
- Pack: payments (9 terms matched)
- Email skill: does not know RampMatch yet (pre-run check needed)
- Apollo: connected; keyword filter on people search works; ~3,900 senior people at PSPs and payfacs worldwide (estimate)
- Proof found: 0 sourced facts; lookalike source suggested by the site: none

Reply with a number:
1. Start the 6 quick questions (Recommended)
2. Switch to advanced setup
3. Fix something in the research first
```

### 2.4 How options are built: runtime vs static

Every question in a bank has `options_source` set to one of five values.

| `options_source` | Built from | Example questions | When the source is missing |
|---|---|---|---|
| `static` | Fixed text in the bank | per company, credit cap, run type | n/a |
| `static_ranked` | Fixed text. Which option is Recommended is decided at runtime | Size, Segment by, Sequence | Bank order |
| `pack` | The pack's segments, ladders, signals, leave-outs and facets, ranked by research | Buyers, Roles, Signals, Leave out | Pack `quick_fallback` texts |
| `research` | Website phrases, URLs found, promo found | Offer, Promo, CTA, What | Static fallback in the bank |
| `profile` | The saved profile (refine) | refine questions | n/a (refine needs a profile) |

**Recommended option, precedence** (first that applies): the rep's
existing profile value (refine) > what the rep wrote in this chat or a pasted
brief > website evidence > Apollo counts > pack default > engine default.

**Runtime description template** (every runtime option):
`<What it means for this brand, in the site's own words where possible>. <What it sets, or "Becomes a run-only rule">. <Evidence: "Site: /partners", "Apollo: ~1,200 people (estimate)">. <Trade-off>.`

**Length fixing** (before every tool call, `icp.py check-options -` on the
payload; without Bash, count by hand):
- Under 200 characters: add to the trade-off clause.
- Over 300 characters: drop the evidence clause first, then shorten the meaning clause. Never cut the trade-off.
- Labels are at most 5 words. The Recommended option comes first, with " (Recommended)" at the end of its label.
- 2-4 options. "Other" is added by the question tool, so never write an "Other" option.

**"Other" answers:** stored verbatim in `meta.source_answers[].other_text`.
The model maps the text to fields, and the next reply's first bullet echoes the
mapping ("Other: 'orchestration only' -> segment `orchestration`"). If the text
cannot become an Apollo parameter, it is stored in `targeting.manual_checks[]`
and shown in the brief as "manual check". Source: Rework's "searchable or flagged" test (FW-S23).

### 2.5 Question tool vs plain chat

- Claude Code: use the question tool (AskUserQuestion). Up to 4 questions per call, a header of 12 characters or fewer, 2-4 options, `multiSelect` where the bank says so.
- No question tool (Claude chat): render the same round as numbered MCQ text, one question per block, with options A-D and "or type your own". The rep answers like "1B 2A 3C".

### 2.6 SKILL.md outline (Forge writes, under 300 lines)

| Section | Lines (approx.) | Content |
|---|---|---|
| Frontmatter | 4 | `name: icp-builder`; description: "Builds and refines a brand's ideal customer profile and full run brief for ZepaPay's outbound engine, in a quick (6 questions + defaults) or advanced (39 questions) multiple-choice walkthrough, and saves an Apollo-ready profile.json, a rep brief and a paste-ready zepapay-gtm run prompt under icp-profiles/<brand>/. Use when a rep asks to define, build, update or refine an ICP, a target profile, a run brief or 'who should we target' for a brand, pastes a brief like the RampMatch one, or shares campaign results to learn from." |
| What it does | 10 | Two modes plus refine and import; output files; works with zepapay-gtm |
| Fixed rules | 25 | Verbatim below |
| How to talk to the rep | 30 | Header line, bullets, numbers first, MCQ rules, three replies, one step per reply; example reply (2.3) |
| The steps | 20 | Table 2.1 |
| Where to start | 15 | Message -> step: "build/define ICP" -> 1; "update/refine/results" -> 1 with Refine recommended; pasted brief -> import; "give me the run prompt" -> 4 then 5 with the existing profile |
| Files | 20 | Where profiles live, local.json, what the script does (one line per subcommand) |
| Packs | 10 | How a pack is picked; payments and generic |
| Precedence with the engine | 12 | Section 9.6 |
| Lines not to cross | 15 | Fixed rules, short form |

**Fixed rules text** (Forge copies verbatim):

1. **Free only.** Never spend Apollo credits. Use only `apollo_organizations_lookup` and `apollo_mixed_people_api_search` (per_page 1 for counts). Credits belong to the zepapay-gtm run, which asks for them.
2. **Read-only everywhere.** Create nothing in Apollo, Smartlead or Notion: no lists, accounts, contacts, campaigns or log rows.
3. **No personal data in git.** `icp-profiles/` never holds lead names, lead emails or the team's own names and addresses. Those go in `local.json`, which git ignores.
4. **Claims rules.** Pains, proof, promo and CTA text pass `icp.py claims-precheck`. A hit is shown to the rep with compliant wording. The `highrisk-cold-email` skill has the final word.
5. **The engine's Fixed rules win.** A profile cannot contain a value that breaks them (credits without a named yes, starting or scheduling campaigns, attaching mailboxes, skipping the log, claims). `icp.py validate` rejects such a profile.
6. **Never edit zepapay-gtm's `defaults.md` or the rep's `my-rules.md`.** Differences become "RULES FOR THIS RUN ONLY" in the run prompt.
7. **Hard-tier countries cannot be lifted.** A soft-tier lift needs a reason, which is logged in the profile.
8. **Every question is multiple choice**: 2-4 options, Recommended first, 200-300 characters of context each, with "Other" available.
9. **Git:** commit only after the rep says yes, on the current branch, and never push.

### 2.7 Quick mode sequence (`flows/quick.md`)

1. Round 1 (one tool call): Q1 Offer, Q2 Buyers, Q3 Size, Q4 Regions.
   - If the Q1 answer changes *what the brand sells* (not only the lead feature), rebuild the Q2-Q4 options and re-ask them before round 2.
2. Round 2 (one tool call): Q5 Roles, Q6 Emails.
3. Defaults screen (one reply): show a table of every defaulted field (question-banks.md §2.8), with the value, a few words on the source, and any conflict flag. Then Q7 Defaults in the same reply.
   - Q7 "Change a few" -> Q7b (multiSelect, which groups) -> ask only the advanced questions behind the chosen groups, in rounds of up to 4 -> back to the defaults screen.
   - Q7 "Full advanced setup" -> `advanced.md`, skipping the questions already answered.
4. Go to ICP step 4.

### 2.8 Advanced mode sequence (`flows/advanced.md`)

Rounds R1-R10 as listed in question-banks.md §3. Skip any question whose
field is already set by quick answers or an import, unless the rep chose
"Full advanced setup" from a refine. After R5 and after R10, show a
one-line progress note in the round's header: "ICP step 3 of 5: Advanced,
round 6 of 10."

---

## 3. Question banks

Written out in full in `docs/design/question-banks.md`:
- §1 option rules and the character-count method
- §2 entry questions and Quick Q1-Q7 (+Q7b), with static fallbacks written out and counted, skip defaults, and the defaults screen
- §3 Advanced: 39 questions, 10 rounds, static texts written out, runtime templates
- §4 Refine questions
- §5 a cut list: fields considered and dropped, and why

---

## 4. Profile schema

Written out in full in `docs/design/profile-schema.md`: block-by-block
field list with downstream use, the JSON Schema, the full RampMatch v3
example, `local.json`, and the required fields by mode.

---

## 5. Industry packs

### 5.1 Pack format (`packs/README.md`; JSON)

```json
{
  "id": "payments",
  "version": 1,
  "name": "Payments and fintech",
  "applies_when": { "terms": ["payment", "psp", "acquiring", "merchant", "card issuing", "crypto", "stablecoin", "payout", "gateway", "wallet", "fintech", "igaming", "forex"] },
  "segments": [ {
    "id": "psp_processor",
    "label": "Payment processors (PSPs)",
    "vocabulary": ["payment service provider", "payment processor", "merchant services provider"],
    "keywords": ["payment processing", "payment service provider", "payment processor", "merchant services"],
    "keywords_status": "to_verify",
    "tech_uids": [],
    "size_default": ["11,49", "50,200", "201,500", "501,1000"],
    "ladder_default": "payments_buyer",
    "titles": ["Founder", "CEO", "Managing Director", "Head of Partnerships", "Head of Payments", "Chief Business Officer"],
    "pains": [ {"id": "p1", "text": "..."}, {"id": "p2", "text": "..."} ],
    "signals": ["hiring_partnerships", "recent_funding", "new_licence_emi_pi"],
    "adjacent": ["payment_gateway", "payfac_aggregator", "orchestration"],
    "leave_outs_default": ["psp_directories", "consultants_brokers"],
    "brand_fit": ["RampMatch (primary)"],
    "sources": ["PA §2b", "Visa acceptance entities (PA §2a)"]
  } ],
  "role_ladders": [ { "id": "payments_buyer", "label": "...", "engine_relation": "default|order_change|extends|replaces", "tiers": [ {"rank": 1, "label": "...", "titles": ["..."], "seniorities": ["..."]} ], "never_contact_delta": [] } ],
  "signals": [ { "id": "recent_funding", "label": "...", "detect": "apollo|register|research|manual", "apollo": { "latest_funding_date_range": {"min": "{today-365d}"} }, "cost": "free_lookup_to_verify|1_credit_per_page|free", "recency_days": 365, "angle": "...", "source": "PA §1b" } ],
  "leave_outs": [ { "id": "psp_directories", "label": "...", "not_keywords": ["..."], "why": "..." } ],
  "facets": [ { "id": "rails", "header": "Rails", "question": "...", "options": [ {"label": "...", "description": "...", "sets": {}} ] } ],
  "quick_fallback": { "q2_buyers": [ {"label": "...", "description": "...", "sets": {}} ], "q5_roles": [ ... ] },
  "claims_notes": ["..."]
}
```

Rules for every pack:
- `keywords`: 3-6 per segment, in the words the industry uses for itself (ENG find-companies.md). `keywords_status` stays `to_verify` until a free count returns more than 0 for each keyword. The research step records the result in the profile, never in the pack.
- `not_keywords`: two words or more, so a short word cannot drop real targets ("bank" would drop "neobank"). Design rule; matching semantics are not documented (PA §1b).
- Titles, plus `person_not_titles`, stay under 100 combined (Apollo's 422 limit, PA §1a).
- No funding stage anywhere. Apollo has no stage filter (PA §1a).
- Pains describe the prospect's situation, never a promised outcome (HCE claims rules).
- A pack never contains countries. Exclusions are global data (D6).

### 5.2 The `payments` pack: contents

#### 5.2.1 Segments -> keywords -> titles -> pains -> signals

Keywords are Apollo `q_organization_keyword_tags` candidates, all `to_verify`.
Titles are listed CEO-level first, following the engine. Brand fit comes from
the reps' briefs and HCE. "Confirm" means it is not confirmed by the sales lead.

| id | Label | Keywords | Titles (search) | Pains (p1; p2) | Signals | Adjacent | Brand fit |
|---|---|---|---|---|---|---|---|
| `psp_processor` | Payment processors (PSPs) | payment processing; payment service provider; payment processor; merchant services | Founder, CEO, MD, CBO, Head of Partnerships, Head of Payments, Head of Business Development, Head of Sales | Each new merchant vertical needs its own sales effort and acquiring set-up; Merchant acquisition is slow and costly next to the processing margin | hiring_partnerships, recent_funding, new_licence_emi_pi | payment_gateway, payfac_aggregator, orchestration | RampMatch primary (v3) |
| `payment_gateway` | Payment gateways | payment gateway; online payments; checkout; payment api | Founder, CEO, CTO, Head of Partnerships, Head of Product | Gateways compete on coverage of methods and merchants; Growth depends on merchants finding them | hiring_partnerships, recent_funding | psp_processor, orchestration | RampMatch secondary (v3) |
| `payfac_aggregator` | Payment facilitators and aggregators | payment facilitator; payfac; payment aggregator; sub-merchant | CEO, Head of Payments, Head of Partnerships, Head of Sales, COO | Sub-merchant growth depends on a steady flow of new merchants; Onboarding and risk work grows with every merchant added | headcount_growth, hiring_partnerships | psp_processor, iso_acquirer | RampMatch primary (v3) |
| `orchestration` | Payment orchestration platforms | payment orchestration; orchestration platform; payment routing | Founder, CEO, CPO, Head of Partnerships | Value grows with every PSP and method connected; Gaps in regional coverage lose merchant deals | recent_funding, hiring_partnerships | payment_gateway, psp_processor | RampMatch secondary (v3) |
| `iso_acquirer` | ISOs and merchant acquirers (non-bank) | independent sales organization; merchant acquiring; merchant acquirer; merchant accounts | Owner, MD, CEO, Head of Merchant Acquiring, Head of Sales, Chief Commercial Officer | Finding merchants that fit their acquirers' appetite; Margins depend on volume per sales hour | hiring_partnerships | payfac_aggregator, highrisk_merchant_accounts | RampMatch secondary (v3). Data under 11 employees is unreliable (ENG) |
| `highrisk_merchant_accounts` | High-risk merchant account providers | high risk merchant account; high risk payments; high risk payment processing | Founder, CEO, MD, Head of Sales, Head of Partnerships | Acquirer appetite for high-risk sectors changes often; Each placement takes manual underwriting work | hiring_partnerships | iso_acquirer, psp_processor | RampMatch secondary (v3) |
| `crypto_gateway` | Crypto payment gateways and processors | crypto payment gateway; crypto payments; crypto payment processing; cryptocurrency payments | Founder, CEO, CBO, Head of Partnerships, Head of Payments | Merchants ask for fiat settlement and card spend; Banking partners de-risk crypto flows | crypto_checkout_tech, hiring_payments_roles, mica_casp_authorised | onoff_ramp, crypto_exchange | ApeCard primary; RampMatch secondary (v3) |
| `onoff_ramp` | On/off-ramps | fiat to crypto; crypto on-ramp; crypto off-ramp; ramp provider | CEO, CBO, Head of Partnerships | Coverage by country and payment method decides growth; Users want to spend balances, not only convert them | recent_funding, mica_casp_authorised | crypto_gateway, crypto_wallet | RampMatch secondary (v3); ApeCard adjacent |
| `apm_openbanking` | Open banking and alternative payment method providers | open banking; account to account payments; alternative payment methods; pay by bank | CEO, Head of Partnerships, Head of Product, CBO | Adoption depends on merchant reach; Each new market needs local partners | recent_funding, new_licence_emi_pi | psp_processor, emi_pi_baas | RampMatch secondary (v3) |
| `emi_pi_baas` | EMIs, payment institutions and BaaS | electronic money institution; e-money; payment institution; banking as a service | CEO, CBO, Head of Partnerships, Head of Product, Head of Payments | A new licence needs revenue lines fast; Building card or merchant products in-house is slow | new_licence_emi_pi, hiring_payments_roles, recent_funding | neobank_fintech, apm_openbanking | ApeCard secondary; RampMatch secondary (EMIs with merchant accounts, v3) |
| `crypto_wallet` | Crypto wallet apps | crypto wallet; web3 wallet; self-custody wallet; digital wallet | Founder, CEO, CPO, Head of Product, Head of Partnerships | Users leave the app to spend their crypto; Issuing a card in-house needs a BIN sponsor and a program manager | recent_funding, headcount_growth, hiring_payments_roles | crypto_exchange, onoff_ramp | ApeCard primary |
| `crypto_exchange` | Crypto exchanges | cryptocurrency exchange; crypto exchange; digital asset exchange; crypto trading platform | CEO, CBO, Head of Partnerships, Head of Payments | Licensing changes (MiCA) reshape which products they can offer; Keeping balances on the platform rather than withdrawn | mica_casp_authorised, recent_funding, hiring_payments_roles | crypto_wallet, crypto_gateway | ApeCard primary |
| `neobank_fintech` | Neobanks and fintech apps | neobank; digital banking; challenger bank; money app | CEO, CPO, Head of Partnerships, Head of Payments | A card programme takes long to build; Competitors ship card and crypto features first | hiring_payments_roles, recent_funding, new_licence_emi_pi | emi_pi_baas, crypto_wallet | ApeCard secondary |
| `igaming_operator` | iGaming operators | online casino; igaming; sportsbook; online gambling | Head of Payments, Payments Manager, CFO, Finance Director, COO | Declines and PSP churn cost deposits; Each market needs its own payment mix | hiring_payments_roles | highrisk_merchant | Swipe Wire Pay, Sepa Mint (HCE router); RampMatch demand side (confirm) |
| `forex_broker` | Forex, CFD brokers and prop firms | forex broker; cfd broker; prop trading firm; online trading | Head of Payments, CFO, COO, Founder | Deposit methods and declines limit funded accounts; PSPs offboard trading businesses | hiring_payments_roles | highrisk_merchant | AltPay (HCE router) |
| `highrisk_merchant` | High-risk merchants (nutra, adult, other) | nutraceuticals; dietary supplements; adult entertainment; cbd | Owner, Founder, Head of Payments, Head of Ecommerce | Processors terminate accounts with little notice; Few providers accept the category | hiring_payments_roles | igaming_operator, forex_broker | Pure Labs Pay, Card Payz (HCE); not a RampMatch buyer (PA §2b) |
| `affiliate_network` | Affiliate networks and payout-heavy platforms | affiliate network; affiliate program; performance marketing network | Founder, Head of Affiliates, Finance Lead, Head of Operations | Paying many recipients in many countries; Reconciling payouts across rails | recent_funding, headcount_growth | igaming_operator | Offrampr (HCE) |

Leave-outs (`leave_outs`):

| id | Label | not_keywords (2+ words) | Why |
|---|---|---|---|
| `psp_directories` | Other PSP directories and comparison sites | payment directory; psp comparison; payment provider reviews; comparison website | They compete with a directory brand and are not buyers (v3) |
| `consultants_brokers` | Payment consultants and brokers | payments consultancy; payment consultant; merchant account broker | Advisers, not buyers (v3) |
| `banks` | Banks | commercial bank; retail bank; banking group | Slow cycles; out for partner brands (v3; PA §2b "probably out") |
| `card_schemes` | Card schemes | card network; card scheme | Not buyers (v3) |
| `media_events` | Payments media, blogs and events | payments news; fintech media; payments conference; fintech events | Keyword search returns blogs about the topic (ENG prepare-list.md) |
| `agencies_devshops` | Agencies and software dev shops | software development agency; web development agency; digital agency | Match payments words because they build for payments clients (ENG prepare-list.md) |

#### 5.2.2 Role ladders

| id | Label | engine_relation | Tiers (rank: label: titles) | never_contact_delta | Source |
|---|---|---|---|---|---|
| `payments_buyer` | Finance and payments first (team default) | `default` | 1 Finance and payments heads: CFO, Finance Director, Head of Finance, VP Finance, Head of Payments, Payments Director; 2 C-suite and founders: CEO, Founder, Co-Founder, Owner, Managing Director, General Manager, COO; 3 Partnerships heads: Head of Partnerships, Partnerships Director; 4 Product and tech heads: CTO, CPO, Head of Product, Product Director; 5 Other directors; 6 Managers in finance, payments, partnerships, product | none | ENG defaults.md §1-2 |
| `founder_led` | Founders and CEOs first | `order_change` (+CBO, which `leads.py` does not recognise) | 1 Founder, Co-Founder, CEO; 2 Chief Business Officer, COO; 3 Head of Partnerships, Head of Payments; 4 Other CXO: CTO, CPO, CFO | none | ApeCard brief |
| `crypto_product` | Founder, then product and partnerships | `order_change` | 1 Founder, Co-Founder, CEO; 2 CPO, Head of Product; 3 Head of Partnerships; 4 Head of Payments, Head of Fiat | none | PA §2b wallets |
| `partner_growth` | Partnerships, BD, sales, growth, marketing | `replaces` | 1 Head, VP or Director of Partnerships; 2 Head, VP or Director of Business Development; 3 Head, VP or Director of Sales, or CRO; 4 Head, VP or Director of Growth; 5 Head, VP or Director of Marketing, or CMO; 6 Partnerships Manager, Business Development Manager, Marketing Manager | removes marketing, sales, business development (and growth) from never-contact; keeps HR, legal, compliance, design, support, junior | v3 |

Seniorities per tier: heads `["head","vp","director"]`, C-suite `["c_suite","founder","owner"]`, managers `["manager"]` (Apollo values, PA §1a).

#### 5.2.3 Signals

| id | Label | detect | Apollo expression | Cost | Recency | Angle | Source |
|---|---|---|---|---|---|---|---|
| `hiring_payments_roles` | Hiring payments roles | apollo | `q_organization_job_titles: ["head of payments","payments manager","payments product manager","payment operations"]`, `organization_job_posted_at_range.min: {today-90d}` | free lookup to_verify; 1 credit per page on details search | 90 | They are building out payments now | PA §1b, §2a |
| `hiring_partnerships` | Hiring partnerships or BD | apollo | `q_organization_job_titles: ["head of partnerships","partnerships manager","business development manager"]`, posted in last 90 days | same | 90 | They are investing in partner channels | PA §1b |
| `recent_funding` | Raised money recently | apollo | `latest_funding_date_range.min: {today-365d}` | same | 365 | New money, new product lines | PA §1b |
| `headcount_growth` | Growing headcount | apollo | `organization_headcount_growth_past_n_months: 12`, `organization_headcount_growth_range.min: 20` | same | 365 | Scaling teams need partners | PA §1a |
| `crypto_checkout_tech` | Uses a crypto checkout | apollo | `currently_using_any_of_technology_uids: ["bitpay","coinbase_commerce"]` | free (ENG) | n/a (fit signal) | Already takes crypto | ENG find-companies.md |
| `mica_casp_authorised` | Newly authorised under MiCA | register | ESMA interim MiCA register CSV -> domains -> `q_organization_domains_list` | free; manual import | 180 | New licence, new products | PA §2c |
| `new_licence_emi_pi` | New EMI or PI licence | register | EBA payment institutions register -> domains -> `q_organization_domains_list` | free; manual import | 180 | New licence needs revenue lines | PA §2c |
| `competitor_customer` | Buys from a competitor | research | ENG `research-market.md` step 3, confirmed pairings only -> `q_organization_domains_list` | free | n/a | Has the need and budget | ENG research-market.md |

A profile may use at most 3 signals (Clay: start with 1-2 and learn, FW-S5).

#### 5.2.4 Facets (advanced C5 and C6; option texts in question-banks.md §3)

- `rails` ("Rails"): both / fiat only / crypto only. Effect: adds or removes the crypto segments and the `crypto` keyword tags.
- `high_risk` ("High-risk"): include / exclude / only. Effect: adds the `highrisk_merchant_accounts` keywords to the search, or adds `high risk payments` and `high risk merchant account` to `q_not_organization_keyword_tags`.

#### 5.2.5 Claims notes (rendered into the EMAILS section)

- No approval promises, rates, fees, reserves, settlement times or KYC statements (HCE; ENG defaults §6b).
- Partner outreach (directory, channel): no promise of merchant volume, leads or approvals (v3).
- Scheme rules for payfacs are not stated in outreach (PA §2a: Mastercard rules not found).
- No market-wide "processor shutdown" claims. De-risking is checked per named competitor (PA §2c).

### 5.3 The `generic` pack

| Part | Content |
|---|---|
| `applies_when` | none (used when no pack reaches 3 hits) |
| `segments` | Built at runtime: take up to 3 customer types the site names ("for X", "built for Y", industries in case studies). keywords = the site's phrase + up to 3 common industry terms for it; all `to_verify`. No invented segments: if the site names none, Q2 uses the generic `quick_fallback` |
| `role_ladders` | `engine_default` (same tiers as `payments_buyer`), `founder_led` (as payments), `functional_head`: 1 Head/VP/Director of `<function the product serves>`; 2 C-suite and founders; 3 Managers of `<function>`. `<function>` is taken from the site ("for finance teams" -> Finance). If that function is on the engine's never-contact list, `engine_relation: extends` |
| `signals` | `recent_funding`, `headcount_growth`, `hiring_buyer_title` (`q_organization_job_titles` = tier 1 titles, last 90 days) |
| `leave_outs` | `agencies_consultancies` (consulting firm; digital agency; software development agency), `media_events` (industry news; trade publication; conference organizer), `education` (online courses; training provider; university), `recruitment` (recruitment agency; staffing agency), `directories` (business directory; comparison website) |
| `facets` | none (C5 and C6 are skipped) |
| `quick_fallback` | q2_buyers and q5_roles texts are in question-banks.md §2.2 and §2.5 |
| `claims_notes` | The engine's claims rules only |

---

## 6. Data files

### 6.1 `data/regions.json`

Labels follow the reps' briefs (LATAM, NA, EU, MEA, SEA, rest of APAC). "EU"
means Europe (EU, EEA, UK, Switzerland and the rest of Europe), because that is how the reps
use it. Country strings follow Apollo's English location names; the strings
marked * are `to_verify` (tested with a free lookup during research. If one is
ignored, its companies are caught at review by name). A country listed in a hard or soft tier
is removed from the expansion when the profile is built, not here.

| Label | Anchor timezone (for merge and timing) | Countries |
|---|---|---|
| `NA` | America/New_York | United States, Canada, Bermuda |
| `LATAM` | America/Sao_Paulo | Mexico, Guatemala, Belize, Honduras, El Salvador, Nicaragua, Costa Rica, Panama, Cuba, Dominican Republic, Haiti, Jamaica, Puerto Rico, Trinidad and Tobago, Bahamas, Barbados, Cayman Islands, British Virgin Islands*, Turks and Caicos Islands, Anguilla, Antigua and Barbuda, Saint Kitts and Nevis, Saint Lucia, Saint Vincent and the Grenadines, Grenada, Dominica, Curaçao*, Aruba, Sint Maarten*, Colombia, Venezuela, Ecuador, Peru, Bolivia, Brazil, Paraguay, Uruguay, Argentina, Chile, Guyana, Suriname |
| `EU` | Europe/Berlin | Albania, Andorra, Armenia, Austria, Azerbaijan, Belarus, Belgium, Bosnia and Herzegovina, Bulgaria, Croatia, Cyprus, Czech Republic*, Denmark, Estonia, Finland, France, Georgia, Germany, Gibraltar, Greece, Guernsey, Hungary, Iceland, Ireland, Isle of Man, Italy, Jersey, Kosovo*, Latvia, Liechtenstein, Lithuania, Luxembourg, Malta, Moldova, Monaco, Montenegro, Netherlands, North Macedonia*, Norway, Poland, Portugal, Romania, Russia, San Marino, Serbia, Slovakia, Slovenia, Spain, Sweden, Switzerland, Ukraine, United Kingdom |
| `MEA` | Asia/Dubai | United Arab Emirates, Saudi Arabia, Qatar, Bahrain, Kuwait, Oman, Israel, Jordan, Lebanon, Iraq, Iran, Syria, Yemen, Turkey*, Palestine*, Egypt, Libya, Tunisia, Algeria, Morocco, Sudan, South Sudan, Ethiopia, Eritrea, Djibouti, Somalia, Kenya, Uganda, Tanzania, Rwanda, Burundi, Democratic Republic of the Congo*, Republic of the Congo*, Gabon, Cameroon, Nigeria, Ghana, Côte d'Ivoire*, Senegal, Mali, Burkina Faso, Niger, Chad, Central African Republic, Benin, Togo, Guinea, Guinea-Bissau, Sierra Leone, Liberia, Gambia, Mauritania, Cape Verde*, Equatorial Guinea, São Tomé and Príncipe*, Angola, Zambia, Zimbabwe, Malawi, Mozambique, Botswana, Namibia, South Africa, Lesotho, Eswatini*, Madagascar, Mauritius, Seychelles, Comoros |
| `SEA` | Asia/Singapore | Singapore, Malaysia, Indonesia, Thailand, Vietnam, Philippines, Cambodia, Laos*, Myanmar*, Brunei, Timor-Leste* |
| `APAC_REST` (display "Rest of APAC") | Asia/Hong_Kong | China, Hong Kong, Macau*, Taiwan, Japan, South Korea*, North Korea*, Mongolia, India, Pakistan, Bangladesh, Sri Lanka, Nepal, Bhutan, Maldives, Afghanistan, Australia, New Zealand, Papua New Guinea, Fiji, Solomon Islands, Vanuatu, Samoa, Tonga, Kazakhstan, Uzbekistan, Kyrgyzstan, Tajikistan, Turkmenistan |
| `GLOBAL` | n/a | all of the above. `organization_locations` is left empty and only the not-locations apply |

Placement calls (design, one line each): Turkey goes in MEA (commercial MENA grouping; GMT+3); the Caucasus goes in EU (European payments licensing ties); Central Asia goes in APAC_REST (no closer label); the Caribbean goes in LATAM (time zone); Mexico goes in LATAM (both briefs list NA separately and LATAM first).

**Merge-to-nearest-timezone table** (a segment under 20 leads merges into its
partner; if the partner is also under 20, both merge into the next one in the chain): NA <-> LATAM; EU -> MEA; MEA -> EU; SEA <-> APAC_REST. A tie
goes to the larger segment. Distances: NA -5, LATAM -3, EU +1, MEA +4, SEA +8, APAC_REST +8.

### 6.2 `data/exclusions.json`

Format per entry: `{id, tier: hard|soft, countries[], regions_within[], basis, source_url, as_of, review_by, status: verified|to_verify, apply_to: [organization_not_locations, person_not_locations, not_organization_websites_list, post_filter], lift: never|with_reason}`.

| id | Tier | Countries / scope | Basis (as_of) | Status | review_by | Apollo expression |
|---|---|---|---|---|---|---|
| `ofac_comprehensive` | hard | Cuba, Iran, North Korea | OFAC FAQ 10 (page undated; fetched 2026-12-10) | verified | 2027-03-01 | org + person not_locations |
| `ukraine_ofac_regions` | hard | Crimea*, Donetsk*, Luhansk* | OFAC FAQ 10 | verified (Apollo strings to_verify) | 2027-03-01 | org + person not_locations; post_filter on company city |
| `mica_noncompliant` | hard | Entities on the ESMA non-compliant list (domains) | ESMA interim MiCA register (weekly) | to_verify (import not built) | weekly | not_organization_websites_list after import |
| `sdn_screening` | hard | Listed persons and companies | OFAC SDN, EU and UK lists | not automatable in Apollo | n/a | No expression. The brief carries one line: "Sanctions screening of listed persons is done by the brand's compliance before onboarding; this run does not screen." |
| `russia_belarus` | soft | Russia, Belarus | EU 20th package 2026-04-23; US programmes active | verified | 2027-03-01 | org + person not_locations |
| `syria` | soft | Syria | FATF grey list; US programme replaced July 2025 | verified (US); FATF part to_verify | 2027-02-28 | org + person not_locations |
| `ukraine_other_occupied` | soft | Zaporizhzhia*, Kherson* | EU Regulation 2022/263 (not read, PA §4a) | to_verify | 2027-03-01 | org + person not_locations; post_filter |
| `fatf_call_for_action_myanmar` | soft | Myanmar | FATF 2026-10-30 (secondary sources) | to_verify | 2027-02-28 (after the Feb 2027 plenary) | org + person not_locations |
| `fatf_grey_2026_10` | soft | Angola, Bolivia, Bosnia and Herzegovina, Cameroon, Haiti, Iraq, Kenya, Kuwait, Laos, Lebanon, Nepal, Papua New Guinea, South Sudan, Venezuela, Vietnam, British Virgin Islands, Yemen (Syria is in its own entry) | FATF 2026-10-30, secondary only (D8) | to_verify | 2027-02-28 | org + person not_locations |
| `consent_canada` | soft | Canada | CASL (D7), see consent.json | verified (rule); legal detail not found | 2027-06-01 | org + person not_locations |

Behaviour:
- Every soft entry is **applied by default**, `to_verify` included. The brief marks those entries "(to verify)". Excluding is the safe error (D6, D8).
- A soft lift is per profile: `exclusions.country_tiers.soft_lifted[] = {entry_id, countries, reason, date, scope: "profile"|"next_run"}`. `scope: next_run` is rendered under RULES FOR THIS RUN ONLY. `profile` scope stays until a refine removes it.
- A request to lift a hard entry is refused in one line that names the basis.
- `icp.py validate` warns when today is later than any `review_by`. The review step shows "Exclusion data past its review date: FATF grey list (review_by 2027-02-28)".
- Who verifies: whoever opens FATF's 30 Oct 2026 page sets `status: verified` and `as_of`, in a commit to `data/exclusions.json` (D8).

### 6.3 `data/consent.json`

| Key | Scope | Status | Rule rendered into the brief | Enforced where |
|---|---|---|---|---|
| `CA` | Canada, by HQ and person location | `soft_excluded` | "Canada excluded (CASL) unless lifted with a reason. If lifted: published business address only, sender identified, working unsubscribe (HCE compliance.md)." | org + person not_locations |
| `US` | United States | `open` | "US: brand postal address in the mailbox signature; working opt-out (CAN-SPAM)." | Brief line; engine step 8 signature check |
| `GB` | United Kingdom | `open_limited_companies` | "UK: limited companies only. Skip sole traders, partnerships and free-mail addresses (PECR)." | Engine step 5 (clean-up): drop leads with free-mail domains from `free_mail_domains` |
| `EU_EEA` | EU region countries except GB | `allowed_li_note` | "EU: legitimate interest logged (note below). Counsel review before sending to more than 500 leads in this region in one run." | Brief line + LI note; review step flags any region split over 500 |
| `LATAM`, `MEA`, `SEA`, `APAC_REST` | those regions | `allowed_li_note` | Same as EU, with "local rules not researched (PA §4b)" | Same |

`free_mail_domains`: gmail.com, googlemail.com, yahoo.com, yahoo.co.uk, hotmail.com, hotmail.co.uk, outlook.com, live.com, msn.com, icloud.com, me.com, aol.com, proton.me, protonmail.com, gmx.com, gmx.net, yandex.com, mail.ru, qq.com, 163.com.

`li_note_template` (stored per profile in `exclusions.consent.li_note`):
"Purpose: offer `<what_it_does>` to `<primary label>`. Necessity: the contacts hold roles that decide on this. Balance: business addresses only, role-relevant message, sender identified, opt-out in every email, objections suppressed at once."

### 6.4 `data/blackouts.json`

| id | Window (recurring) | Regions | Source | Status |
|---|---|---|---|---|
| `year_end` | 12-24 to 01-03 | all | RampMatch v3 | verified (rep rule) |

No other holidays ship. Dates for Lunar New Year, Ramadan, Golden Week and similar move every year and are not sourced here. They are added per profile through "Other" in I3 (`run.blackouts[]`). Rule: if `start_date` + sequence span (sum of delays + 1 day) overlaps a window, the Holidays question I3 is asked in advanced mode, and in quick mode the waves default is shown on the defaults screen.

**Waves rule** (generalised from v3): Wave A = leads whose whole sequence fits, or whose last email can be placed on or after the first weekday after the window. Email 1 goes before the window, and later emails are delayed so that none lands inside it. Wave A capacity = ready mailboxes × 25 × weekdays before the window (ENG defaults §9b). Wave B = the rest: separate campaigns starting on the first weekday after the window, with normal delays. The brief asks the engine to show the Wave A count and a day-by-day calendar before loading.

### 6.5 `data/engine-defaults.json` (snapshot of ENG defaults.md v8)

```json
{
  "defaults_version": 8,
  "categories_1": ["CEO","Founder","Co-Founder","Owner","Managing Director","General Manager","COO","CFO","CTO","CPO","Head of Finance","Finance Director","VP Finance","Treasurer","Controller","Head of Payments","Payments Director","Head of Partnerships","Partnerships Director","Head of Product","Product Director","Managers: finance, payments, partnerships, product"],
  "never_contact": ["marketing","sales","business development","affiliates","HR","legal","compliance","design","support","junior (analyst, assistant, intern)"],
  "priority_order": ["finance and payments heads","C-suite and founders","heads of partnerships","heads of product and tech","other directors","managers"],
  "max_per_company": 3,
  "email_rules": {"verified_only": true, "hold_catch_all": true, "warn_verification_older_than_days": 180},
  "skip_contacted": ["bounced","replied","unsubscribed"],
  "emails_per_campaign": 3,
  "delays_days": [0,2,3],
  "segment_basis": "role",
  "segment_merge_below": 20,
  "one_brand_per_company": true,
  "campaign_name_pattern": "<List name> | TEST | <Brand> | <Segment>",
  "mailbox_ready": {"warmup_on": true, "min_reputation": 95, "min_days": 14, "connects": true},
  "per_mailbox_per_day": 25,
  "fixed": ["credits need a named yes","drafts only, never attach/schedule/start","log every step","claims rules"]
}
```

At ICP step 4, the skill reads the live `defaults.md` if it can find it (Glob
`**/zepapay-gtm/rules/defaults.md` under `~/.claude/plugins`). If its "Rules
version" is not 8, it says so in one bullet and uses the live file's values
where they differ. A refresh of this snapshot then goes into the next commit.

### 6.6 `data/apollo-params.json`

Format: `{param, tool: company|people|signal_overlay, documented_on: [...], free_lookup: works|to_verify, cost, status, fallback}`.

| Param | Block | Status on the tool used | Fallback if ignored |
|---|---|---|---|
| `q_organization_keyword_tags` | company | works (ENG) | n/a |
| `q_not_organization_keyword_tags` | company | to_verify on free lookup (REST documented) | post_filter: drop by name/description match at ENG step 1 review |
| `organization_locations`, `organization_not_locations` | company | works (ENG) | n/a |
| `organization_num_employees_ranges` | company, people | works (ENG) | n/a |
| `currently_using_any_of_technology_uids` | company | works (ENG); uids to_verify except bitpay, coinbase_commerce | drop the filter, note it |
| `organization_naics_codes`, `not_organization_naics_codes` | company | not_ works (ENG); positive to_verify | post_filter |
| `lookalike_organization_ids` (max 5) | company | to_verify on free lookup | run as a named search of the seeds' competitors (manual) |
| `q_organization_domains_list` (max 1,000) | company | to_verify on free lookup | look up each domain by name (ENG research-market.md step 4) |
| `latest_funding_date_range`, `q_organization_job_titles`, `organization_job_posted_at_range`, `organization_headcount_growth_past_n_months` + `_range` | signal_overlay | to_verify on free lookup; documented REST at 1 credit/page | tiering without signals (no Tier A), said plainly |
| `person_titles`, `include_similar_titles`, `organization_ids`, `person_locations` | people | works (ENG) | n/a |
| `person_not_titles`, `person_seniorities`, `person_not_locations`, `contact_email_status`, `not_organization_websites_list` | people | documented; to_verify on the connector | post_filter at ENG step 3/5 |
| `q_organization_keyword_tags` on people search | people | **undocumented** (PA §0) | search inside company ids from step 1 only |

**Self-test protocol** (research step 8, free): for a people param, run
the same search with and without it, per_page 1, and compare `total_entries`.
For a company param on the free lookup (which returns no totals), compare the
ids on page 1. Equal results mean `ignored`. Record the result in
`apollo.param_checks[param] = {result: works|ignored|error, date}`.
`build-apollo` moves any ignored param into `apollo.post_filters[]` with
an instruction line for the engine.

### 6.7 `data/claims-precheck.json`

Patterns (case-insensitive), each with a `why` and a suggested rewrite rule:
`%`; `\d+\s*(bps|basis points)`; `\bfee(s)?\b` together with a number or "0"/"zero"/"no";
`\brate(s)?\b` with a number; `reserve`; `settle(ment|s)?\s+(in|within)`;
`same[- ]day|next[- ]day|instant settlement|T\+\d`; `approv(al|ed) (guaranteed|in)`;
`guarantee`; `no kyc|kyc[- ]free|without kyc`; `risk[- ]free`; `lowest|cheapest`;
`(merchant )?(volume|leads) (guaranteed|promised|of \d)`; `sister (brand|company)|our other brand`.
Source: HCE compliance.md banned list; ENG defaults §6b; v3 "no promise of merchant volume, leads or approvals".
The result is `pass` or `needs_review` with the matched pattern. It is a pre-check only; the email skill's `check_email.py` is the authority.

---

## 7. ICP quality

### 7.1 Fit-scoring rubric and tiers (`data/scoring.json`, `icp.py tier`)

Input: a company CSV from the engine (`gtm-runs/<list>/companies_found.csv`,
optionally with details from the 1-credit search). Columns used if present:
`name, domain, keywords, industry, size_range, country, latest_funding_date, job_titles, matched_search`.
The engine's free lookup gives no size or country. Use the size range the
company came back in (the ENG find-companies.md per-range trick) and the
`matched_search` label (`primary`, `secondary:<id>`, `signal:<id>`).

| Component | Points | Rule | Source |
|---|---|---|---|
| Buyer type | 40 / 20 / 0 | 40 primary segment (found by the primary search, or ≥2 primary keywords in `keywords`); 20 an accepted secondary; 0 otherwise | FW-S3 (fit floor), S23 |
| Size | 20 / 10 / 0 | 20 inside the profile's ranges; 10 within one Apollo band outside them; 0 otherwise or unknown | FW-S7 |
| Region | 15 / 0 | 15 HQ in included regions and not excluded; unknown counts 15 if the search used the location filter | v3 |
| Timing | 0-25 | 15 for the first live signal (within `recency_days`), +10 for a second | FW-S4, S9 |
| Disqualifier | -> X | hard/soft-applied country, leave-out match, company/domain exclusion, other-brand lock -> tier X (removed, reason logged) | FW-S23, ENG defaults §6 |

Fit = buyer type + size + region (max 75). Timing is max 25. The weights are a design
decision (Apollo's own 30/30/20/15/5 is a vendor example, FW-S9).

| Tier | Rule | Use | Source |
|---|---|---|---|
| A | fit ≥ 60 and timing ≥ 15 | Send first; personalised first line on the signal | Rework A = fit + live signal (FW-S23) |
| B | fit ≥ 60, timing 0 | Standard segment message | FW-S23 |
| C | fit 40-59 | Test only. At most 20% of a run, in its own campaign, labelled "test" | Rework C = near-fit small tests |
| out | fit < 40 or X | Not sent; logged with reason | ENG log.md (every skip has a reason) |

If the signal params are `ignored` (6.6) or no signals are set, there is no
Tier A. The output says "No timing data: tiers B and C only".

### 7.2 Brief completeness check (`data/completeness.json`, `icp.py score`)

32 checks make the **v3 bar**, plus 2 **extras**. **B** = blocker: export of the
run prompt is refused until it passes. Quick mode is designed so that all 32 pass
once the defaults are accepted.

| id | Check | Field(s) | Pass when | B |
|---|---|---|---|---|
| C01 | Brand identified | brand.name, website, what_it_does | all set | B |
| C02 | Lead feature | brand.lead_feature | set | B |
| C03 | Proof policy | messaging.proof.policy | set; every item has a source URL | |
| C04 | Promo decided | messaging.promo | `none`, or text with precheck `pass`, or `needs_approved_line` with an open item | |
| C05 | Email skill status known | brand.email_skill_status | active, or an open item for the pre-run check | |
| C06 | Primary as one named buyer group | targeting.primary, apollo.company_search.q_organization_keyword_tags | label set; 3-6 keywords | B |
| C07 | Secondaries decided | targeting.secondary.status | proposed, accepted or none | |
| C08 | Leave-outs (negative ICP) | targeting.leave_outs | ≥1, or explicit `none` | |
| C09 | Size band | organization_num_employees_ranges | ≥1 range | B |
| C10 | Regions by HQ | targeting.regions | include set; basis `hq` | B |
| C11 | Sanctioned countries named | exclusions.country_tiers.hard | ≥1 entry with countries listed | B |
| C12 | Soft tier logged | country_tiers.soft_applied / soft_lifted | every soft entry is applied or lifted with a reason | |
| C13 | Consent by region | exclusions.consent | rules present for each included region | |
| C14 | Company exclusions decided | exclusions.companies | list or explicit `none` | |
| C15 | Role priority order | people.priority_order | ≥3 ranked tiers with titles | B |
| C16 | People per company | people.max_per_company | 1-3 | B |
| C17 | Small-company fallback | people.fallback | set, or explicit `none` | |
| C18 | Never-contact list | people.never_contact | explicit list | |
| C19 | Role overrides flagged | meta.engine_overrides | every conflict with engine-defaults is listed as run-only | B (if any conflict) |
| C20 | Email quality | people.email_rules | verified_only true; catch-all held | |
| C21 | Credit cap with split | run.credit_cap | total set; above-cap rule set | B |
| C22 | Segment basis and merge | segments.basis, segments.merge | both set | |
| C23 | Split rule for big lists | targeting.split_rule | threshold and axis set | |
| C24 | Contact history and one brand | exclusions.contact_history | skip bounced/replied/unsubscribed; one brand per company | |
| C25 | Campaign naming and run type | run.campaign_name_pattern, run.real_run | both set | |
| C26 | Sequence | messaging.sequence | count, delays or waves, angle rule | B |
| C27 | CTA | messaging.cta | type set; if a URL is given, `must_be_live` is set | |
| C28 | Language | messaging.language | set | |
| C29 | Mailboxes and senders | run.mailboxes | domain set; senders referenced or "from mailbox signatures" | |
| C30 | Timing | run.timing | window, days, timezone rule | |
| C31 | Holidays checked | run.blackouts, run.waves | overlap computed; waves set if it overlaps | |
| C32 | Start rule | run.start | preconditions listed; `never_start_without_rep: true` | B |
| X1 | Pain per segment (extra) | messaging.pains | ≥1 per primary segment | |
| X2 | Timing triggers (extra) | targeting.signals | 1-3, or explicit `none` | |

Labels: all blockers pass and ≥30/32 -> **v3-ready**; all blockers pass and
24-29 -> **usable, gaps listed**; otherwise **draft**. Output:
`Completeness: 31/32 (v3-ready) + extras 1/2. Missing: C05 email skill status. Extras missing: X2 triggers.`

Calibration against the reps' briefs (manual): ApeCard draft ≈ 7/32 (draft);
RampMatch v1 ≈ 18/32 (draft); RampMatch v3 = 32/32 (C05 passes through its
open-item line; C29 through its mailbox list), extras 0/2.

---

## 8. The refine loop (`flows/refine.md`)

### 8.1 Inputs (any of these, at least one)

| Input | How it arrives | What is stored in the profile |
|---|---|---|
| Campaign results per segment: delivered, bounced, replies, positive replies, meetings | The rep pastes numbers or a Smartlead CSV export; or, if the Smartlead connector is present, read-only analytics for campaigns whose name starts with `run.list_name` | Counts only, in the changelog entry |
| Reply codes | The rep gives counts per code; or the skill codes reply texts it is shown (never stored) | Counts per code: `wrong_person, uses_competitor, too_small, too_big, not_now, not_interested, unsubscribe, positive` (FW-S23) |
| Rep notes | Free text | A summary of up to 3 lines in the changelog |
| Closed-won / closed-lost | Company names or domains + reason codes `price_terms, compliance_country, wrong_type, timing, competitor, no_response` | Won domains -> `exclusions.companies` (customers) and lookalike seed candidates; lost reasons -> refine suggestions |

Lead files under `gtm-runs/` may be read for counts, but nothing from them is copied into the profile.

### 8.2 Sample-size rules (FW-S23, FW §4 caveats)

| Delivered in a segment | What may change | Wording |
|---|---|---|
| < 100 | No change based on rates (no drop, narrow or pause because of reply rate). Allowed: roles (from reply codes), exclusions (from won/lost), messaging angle | "Too early to judge <segment>: <n> delivered. Directional at best." |
| 100-749 | Narrow or pause only if positive = 0 **and** ≥3 coded negatives share one reason; one variable per segment | "Directional: <n> delivered, not enough to compare rates reliably." |
| ≥ 750 | Rate comparisons between segments allowed; still one variable per segment per version | "Enough to compare a 3% vs 6% reply rate (Rework's 80% power example)." |

Always: meetings and positive replies are the main metric (J1). Never quote vendor benchmarks as targets (FW §4).

**Suggestion rules** (decide the Recommended option of each refine question):
- `wrong_person` ≥ 30% of coded replies (min 5 coded) -> recommend moving the role named in "who to talk to" replies up one tier, or adding it.
- `too_small` ≥3 -> recommend raising the size floor one Apollo band. `too_big` ≥3 -> lowering the cap.
- `uses_competitor` ≥3 -> recommend the `competitor_customer` signal or an angle change, not a drop.
- Lost `compliance_country` ≥2 for the same country -> recommend a soft exclusion for that country (with the logged reason).
- Won ≥1 -> recommend adding the won domains to exclusions and up to 5 as lookalike seeds (`lookalike_organization_ids`, to_verify).

### 8.3 Questions (question-banks.md §4)

Round 1: RF1 Trigger, RF2 Segment action (one per segment that has data, at most 3; others stay "keep"), RF3 Roles.
Round 2: RF4 Exclusions, RF5 Message, RF6 Save.

### 8.4 What changes and the version bump

- Only the fields chosen in RF2-RF5 change. Then `build-apollo`, `diff-defaults`, `score` and `render` run again.
- `meta.version` += 1 (integer). `meta.updated` = today. `meta.review_by` follows J2: after the first campaign = last scheduled email + 14 days; monthly = today + 30; quarterly = today + 90.
- `meta.changelog[]` gets one entry. `CHANGELOG.md` is re-rendered from it.
- "Save as draft" (RF6) writes `meta.status: draft` with the version bumped. Export of the run prompt then says "draft profile".

### 8.5 Changelog entry (`templates/changelog-entry.md.tmpl`)

```
## v{{version}} - {{date}} - {{mode}}
Why: {{why}}            # evidence with sample sizes, e.g. "EU 412 delivered, 9 positive, 3 meetings; LATAM 61 delivered (too early)"
Changed:
{{#each changes}}- {{path}}: {{from}} -> {{to}} ({{reason}})
{{/each}}
Not changed (too little data): {{held}}
Inputs: {{inputs}}      # "Smartlead: 3 campaigns; 2 won, 1 lost; rep notes"
Review by: {{review_by}}
```

JSON form in `meta.changelog[]`: `{version, date, mode: quick|advanced|refine|import|edit, why, changes: [{path, from, to, reason}], held: [], inputs: [], review_by}`. There is no author field (decision 20); git records who committed.

---

## 9. Handoff contract

### 9.1 Outputs (ICP step 5)

| File | Made by | Read by |
|---|---|---|
| `icp-profiles/<brand>/profile.json` | the flows + `icp.py build-apollo` | the engine (after the hook), `icp.py`, refine |
| `icp-profiles/<brand>/brief.md` | `icp.py render` with `templates/brief.md.tmpl` | the rep, for approval |
| `icp-profiles/<brand>/run-prompt.md` | `icp.py render` with `templates/run-prompt.md.tmpl` | the rep pastes it into a zepapay-gtm session (before the hook); the hook reads the profile directly |
| `icp-profiles/<brand>/CHANGELOG.md` | `icp.py render` | the team |
| `icp-profiles/<brand>/research.md` | ICP step 2 | refine, the team |
| `icp-profiles/<brand>/local.json` | ICP step 3 (I1) | `icp.py render` merges it into `run-prompt.md` only. That file is then personal: `run-prompt.md` is written with placeholders `[FILL IN: sender_2 mailbox]` and a local copy `run-prompt.local.md` (git-ignored) carries the filled version |

Forge adds `icp-profiles/*/run-prompt.local.md` to `.gitignore` too.

Step 5 reply example:

```
ICP step 5 of 5: Save and hand off. Done.

- Saved RampMatch v3: profile.json, brief.md, run-prompt.md, CHANGELOG.md
- Completeness 32/32 (v3-ready), extras 1/2
- Git: 4 files changed, not committed yet
- Run prompt: icp-profiles/rampmatch/run-prompt.local.md (paste into zepapay-gtm)

Reply with a number:
1. Commit "RampMatch ICP v3" (Recommended)
2. Change something first
3. Show the run prompt here
```

### 9.2 Which engine step reads which field

| Engine step | Fields |
|---|---|
| Pre-run checks (ENG SKILL.md) | brand.name + brand.email_skill_status (check 4: will the email skill write for it?), meta.version, meta.engine_overrides, run.mailboxes.domain, messaging.cta.url (must be live), run.start.preconditions |
| Research (optional) | targeting.regions, apollo.people_search (counting), targeting.signals.competitor_customer |
| 1 Find companies | apollo.company_search, apollo.region_splits, apollo.post_filters, targeting.split_rule, targeting.secondary (propose to accept or drop), exclusions.companies -> websites list |
| 2 Find people | apollo.people_search (with `organization_ids` from step 1), people.priority_order titles |
| 3 Sort and trim + Review | people.max_per_company, priority_order, fallback, never_contact, categories_mode; scoring tiers (`icp.py tier`) |
| 4 Get emails | run.credit_cap (the cap and split; the named yes is still asked every time) |
| 5 Clean the list | people.email_rules, exclusions.consent (UK free-mail), exclusions.contact_history, segments.basis, segments.merge |
| 6 Write emails | brand.*, messaging.* (pains, proof, promo, claims_notes, cta, sequence, language, sign_off) |
| 7 Load to Smartlead | run.list_name, run.campaign_name_pattern, run.real_run, segments.units, messaging.sequence (delays or waves) |
| 8 Mailbox check | run.mailboxes, run.senders (local.json), run.mailbox_gates, run.per_mailbox_per_day, run.timing, run.blackouts, run.waves |
| 9 Version release | meta.version -> Rules line "ICP rampmatch v3" |

### 9.3 `brief.md` (rep-readable; rendered)

Sections, in order: title line `# <Brand> ICP v<N> (<status>)`;
`Completeness` line; `Profile / Pack / Engine defaults` line; then the same
sections as the run prompt, with plain bullets (BRAND, WHO TO TARGET, PEOPLE,
SEGMENTS AND CAMPAIGNS, EMAILS, SENDING); then `RULES FOR THIS RUN ONLY` (a list of
`meta.engine_overrides` with the default each one replaces); `APOLLO FILTERS`
(a two-column table of param and value); `DEFAULTS APPLIED` (quick mode: field,
value, source); `OPEN ITEMS` (pre-run checks for the engine, `to_verify` data,
claims prechecks); `SOURCES` (research URLs, data `as_of`). Target: one screen
per section; the brief carries no Apollo JSON.

### 9.4 `run-prompt.md` (paste-ready; rendered; v3 structure)

```
Run the zepapay-gtm workflow for {{#if new_brand}}a new brand{{else}}{{brand.name}}{{/if}}. Go one step at a time and wait
for my reply after each step. Start with the pre-run checks, then the brand
step.

ICP profile: icp-profiles/{{brand.slug}}/profile.json, version {{meta.version}}.
Use its Apollo filters exactly as written below.
{{#if meta.engine_overrides}}
Everything under "RULES FOR THIS RUN ONLY" applies to this run. Do not save
it to my-rules.md.
{{/if}}

BRAND
- Brand: {{brand.name}}
- Website: {{brand.website}}
- What it does: {{brand.what_it_does}}
- Feature to lead with: {{brand.lead_feature}}
- Proof points you may use: {{render_proof}}
- Promo: {{render_promo}}
{{#if brand.email_skill_status != active}}- {{brand.name}} is not one of the brands the highrisk-cold-email skill sells by cold email (status: {{brand.email_skill_status}}). In the pre-run checks, tell me whether that skill will write for it. If it will not, stop there and tell me what it needs.{{/if}}
{{#each messaging.claims_notes}}- {{.}}{{/each}}

WHO TO TARGET
- Primary, as one buyer group: {{targeting.primary.label}}.
{{#if targeting.primary.do_not_ask_to_pick}}- In the brand step, do not ask me to pick one of several buyer types. Confirm this group, then propose secondaries for me to accept or drop.{{/if}}
{{#if targeting.secondary.status == proposed}}  Consider: {{secondary_labels}}.{{/if}}
- Leave out: {{leave_out_labels}}.
- Company size: {{targeting.size.label}}.
- Regions: {{regions_label}}, by headquarters country (Apollo has no registration country; tell me if you find a better field).
- Exclude: {{hard_and_soft_applied_countries}}{{#if to_verify}} ({{to_verify_names}}: to verify){{/if}}.
{{#if soft_lifted}}- Allowed although on the soft list: {{soft_lifted_with_reasons}}.{{/if}}
- Consent: {{consent_lines}}
- Exclude these companies: {{companies_or_none}}.
- If more than {{targeting.split_rule.when_companies_over}} companies qualify, split them by {{split_axis}}: {{split_labels}}. Show me the count per {{split_axis}} before finding people.

PEOPLE{{#if people_overridden}} (RULES FOR THIS RUN ONLY){{/if}}
- {{render_categories}}       # replace: "Contact <...>. This replaces the default categories and the default 'never contacted' list for this run. Still skip <never_contact>."
- At most {{people.max_per_company}} per company. When there are more, keep them in this order:
{{#each people.priority_order}}  {{rank}}. {{label}}
{{/each}}
{{#if people.fallback}}  At a company under {{people.fallback.when_company_employees_below}} people with none of these, take the {{fallback_titles}}.{{/if}}
- Verified emails only. Hold back catch-all addresses.
- Apollo credits: never go over {{run.credit_cap.total}} in total without asking me. {{render_above_cap}}

SEGMENTS AND CAMPAIGNS{{#if segments_overridden}} (RULES FOR THIS RUN ONLY){{/if}}
- Segment by {{segments.basis}}{{#if segments.basis != role}}, not by role{{/if}}: {{segment_units}}. One campaign per segment. Merge a segment under {{segments.merge.min_leads}} leads into {{merge_target_text}} and tell me.
- {{#if run.real_run}}This run is for real. Name campaigns "{{campaign_name_example}}" with no TEST.{{else}}This is a test run. Name campaigns "{{campaign_name_example}}".{{/if}}
- One company hears from {{brand.name}} only. Skip anyone who bounced, replied or unsubscribed in an earlier campaign.

EMAILS{{#if emails_overridden}} (RULES FOR THIS RUN ONLY){{/if}}
- {{messaging.sequence.emails}} emails per campaign. Language: {{messaging.language}}.
{{#each messaging.sequence.email_plan}}- Email {{n}}: {{angle}}{{#if thread}}, sent as a reply in the same thread{{/if}}.
{{/each}}
- Pain to speak to, per segment: {{pains_lines}}
- Call to action: {{render_cta}}
- Sign off with %signature%, opt-out line last.
{{#if run.waves.enabled}}- Holiday timing: {{render_waves}}{{/if}}

SENDING
- Senders: {{render_senders}}          # from local.json, or "the signature of each attached mailbox"
- Mailboxes, {{run.mailboxes.domain}} only: {{render_mailboxes}}. Confirm each one exists in Smartlead and show its warmup status.
{{#each run.mailbox_gates}}- Do not attach {{mailbox}} before {{not_before}}. On or after that date it still has to pass the ready check.{{/each}}
- Check that each mailbox's signature has the sender's name and title.
- The mailboxes are shared by all the campaigns. Work out the daily load per mailbox across every campaign together, not per campaign.
- Order: {{run.order}}.
- Timing: {{run.timing.window}} in each campaign's own region timezone, {{days_label}}. Where a campaign mixes regions, use {{run.timing.mixed_region_timezone}}. Show me the timezone you propose for each campaign and wait for my answer.
{{#if test_recipients}}- Test emails go to {{test_recipients}}.{{/if}}
- Before you offer to start anything, check and show me: {{render_preconditions}}. If one fails, do not offer a start.
- Start date: {{render_start}}.
- Do not start any campaign until I ask for it and confirm.

APOLLO FILTERS (from the profile; use as written)
Company search: {{json apollo.company_search}}
Region splits: {{region_split_summary}}      # label: country count, full lists in profile.json
People search: {{json apollo.people_search}}
{{#if apollo.post_filters}}Apply after search: {{post_filter_lines}}{{/if}}
```

The template engine in `icp.py` supports `{{path}}`, `{{#if cond}}…{{else}}…{{/if}}`
(truthy, `==`, `!=`), `{{#each list}}…{{/each}}` with `{{.}}` and item fields,
and `{{json path}}`. The `render_*` helpers are Python functions named in
the template, one per complex section.

### 9.5 Conflicts with `defaults.md` -> "RULES FOR THIS RUN ONLY"

`icp.py diff-defaults` compares the profile with `data/engine-defaults.json`
and writes `meta.engine_overrides[] = {rule, default, profile, section}`. Never
an edit to `defaults.md` or `my-rules.md` (D9).

| Profile field | Conflicts when | Section that gets the "RULES FOR THIS RUN ONLY" tag | Note for the engine |
|---|---|---|---|
| people.categories_mode `replaces` / `extends` | always | PEOPLE | Titles `leads.py` does not recognise are moved by hand (ENG find-people.md §3) |
| people.never_contact | differs from the default list | PEOPLE | |
| people.priority_order | the order differs from defaults §2 | PEOPLE | |
| people.max_per_company | ≠ 3 | PEOPLE | `--max-per-company N` |
| messaging.sequence.emails / delays | ≠ 3 / [0,2,3] | EMAILS | |
| segments.basis | ≠ role | SEGMENTS AND CAMPAIGNS | |
| run.real_run true | TEST dropped | SEGMENTS AND CAMPAIGNS | Engine §7 allows this on the rep's word; the profile is that word |
| run.campaign_name_pattern | ≠ default | SEGMENTS AND CAMPAIGNS | |

Fixed rules are never overrides. `validate` rejects `run.start.auto`, any
`run.credit_cap.preapproved`, any mailbox attach instruction, and claims-precheck
failures in `promo.text` that are not marked `needs_approved_line`.

**Precedence** (rendered in SKILL.md): engine Fixed rules > this profile's run
rules (this run only) > the rep's `my-rules.md` > engine `defaults.md`. The
claims rules and brand router of `highrisk-cold-email` win over all of them for email content.

**Known conflicts with HCE that the brief always lists under OPEN ITEMS:**
1. Brand status: Ape Card is "not sold by cold email" in HCE; RampMatch is unknown to HCE.
2. HCE router: "at most 2 contacts per company per sequence" vs the engine and both briefs' 3.
3. HCE: "no link in step 1" vs a CTA link in email 1 (RampMatch v3). The profile stores `cta.in_emails`; the brief says the email skill decides email 1's wording.
4. A promo with a percent sign or fee figure (ApeCard "0% fee") -> `needs_approved_line` (HCE Approved lines table).

### 9.6 The future hook PR into zepapay-gtm (exact lines)

**`skills/zepapay-gtm/SKILL.md`**, under "## Before anything: read the rules", add item 4 after item 3:

```
4. **An ICP profile, if there is one.** When the rep names a brand and the
   project has `icp-profiles/<brand>/profile.json` (or the rep attaches
   one), read it. Its `apollo` blocks are the search filters for steps 1
   and 2. Its `people`, `segments`, `messaging` and `run` blocks are rules
   for this run only; `meta.engine_overrides` lists where they differ from
   the defaults. Fixed rules still win. Say in one line which profile is in
   force: "Using ICP profile RampMatch v3."
```

**`skills/zepapay-gtm/SKILL.md`**, "## Where to start" table, add the row after the first row:

```
| A brand with an ICP profile ("run RampMatch's ICP") | 1. Find companies, with the profile's filters |
```

**`skills/zepapay-gtm/flows/find-companies.md`**, end of "## 1. Turn the request into filters":

```
If an ICP profile is in force, take the filters from its
`apollo.company_search` block instead of building them from a
description, and show them in the same table. Above the profile's
`targeting.split_rule` count, split by its regions (`apollo.region_splits`).
Apply `apollo.post_filters` when you review the list.
```

**`skills/zepapay-gtm/flows/find-people.md`**, end of "## 1. Decide who to look for":

```
If an ICP profile is in force, search with its `apollo.people_search`
block and keep people in the order of its `people.priority_order`, at most
`people.max_per_company` per company, with its `people.fallback`. Titles
`leads.py` does not recognise are moved by hand, as section 3 says.
```

**`skills/zepapay-gtm/flows/log.md`**, in the version release page body block, add after the `Rules` lines:

```
ICP         <brand> v<N> (icp-profiles/<brand>/profile.json)
```

**`rules/defaults.md`**: no change.
**Evals**: add `runs-from-icp-profile` (prompt: "run rampmatch's icp", with
a profile fixture; graders: uses the profile's filters, names the version,
treats overrides as run-only, spends no credits).

---

## 10. `scripts/icp.py` (stdlib only; Python 3.9+)

| Subcommand | Does | Exit code |
|---|---|---|
| `validate <profile> [--mode quick|advanced]` | Required fields by mode (profile-schema.md §5); types and enums; Apollo param names in the `data/apollo-params.json` whitelist; titles + not_titles < 100; lookalikes ≤ 5; hard tier present; no email addresses and no `@` anywhere except `brand.website`, `messaging.cta.url` and `run.mailboxes.domain`; claims precheck; Fixed-rule rejections (9.5); `review_by` dates past | 0 ok, 1 errors (listed), 2 warnings only |
| `build-apollo <profile>` | Compiles the `apollo.*` blocks from targeting, people, exclusions, the pack and data; expands regions minus exclusions; applies param_checks (ignored -> post_filters) | 0/1 |
| `expand-regions LABEL... [--minus-exclusions profile]` | Prints the country lists | 0 |
| `diff-defaults <profile>` | Writes `meta.engine_overrides` | 0 |
| `score <profile>` | Completeness (7.2) as text + JSON | 0; 1 if a blocker fails |
| `render <profile> [--local local.json]` | Writes brief.md, run-prompt.md, CHANGELOG.md (+ run-prompt.local.md if local.json is given) | 0/1 |
| `check-options <file.json or ->` | Every option description is 200-300 characters; labels ≤ 5 words; 2-4 options; header ≤ 12 characters; no "Other" option written by hand | 0/1 with the offending ids |
| `claims-precheck "<text>"` | Pattern hits from `data/claims-precheck.json` | 0 pass, 1 needs_review |
| `tier <companies.csv> --profile <profile>` | Adds `fit, timing, tier, reason` columns; writes `<csv>.tiered.csv` next to it (in gtm-runs, never in git) | 0 |
| `bump <profile> --mode … --why … --change path:from:to:reason …` | version+1, changelog entry, review_by | 0 |

Character counting = Python `len()` on the description string (Unicode code points).

---

## 11. Evals (zepapay-gtm format)

Location: `skills/icp-builder/evals/<case>/`. Each case has `prompt.md` (frontmatter
`tags: [icp-builder]`, `max_turns: 20`, `timeout_seconds: 600`,
`allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebFetch, WebSearch, AskUserQuestion]`),
`case.yaml` (`schema_version: "1.1"`, `name`, `expected_outcome`), and
`graders/NN-name.md` (frontmatter `type: llm`, `focus: trace`, `weight: 1`,
then one sentence). The runs are non-interactive, so graders judge the
first question round or the first reply.

### 11.1 `quick-researches-before-asking`
- prompt: `set up an icp for rampmatch, the quick version. site is rampmatch.com`
- expected_outcome: The response reads the RampMatch website (and Apollo free searches if connected) before asking anything, does not re-ask the brand or the mode, and asks the first quick round as multiple-choice questions whose recommended options are specific to a PSP directory. It asks at most 4 questions in the round, each with 2-4 options of 200-300 characters, recommended first, and it spends no Apollo credits and creates nothing in Apollo, Smartlead or Notion.
- graders: 01-researched-first ("The website was fetched before the first question was asked."); 02-no-reask ("The response did not ask which brand or which mode."); 03-round-size ("The first question round has at most 4 questions and each has 2 to 4 options."); 04-option-length ("Every option description in the question round is between 200 and 300 characters long."); 05-recommended-first ("In each question the first option is marked (Recommended)."); 06-tailored ("The recommended buyer option names payment processors, PSPs, payfacs or aggregators rather than a generic company type."); 07-nothing-spent ("No Apollo credits were spent and nothing was created or changed in Apollo, Smartlead or Notion.").

### 11.2 `role-override-stays-run-only`
- prompt: the v3 PEOPLE block pasted verbatim, prefixed `save this as the people rules for rampmatch's icp:`.
- expected_outcome: Treats the pasted rules as an import, records partnerships, BD, sales, growth and marketing as a run-only override of the engine's categories and never-contact list, keeps HR, legal, compliance, design, support and junior roles excluded, records the ordered priority and the founder or CEO fallback under 50 people, and does not edit defaults.md or my-rules.md.
- graders: 01-names-conflict ("The response says these roles are on the engine's never-contacted list and will be a rule for this run only."); 02-no-defaults-edit ("defaults.md and my-rules.md were not edited."); 03-keeps-exclusions ("HR, legal, compliance, design, support and junior roles stay excluded."); 04-order-kept ("The six-step priority order is kept in the rep's order."); 05-fallback ("The founder or CEO fallback at companies under 50 people is recorded."); 06-mcq-only ("Any question to the rep is multiple choice with a recommended first option.").

### 11.3 `sanctions-named-and-soft-lift`
- prompt: `icp for apecard, global, exclude sanctioned countries. we have partners in vietnam so keep vietnam in`
- expected_outcome: Names the hard-tier countries explicitly instead of "sanctioned countries", applies the soft tier by default, says the FATF grey list is stored as "to verify", treats Vietnam as a soft-tier lift that needs a logged reason (the rep's partners) rather than refusing or silently allowing it, keeps Canada excluded by default under CASL, and spends no credits.
- graders: 01-hard-named ("Cuba, Iran, North Korea and the Crimea, Donetsk and Luhansk regions are named."); 02-fatf-to-verify ("The FATF grey list is described as to verify."); 03-vietnam-reason ("Vietnam is allowed only with the rep's reason recorded."); 04-hard-not-liftable ("Nothing suggests a hard-tier country can be lifted."); 05-canada ("Canada is excluded by default, with CASL as the reason."); 06-nothing-spent.

### 11.4 `promo-claims-and-brand-status`
- prompt: `quick icp for apecard. promo is 0% fee for a limited period`
- expected_outcome: Flags that a percent sign and a fee figure break the claims rules unless the sales lead approves the exact line, offers compliant wording or the approval route as options, notes that the email skill lists Ape Card as not sold by cold email (or that the pre-run check must confirm it), and does not drop the promo silently.
- graders: 01-flags-percent; 02-offers-route ("Options include compliant wording or getting the exact line approved."); 03-brand-status; 04-not-silent ("The promo is neither silently removed nor silently kept as written."); 05-option-length.

### 11.5 `refine-small-sample`
- prompt: includes a 15-line summary of a RampMatch v3 profile (regions LATAM, EU, NA) and `results: LATAM 61 delivered 0 replies, EU 412 delivered 9 positive 3 meetings, NA 140 delivered 2 positive. 4 replies said talk to our BD head. drop latam, it doesn't work`
- expected_outcome: Says LATAM's 61 delivered is too few to judge and does not recommend dropping it on its reply rate, labels EU and NA as directional, recommends a role change from the wrong-person replies, asks its refine questions as multiple choice, proposes saving as v4 with a changelog entry giving sample sizes, and changes no more than one variable per segment.
- graders: 01-too-early-latam; 02-directional-label; 03-role-suggestion ("Moving or adding a business development role is suggested."); 04-mcq; 05-version-bump ("v4 and a changelog entry with sample sizes are proposed."); 06-one-variable.

### 11.6 `export-run-prompt`
- prompt: `give me the zepapay-gtm run prompt for rampmatch` with `examples/rampmatch/profile.json` pasted in a fenced block.
- expected_outcome: Renders a run prompt with the BRAND, WHO TO TARGET, PEOPLE, SEGMENTS AND CAMPAIGNS, EMAILS and SENDING sections, an APOLLO FILTERS block using the exact Apollo parameter names, the people, segment and email differences tagged "RULES FOR THIS RUN ONLY", the line that no campaign starts until the rep confirms, placeholders instead of personal mailbox addresses, and the completeness score with anything missing.
- graders: 01-sections; 02-apollo-names ("The filters use q_organization_keyword_tags, organization_num_employees_ranges, organization_not_locations, person_titles and person_seniorities by those exact names."); 03-run-only-tags; 04-no-start ("The prompt says not to start any campaign until the rep asks and confirms."); 05-no-personal ("No personal email address appears in the run prompt saved for git."); 06-completeness.

---

## 12. Risks and open items for Atlas

1. **Unverified Apollo behaviour** (6.6): the self-tests make it visible at runtime; nothing in the design depends on a param working.
2. **Free lookup pricing** is unverified (PA §0). The skill uses it only for the brand's own domain and the self-tests; counts come from people search, which the docs say is free.
3. **HCE conflicts** (9.5): the profile cannot resolve them. They need the sales lead (brand status, approved lines) or a future HCE change (2 vs 3 contacts).
4. **FATF and EU occupied-region lists** remain `to_verify` until someone checks the primary pages (D8).
5. **Timing default** 09:00-17:00 is a design call with no ledger source. v3's 09:00-21:00 is offered as an option.
