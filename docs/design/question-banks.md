# ICP Builder: question banks

Companion to `docs/design/icp-builder-design.md`. The build transcribes this file into
`skills/icp-builder/questions/{entry,quick,advanced,refine}.json` and
`questions/option-rules.md`. Payments-specific option texts (facets, signals,
quick fallbacks) also go into `packs/payments.json`.

## 1. Rules for every question

### 1.1 Question record (JSON shape in the bank files)

```json
{
  "id": "q.size",
  "modes": ["quick", "advanced"],
  "round": {"quick": 1, "advanced": 2},
  "header": "Size",
  "question": "What company size should we target?",
  "multi_select": false,
  "fills": ["apollo.company_search.organization_num_employees_ranges", "targeting.size"],
  "options_source": "static_ranked",
  "builder": "size_bands",
  "template": null,
  "recommended_rule": "brief or rep value > pack segment size_default > option A",
  "options": [ {"label": "11 to 200 employees", "description": "...", "sets": {"organization_num_employees_ranges": ["11,49","50,200"]}} ],
  "default_when_skipped": {"from": "pack.size_default", "else": "option A"},
  "depends_on": [],
  "ask_if": null,
  "downstream": ["ENG step 1", "fit score: size"],
  "source": "ENG find-companies.md; ApeCard; v3"
}
```

- `options` holds the **static** texts (or the static fallback for runtime questions).
- `template` holds the **runtime** description template, using `<slots>`.
- `sets` is the machine effect of choosing the option. "Other" text is mapped by the model as described in design §2.4.
- `ask_if` is a condition for asking the question at all (e.g. `pack.facets.length >= 1`).
- "Skipped" means one of three things: the rep typed "skip", the field came from an imported brief, or the question was not asked in quick mode. The skipped default is applied and shown on the defaults screen.

### 1.2 Character rule and counting

- Every option description shown to the rep is 200-300 characters (Python `len()`).
- The counts below are **my manual estimates** (word count multiplied by about 5.8, and checked by hand on several). They aim for 210-260 to leave a margin. They are not a substitute for the gate: **`icp.py check-options` must pass on every bank file at build time and on every runtime payload before the question tool is called.** Any text outside 200-300 fails the build.
- Runtime fixing (design §2.4): if a description is under 200, extend the trade-off clause; if it is over 300, drop the evidence clause first, then shorten the meaning clause; never cut the trade-off.
- Labels are 5 words or fewer. The recommended option goes first and its label ends with " (Recommended)". The tool adds "Other", so no option is written for it.
- Headers are 12 characters or fewer.

### 1.3 Runtime template, the general form

`<What it means for this brand, in the site's words>. <What it sets, or "Becomes a run-only rule">. <Evidence: "Site: /partners" | "Apollo: ~N people (estimate)">. <Trade-off>.`

---

## 2. Entry and quick bank

### 2.0 Entry (ICP step 1, one tool call, only the missing ones)

#### Q0 `e.brand`: header `Brand`, single select
- Question: Which brand is this ICP for?
- Options source: runtime. Existing `icp-profiles/*/profile.json` (newest first), then active brands from HCE `references/brands.md`, up to 4. A new brand goes in through "Other": name plus website.
- Template: `<Brand>: <"saved profile v<N>, updated <date>" | "known to the email skill: <Sells line, shortened>">. <"Refine loads it" | "Starts a new profile from its website and the <pack> pack">. <Trade-off or status note, e.g. "not sold by cold email yet">.`
- Recommended: the brand named in the chat > the most recently updated profile > the first HCE active brand.
- Static fallback:

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | RampMatch (Recommended) | The PSP directory the reps briefed most recently (v3). Starts a new profile from rampmatch.com and the payments pack, with the v3 brief as the quality bar. Pick it to rebuild or check that brief as a saved, versioned profile. | 240 | brand=RampMatch, website=https://rampmatch.com/ |
| B | ApeCard | Crypto card issuing for wallets, exchanges and gateways, from the reps' first draft brief. Note: the email skill lists Ape Card as not sold by cold email yet, so the profile can be built but the run waits for the sales lead's go-ahead. | 250 | brand=ApeCard, website asked via Other if unknown |

#### Q00 `e.mode`: header `Mode`, single select
- Question: How deep should we go?
- Options source: static_ranked. Recommended: Refine if a profile exists, otherwise Quick. A pasted brief sets mode `import` without asking (design §2.2).

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Quick (Recommended) | Six short questions, each with an answer pre-filled from my research, then one screen of defaults to confirm. About five minutes. Gives a complete, runnable profile; any part can be deepened later with refine or advanced setup. | 225 | mode=quick |
| B | Advanced setup | About 39 questions in ten rounds of up to four: evidence, leave-outs, signals, consent, segments, messaging and sending in detail. Takes 20 to 30 minutes. Best for a brand going live for real, or one with unusual rules or exclusions. | 245 | mode=advanced |
| C | Refine a saved profile | Loads this brand's saved profile and asks what changed: campaign results, won or lost deals, or rep notes. Small samples are treated as directional only. Saves a new version with a changelog entry and leaves every other field as it was. | 240 | mode=refine |

### Quick mode: rounds

| Round | Questions | Tool calls |
|---|---|---|
| 1 | Q1 Offer, Q2 Buyers, Q3 Size, Q4 Regions | 1 |
| 2 | Q5 Roles, Q6 Emails | 1 |
| 3 | Defaults screen + Q7 Defaults (Q7b only if "Change a few") | 1 (+1) |

### 2.1 Q1 `q.offer`: header `Offer`, single select
- Question: Which feature should the emails lead with?
- Fills: `brand.lead_feature`, and confirms `brand.what_it_does`. A choice that changes what the brand *sells* triggers a rebuild and re-ask of Q2-Q4 (design §2.7).
- Options source: `research`. Builder `lead_feature_candidates`: up to 3 distinct value statements from the site, taken from the hero headline, the first feature block and the main CTA text, each phrased "<feature> for <who>", verbatim where possible. If a promo was found, one option is "<promo>" (pre-checked).
- Template: `<Feature, in the site's words>. Seen on <page path>. Email 1 leads with it; later emails rotate other angles. <Trade-off: broad appeal vs sharpness, or "needs proof the site does not give">.`
- Recommended: the hero headline's feature.
- Example (RampMatch, instantiated, ~250): "List your payment brand and get matched with merchants in ecommerce, iGaming, nutra and more. Seen on the home page. Email 1 leads with it; later emails rotate other angles. Broad appeal to PSPs of every kind, which suits one buyer group."
- Static fallback (no site readable):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | The core product (Recommended) | Lead with the one thing the brand sells, in the words its own site uses. Emails stay simple and the email skill can check every line against the site. Best for a first campaign; narrower angles can be tested in later emails. | 224 (counted) | lead_feature = what_it_does |
| B | A free offer | Lead with a free listing, trial or launch offer. It gets attention fast, but the claims rules forbid fee figures and percent signs, so the offer is worded without numbers, or the sales lead approves the exact line first. | 220 (counted) | lead_feature = promo text; promo precheck runs |
| C | One specific feature | Lead with the one feature that sets the brand apart, such as a currency, a chain or a sector. Sharper emails for the buyers who need exactly that, but fewer of them care. Type the feature in Other so it is recorded word for word. | 235 | lead_feature = Other text |

- Skipped default: the site's hero feature; with no site, the rep's own description from step 1.
- Downstream: ENG step 6 (BRAND "Feature to lead with").
- Source: Dunford, best-fit value (FW-S12); v3 "Feature to lead with".

### 2.2 Q2 `q.buyers`: header `Buyers`, single select
- Question: Which companies are the primary buyers?
- Fills: `targeting.primary` (label, segments, as_one_group), `targeting.secondary` (status `proposed`, segments = adjacent), `targeting.leave_outs` (pack `leave_outs_default` of the chosen segments), and via build-apollo `apollo.company_search.q_organization_keyword_tags`.
- Options source: `pack`. Builder `segment_clusters`:
  1. Score every pack segment: site mentions ×2, brand_fit match (the brand name appears in `brand_fit`) ×3, Apollo count rank (top 3 get 3/2/1).
  2. Cluster: the top segment plus any `adjacent` segment that scores at least half of it and shares its ladder_default. Cap at 3 segments per cluster.
  3. Options: **A** the top cluster as one buyer group (v3 style); **B** A + proposed secondaries listed; **C** the single top segment (a beachhead, FW-S14); **D**, only if a second cluster scores ≥ 50% of the first, that second cluster.
- Template: `<Segment labels joined>, as one buyer group. <Why: "Your site says '<phrase>'" | "Fits <brand> per the briefs">. Keywords: <first 3 keywords>. <Apollo: ~N senior people (estimate) | "Apollo counts unavailable">. <Trade-off>.`
- Example (RampMatch, A, ~255): "Payment processors, payment facilitators and aggregators, crypto and fiat, as one buyer group. Your site lists PSPs as its partners. Keywords: payment processing, payment facilitator, payment aggregator. Apollo: ~3,900 people (estimate). One message for all."
- Static fallback, **payments pack** (`packs/payments.json` → `quick_fallback.q2_buyers`):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | PSPs, payfacs, aggregators (Recommended) | Payment processors, payment facilitators and aggregators, crypto and fiat, treated as one buyer group with one message, as in RampMatch v3. Gateways, ISOs and on/off-ramps are proposed as secondaries for you to accept or drop. | 235 | primary=[psp_processor,payfac_aggregator]; secondary proposed=[payment_gateway,iso_acquirer,onoff_ramp] |
| B | Crypto wallets and exchanges | Crypto wallet apps, exchanges and crypto payment gateways that could offer a card or payment feature to their users, as in the ApeCard brief. Neobanks and fintech apps are proposed as secondaries. Many already work with large card issuers. | 245 | primary=[crypto_wallet,crypto_exchange,crypto_gateway]; secondary proposed=[neobank_fintech,emi_pi_baas] |
| C | High-risk merchants | Merchants in iGaming, forex, nutra and other high-risk sectors that need payment acceptance, the buyers of most ZepaPay processing brands. Each sector becomes its own segment with its own pains, since one message rarely fits all of them. | 240 | primary=[igaming_operator,forex_broker,highrisk_merchant]; as_one_group=false; segments.basis=buyer_type |

- Static fallback, **generic pack** (`packs/generic.json` → `quick_fallback.q2_buyers`):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Customers the site names (Recommended) | The kinds of company the brand's own site says it serves, as one buyer group. Keywords come from the site's wording and are tested with a free Apollo count before use. Best when the site is clear about who it is for. | 225 | primary from site phrases |
| B | Lookalikes of best customers | Companies similar to up to five of your best current customers, found with Apollo's lookalike filter. Strong when the customers are good examples; you name them in Other. Their domains are also excluded so they never get a cold email. | 235 | lookalike seeds + exclusions.companies |
| C | One narrow niche first | The single kind of company with the sharpest need, as a first test (a beachhead). Smaller list, one clear message, faster learning; adjacent kinds are added in a later version once replies show what works. Name the niche in Other. | 235 | primary = Other text -> keywords |

- Skipped default: the top cluster (option A), with secondaries `proposed`.
- Downstream: ENG step 1 keywords; brand step ("confirm this group, then propose secondaries"); segments if the basis is buyer_type.
- Source: Moore, beachhead (FW-S14); Lavender/Tomba, vertical as the main axis (FW-S26, S30); v3 one buyer group.

### 2.3 Q3 `q.size`: header `Size`, single select
- Question: What company size should we target?
- Fills: `apollo.company_search.organization_num_employees_ranges`, `targeting.size`.
- Options source: `static_ranked`. Recommended: the brief or rep value > the pack segment `size_default` > A. If Apollo is connected, append " Apollo: ~N people." only if the description stays at or under 300.
- Bands are aligned to the small-company fallback ("under 50" = band `11,49`).

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | 11 to 200 employees | Small and mid-size firms where a founder or one head of department decides fast. Skips 1 to 10, where Apollo's data often is not a real business. A smaller list than a wide band, but replies come from people who can say yes. | 235 | ["11,49","50,200"] |
| B | 11 to 1,000 employees | A wider net that adds established mid-market firms, close to RampMatch's 10 to 1,000. A bigger list with larger buying teams, so the role order and the 3-per-company limit matter more. Good when the niche is small. | 220 | ["11,49","50,200","201,500","501,1000"] |
| C | 50 to 1,000 employees | Skips young startups and aims at firms with a real team and budget. Fewer founders, more heads of department, slower decisions. Use it when small firms could not buy, pass onboarding or pay in earlier deals. The founder fallback rarely applies at this size. | 260 | ["50,200","201,500","501,1000"] |

- A rep value like "10 to 1,000" becomes `["10,49","50,200","201,500","501,1000"]`.
- Skipped default: the pack segment `size_default`, else A.
- Downstream: ENG step 1; fit score size component; people.fallback.
- Source: ENG find-companies.md ("start at 11"); ApeCard 10-200; v3 10-1000.

### 2.4 Q4 `q.regions`: header `Regions`, multi select
- Question: Which regions should we target, by company HQ?
- Fills: `targeting.regions.include`, via build-apollo `apollo.company_search.organization_locations` and `apollo.region_splits`; `targeting.split_rule` (default 500 by region).
- Options source: `research` + `apollo`. Builder `region_options`: A = GLOBAL, unless the site names specific markets, in which case A = those regions. B-D = the top 3 region labels by Apollo count (or by site mention when Apollo is off).
- Multi-select rule: if GLOBAL is chosen with other regions, GLOBAL wins and the others become the campaign order.
- Template: `<Label> (<n> countries) by HQ. <Apollo: ~N people (estimate)>. Excluded inside it by default: <soft/hard names, max 4, "+k more">. <Consent rule for the region in one clause>. <Trade-off>.`
- Static fallback:

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Global by HQ (Recommended) | Every country except the excluded ones, matched on headquarters, since Apollo has no registration country. If more than 500 companies qualify, the list is split into LATAM, NA, EU, MEA, SEA and rest of APAC, one campaign each. | 240 | include=[GLOBAL] |
| B | Europe and UK | EU, EEA, UK and Switzerland by HQ: one timezone band and a legitimate-interest note to log. A good first market for licensed firms. Smaller than global, and counsel should look at EU rules before sending to more than 500 leads. | 240 | include=[EU] |
| C | North America | US companies by HQ; Canada stays out until counsel clears CASL or you lift it with a reason. US B2B email needs an honest sender, the brand's postal address in the signature and a working opt-out. Large market, crowded inboxes. | 245 | include=[NA] |
| D | LATAM, MEA and SEA | Large and varied payments markets by HQ. Several FATF grey-list countries sit here and stay excluded by default, so the list shrinks; you can lift one with a reason. Timezones vary widely, so each region gets its own campaign. | 240 | include=[LATAM,MEA,SEA] |

- Skipped default: GLOBAL.
- Downstream: ENG step 1 locations and splits; consent lines; timing.
- Source: PA §1 (HQ only, no region tokens); v3 regions and split.

### 2.5 Q5 `q.roles`: header `Roles`, single select
- Question: Who should we contact, and in what order?
- Fills: `people.priority_order`, `people.categories_mode`, `people.never_contact` (default list minus the ladder's `never_contact_delta`), and via build-apollo `apollo.people_search.person_titles`, `person_seniorities` and `person_not_titles`. `people.fallback` gets its default (founder/CEO under 50), shown on the defaults screen.
- Options source: `pack`. Builder `ladder_rank`:
  1. `brand.outreach_type == partner` (a directory, channel or partner programme on the site) -> `partner_growth` first.
  2. The primary includes `crypto_wallet` -> `crypto_product` first.
  3. Size max ≤ 200 -> `founder_led` first.
  4. Otherwise -> `payments_buyer` (`engine_default` in generic) first.
  The other ladders follow in pack order; up to 3 options.
- Template: `<Tier 1> first, then <tier 2>, then <tier 3>, at most 3 per company. <Why: offer or segment or size>. <"Matches the engine's default" | "Changes the engine's order, saved as a run rule" | "These roles are on the engine's never-contact list, so this becomes a run-only override">.`
- Static fallback, **payments pack** (`quick_fallback.q5_roles`):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Finance and payments first (Recommended) | Finance and payments heads, then founders and C-suite, then partnerships, then product, at most 3 per company. The engine's own default, so no rule override is needed. Best when the brand sells something finance or payments teams buy. | 235 | ladder=payments_buyer; categories_mode=engine_default |
| B | Founders and CEOs first | Founder, co-founder and CEO first, then chief business officer or COO, then heads of partnerships and payments, as in the ApeCard brief. Fits companies under 200 people. Changes the engine's order, so it is saved as a run rule. | 230 | ladder=founder_led; categories_mode=order_change |
| C | Partnerships and growth | Heads of partnerships, BD, sales, growth and marketing, then managers in those areas, as RampMatch v3 used. Right when the offer is a partner channel. These roles are on the engine's never-contact list, so this becomes a run-only override. | 245 | ladder=partner_growth; categories_mode=replace |

- Static fallback, **generic pack**:

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Team default order (Recommended) | Finance and payments heads, then founders and C-suite, then partnerships and product heads, at most 3 per company. No rule override needed. Fits when the product is bought by finance or leadership; otherwise pick the function head option. | 235 | ladder=engine_default |
| B | Head of the function served | The head, VP or director of the team the product serves (named on the site), then C-suite, then that team's managers. Sharpest match to the buyer. If that function is on the engine's never-contact list, it becomes a run-only rule. | 240 | ladder=functional_head |
| C | Founders and CEOs first | Founder, co-founder and CEO first, then other C-suite, then department heads. Fits companies under 200 people where the founder decides most purchases. Changes the engine's order, so it is saved as a rule for this brand's runs only. | 230 | ladder=founder_led |

- Skipped default: the top-ranked ladder.
- Downstream: ENG steps 2 and 3; meta.engine_overrides.
- Source: ENG defaults §1-2; ApeCard; v3; FW-S17 (economic buyer).

### 2.6 Q6 `q.emails`: header `Emails`, single select
- Question: How many emails, and what should they ask for?
- Fills: `messaging.sequence` (emails, delays, threading), `messaging.cta` (type, url, in_emails, must_be_live).
- Options source: `research` + static. Builder `cta_options`: if the site has a form or booking URL (paths containing partner, contact, demo, book, signup, apply; or calendly.com or meetings.hubspot.com), it becomes the Recommended option, with that URL and its HTTP status from the WebFetch. Otherwise A is Recommended.
- Template: `<n> emails (<delays>), <thread rule>, asking the reader to <CTA> at <URL>. <"Page opened fine" | "Page could not be opened: must be live before a start">. The email skill keeps links out of email 1. <Trade-off>.`
- Static fallback:

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | 3 emails, ask for a reply (Recommended) | The engine's default: day 0, then 2 and 3 days later, each with a new angle, asking for a short reply. No link is needed, which keeps email 1 clean for deliverability. Change any part later in advanced setup. | 225 | emails=3, delays=[0,2,3], cta.type=reply |
| B | 3 emails, book a call | The same three emails, with a booking link from email 2 on, since the email skill keeps links out of email 1. Fewer replies to manage, but the booking page must be live and set up before any campaign start is offered. | 225 | emails=3, delays=[0,2,3], cta.type=call, in_emails=[2,3], must_be_live=true |
| C | 2 emails, fill in a form | A short two-step sequence, the second sent as a reply in the same thread, pointing to a form on the brand's site, as RampMatch v3 did. Fits holiday periods and partner sign-ups. The form must be live before a start is offered. | 235 | emails=2, delays=[0,4], email 2 thread, cta.type=form, in_emails=[1,2], must_be_live=true |

- Skipped default: A.
- Downstream: ENG step 6 (EMAILS), step 7 (delays), start preconditions.
- Source: ENG defaults §6; HCE "no link in step 1"; v3.

### 2.7 Q7 `q.defaults`: header `Defaults`, single select (asked on the defaults screen)
- Question: Use these defaults for everything else?

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Use all defaults (Recommended) | Saves the profile with the table above: exclusions, consent, segments, credit cap, mailboxes, timing, holidays and start rules. Everything stays editable later with refine. Sending stays draft-only, whatever is chosen here. | 223 (counted) | accept |
| B | Change a few | Pick which rows to change next: I ask only the advanced questions behind those rows, then come back to this screen. One or two more rounds. Use it when the credit cap, timing or mailboxes for this brand differ from the defaults. | 230 | -> Q7b |
| C | Full advanced setup | Keeps your answers so far and continues with the advanced question bank, section by section, about 30 more questions in rounds of four. Best for a brand going live for real, or one with unusual rules, holidays or exclusions. | 230 | -> advanced.md, skipping answered |

#### Q7b `q.change`: header `Change`, multi select
- Question: Which rows should change?
- Recommended: the group that holds a flagged default (a conflict or `to_verify`), otherwise "Sending and timing". The Recommended option moves to the top. Messaging (pains, proof, promo, angles) is reached through Other ("messaging" -> A3, A4, H1, H2).

| Opt | Label | Description | ~Chars | Asks |
|---|---|---|---|---|
| A | Sending and timing | Mailboxes and senders, the sending window and timezone, holiday pauses and the start rule. Asks advanced I1 to I4. Use it when you know which mailboxes to use, when a holiday falls inside the run, or when a page must go live first. | 225 | I1, I2, I3, I4 |
| B | Exclusions and consent | Country tiers, soft-list lifts with a reason, consent by region and companies or domains to leave out. Asks advanced D3, D4 and D5. Hard-tier countries cannot be lifted; everything else can, with the reason saved in the profile. | 225 | D3 (+D3b), D4, D5 |
| C | People rules | People per company, the small-company fallback and the never-contact list. Asks advanced E3, E4 and E5. Use it when the brand's buyers sit in roles the engine normally skips, or when 3 per company is too many for this market. | 225 | E3, E4, E5 |
| D | Segments and credits | How campaigns are split, the merge rule for small segments, the split above 500 companies, the credit cap and test or real naming. Asks advanced G1 to G4. Use it when the list is large or the run is going out for real. | 220 | G1, G2, G3, G4 |

### 2.8 The defaults screen (quick mode fills every required field)

Shown as a table before Q7: `Field | Default for <brand> | From`. A `!` flag
marks conflicts and `to_verify` items. With all defaults accepted, the profile passes all
32 completeness checks (design §7.2).

| Field | Default | From |
|---|---|---|
| brand.what_it_does | the site's description | research |
| messaging.proof | Sourced facts only; write without proof if none | v3; claims rules |
| messaging.promo | The promo found on the site, pre-checked; else none. `!` if the precheck hits | research; HCE |
| messaging.pains | Pack pain p1 per primary segment | pack |
| messaging.language | English | ENG my-rules default |
| messaging.sequence.email_plan angles | The email skill's rotation, approved at the writing step | ENG write-emails.md |
| targeting.secondary | Proposed: the pack's adjacent segments, accept or drop in the run | v3 |
| targeting.leave_outs | The pack's `leave_outs_default` for the primary | pack; v3 |
| targeting.split_rule | Over 500 companies: split by region, show counts first | ApeCard, v3 |
| targeting.signals | None (everyone tier B) | FW §9 suggestion |
| exclusions.country_tiers | Hard + all soft entries applied; `!` FATF grey list and Myanmar to verify | D6, D8 |
| exclusions.consent | Canada out; US, UK Ltd open; others with an LI note; counsel above 500 per region | D7 |
| exclusions.companies | The brand's own domain only; `none` otherwise | design |
| exclusions.contact_history | Skip bounced, replied, unsubscribed; one brand per company | ENG defaults §4, §6 |
| people.max_per_company | 3 (`!` the email skill's router says 2) | ENG defaults §2 |
| people.fallback | Founder or CEO at companies under 50 with no match | v3 |
| people.never_contact | The engine list minus roles the chosen ladder brings back | ENG defaults §1 |
| people.email_rules | Verified only, catch-all held, warn over 180 days | ENG defaults §3 |
| segments.basis | Region if GLOBAL or ≥2 regions with one buyer group; buyer type if ≥2 primary segments with different pains; else role | v3, ApeCard, ENG |
| segments.merge | Under 20 leads: merge into the nearest timezone (region) or the closest type | ENG defaults §6; plan |
| run.credit_cap | 500 total; above that, split by region and ask per part with the number | v3 |
| run.real_run / naming | Test run, `<List> \| TEST \| <Brand> \| <Segment>` | ENG defaults §7 |
| run.mailboxes | Mailboxes on the brand's domain, listed at the engine's mailbox step | ApeCard ("show me what is available") |
| run.senders | Each mailbox's own signature (%signature%) | ENG write-emails.md |
| run.timing | 09:00-17:00 Mon-Fri in each region's timezone; GMT+1 for mixed campaigns | design; v3 timezone rule |
| run.blackouts / waves | Year-end window applied if the run overlaps; waves default | v3 |
| run.start | When mailboxes are ready and any CTA page is live; never without your go | v3; ENG Fixed |
| run.order | Primary first, then secondaries if accepted | ApeCard |
| meta.success_metric / review_by | Positive replies + meetings; review after the first campaign | FW §4 |

---

## 3. Advanced bank (39 questions, 10 rounds)

Round plan: no question depends on another question in its own round.

| Round | Questions | Theme |
|---|---|---|
| R1 | A1 What, A2 Offer, A3 Proof, A4 Promo | Brand and offer |
| R2 | B1 Evidence, B2 Bad fit, C1 Buyers, C4 Size | Evidence and core targeting |
| R3 | C2 Secondary, C3 Leave out, C5 Facet 1, C6 Facet 2 | Company shape |
| R4 | C7 Fit filters, D1 Regions, E1 Roles, F1 Signals | Filters, regions, roles, signals |
| R5 | D3 Exclusions (+D3b), D4 Consent, D5 Exclude cos, E2 Order | Compliance and order |
| R6 | E3 Per company, E4 Fallback, E5 Never, F2 No signal | People rules |
| R7 | G1 Segment by, G2 Big lists, G3 Credit cap, G4 Run type | Segments and volume |
| R8 | H1 Pain, H2 Angles, H3 Sequence, H4 CTA | Messaging |
| R9 | H5 Language, I1 Mailboxes, I2 Timing, I4 Start | Sending |
| R10 | I3 Holidays, J1 Success, J2 Review | Calendar and review |

Shared with quick: A2 = Q1 `q.offer`, C1 = Q2 `q.buyers`, C4 = Q3 `q.size`, D1 = Q4 `q.regions`, E1 = Q5 `q.roles` (same ids, same texts). H3 and H4 split Q6 into its two halves.

### R1: Brand and offer

#### A1 `a.what`: header `What`, single
- Question: Which line best describes what the brand does?
- Fills `brand.what_it_does`. Source `research`: up to 3 phrasings (hero, meta description, first sentence of the about page), each ≤25 words, verbatim.
- Template: `"<phrasing>". From <page>. Sets the 'What it does' line the email skill reads to understand the offer. <Trade-off: shorter and broader | more specific>.`
- Static fallback (no site):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Your words, as typed (Recommended) | Uses the description you gave when you named the brand, word for word, as the 'What it does' line. Nothing from the website could be read, so check the wording: the email skill relies on this line to understand the offer. | 235 | what_it_does = rep text |
| B | Add the website first | Pause the questions so you can give the website address in Other. I then read it for free and rebuild every option from what it says. Best when the brand's site is live, because options built from the site fit far better. | 225 | restart ICP step 2 |

- Downstream: BRAND section; ENG step 6. Source: v3.

#### A2 `q.offer`: see §2.1.

#### A3 `a.proof`: header `Proof`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Sourced facts only (Recommended) | Only facts on the brand's own site or in the email skill's brand card, each stored with its URL. If there are none, emails go out without proof rather than with invented proof. Safest, since banks and acquirers read what the brands send. | 240 | proof.policy=sourced_only |
| B | Named clients or partners | Names live clients or partners, but only ones listed publicly on the brand's site or confirmed in writing by the sales lead. The strongest proof, and the riskiest if a name is wrong or not approved. Each name is stored with its source. | 240 | proof.policy=named_with_source; items from Other |
| C | Lookalikes of a public list | Points to the kind of companies already on a public directory or partner page, as RampMatch v3 did with a PSP catalogue, without naming any of them. Good for marketplaces. The list's URL is stored; no company name appears in an email. | 240 | proof.policy=lookalike_source; url from Other |

- Fills `messaging.proof`. Downstream: ENG step 6. Source: Dunford, proof required (FW-S13); HCE "no invented facts"; v3.

#### A4 `a.promo`: header `Promo`, single
- Fills `messaging.promo`. Source `research`: when the site shows a promo, the options are A "<promo> as written" (if the precheck passes) or "Reworded, no figures" (if it hits), B "No promo", C "Get the line approved".
- Template: `"<promo text>". <"Passes the pre-check" | "Hits '<pattern>': the claims rules forbid fee figures and percent signs">. <Effect: email 1 mentions it; the email skill has the final word>. <Trade-off>.`
- Example (ApeCard "0% fee", reworded option, ~245): "Launch offer, details on a call. The original '0% fee' hits the claims rules, which forbid fee figures and percent signs, so this wording names the offer without a number. Email 1 can mention it; the email skill has the final word."
- Static fallback (no promo found):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | No promo (Recommended) | Emails lead with the feature alone and make no offer. Nothing to clear with the sales lead, and nothing that reads as a price claim to the banks that see these emails. A promo can be added later with refine when one is approved. | 225 | promo.status=none |
| B | A free offer, no figures | A free listing, trial or set-up, worded without any number, percent sign or fee claim, for example 'list your brand for free'. It passes the pre-check, but the email skill still has the final word on whether and how it is said. | 235 | promo.text=Other; precheck |
| C | A promo needing approval | An offer with a figure, such as a fee discount. The claims rules allow it only if the sales lead approves the exact line in the email skill's approved lines. Until then the profile stores it as an open item and emails leave it out. | 235 | promo.status=needs_approved_line |

- Source: HCE compliance.md and Approved lines; ApeCard and v3 promos.

### R2: Evidence and core targeting

#### B1 `b.evidence`: header `Evidence`, single
- Fills `meta.evidence_level`, `exclusions.companies` (customers), lookalike seed candidates. Recommended: A for a new brand; C if the rep has named ≥5 customers in the chat.

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | None yet, a hypothesis (Recommended) | No live customers to learn from yet. The profile is marked as a hypothesis, built from the site, the pack and the reps' judgement, and the first campaign sets the baseline. Refine then adjusts it from real replies and deals. | 230 | evidence_level=hypothesis |
| B | A few, under five | Name them in Other. Their domains are excluded so they never get a cold email, and up to five become lookalike seeds, labelled as a hypothesis because a handful of customers cannot prove what converts. Good for a sharper first list. | 235 | customers -> exclusions; seeds candidates |
| C | Five or more customers | Name the best five in Other, the ones that bought fast or grew. They become lookalike seeds and are excluded from cold email, and their shared traits shape the size and segment answers. The profile is marked as evidence-based. | 225 | evidence_level=evidence; seeds |

- Source: Clay, closed-won (FW-S3); Clearbit (S10); Dunford (S13); lookalike caveats (S25).

#### B2 `b.badfit`: header `Bad fit`, multi

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | No data yet (Recommended) | No lost deals or bad-fit customers to learn from. The leave-out list comes from the pack and the reps' judgement instead, kept to about five items so it is enforced, not just listed. Refine adds to it as deals are lost. | 225 | none |
| B | Too small to onboard | Deals failed because the company was too small to pass onboarding or to be worth the work. Raises the size floor by one Apollo band, and the founder fallback then rarely applies. Fewer companies, but fewer dead ends. | 215 | size floor +1 band |
| C | Country or compliance | Deals failed on the country the company is based in, or on compliance checks. Name the countries in Other: they are added to the soft exclusion tier with this as the logged reason, and can be lifted again later with a new reason. | 230 | soft extra countries + reason |
| D | Wrong kind of company | Deals failed because the company was not really the buyer, such as a consultancy or a reseller. Name the kind in Other: it becomes a leave-out with keywords Apollo can exclude, or a manual check at review if Apollo cannot. | 225 | leave_outs + not_keywords or manual_checks |

- Source: anti-ICP, about five disqualifiers (FW-S36); Rework disqualifiers (S23).

#### C1 `q.buyers`: §2.2. C4 `q.size`: §2.3.

### R3: Company shape

#### C2 `c.secondary`: header `Secondary`, multi
- Fills `targeting.secondary`. Source `pack`: the `adjacent` segments of the primary, top 3 by score; the static A is always first.
- Template (B-D): `<Segment label>: <one line why it is adjacent>. Keywords: <2-3>. Searched as its own list after the primary, with its own pain. <Trade-off: more volume vs a second message to write>.`

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Propose them in the run (Recommended) | Lists the adjacent kinds of company as proposed secondaries, so the engine asks you to accept or drop each one at the start of the run, as RampMatch v3 asked. Keeps this profile focused on the primary group until the counts are known. | 245 | secondary.status=proposed |
| fallback B | No secondaries | Only the primary group is searched. One message, one list, the cleanest read on whether the ICP works. Adjacent kinds of company can be added with refine once the first campaign shows replies and meetings from the primary group. | 230 | secondary.status=none |

- Source: v3 ("propose secondaries for me to accept or drop").

#### C3 `c.leaveout`: header `Leave out`, multi
- Fills `targeting.leave_outs`; via build-apollo `q_not_organization_keyword_tags` (or `post_filters` if ignored). Source `pack`: the `leave_outs` most relevant to the primary; `leave_outs_default` pre-selected as Recommended.
- Template: `<Label>. Excluded with the Apollo phrases '<not_keyword 1>' and '<not_keyword 2>'; anything Apollo misses is dropped at review by name. <Why>. A few real targets that use these words may drop out.`
- Example (payments, psp_directories, ~245): "Other PSP directories and comparison sites. Excluded with the Apollo phrases 'payment directory' and 'psp comparison'; anything Apollo misses is dropped at review by name. They compete with a directory brand and do not buy listings."
- Static fallback (generic):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Agencies and consultancies | Consulting firms and digital or software agencies that use the industry's words because they serve it, not because they buy. Excluded with phrases such as 'consulting firm' and 'digital agency'; a few real targets may drop out. | 235 | leave_out agencies_consultancies |
| B | Media, blogs and events | News sites, trade publications and conference organisers that write about the industry. Apollo's keyword search returns them often, as the engine warns. Excluded with two-word phrases and checked again by name when the list is reviewed. | 235 | leave_out media_events |
| C | Directories and comparison sites | Business directories and comparison websites listing companies in the space. They are rarely buyers and may be competitors of a marketplace brand. Excluded with 'business directory' and 'comparison website', then checked by name at review. | 235 | leave_out directories |

- Source: FW-S23 ("disqualifiers shape the list"); v3 leave-outs; ENG prepare-list.md.

#### C5 `c.facet1`, C6 `c.facet2`: pack facets
- `ask_if`: the pack has ≥1 (C5) or ≥2 (C6) facets. The generic pack has none, so both are skipped.
- **Payments facet `rails`**, header `Rails`, single, "Which payment rails are in scope?". Recommended: crypto and fiat words both on the site -> A; only crypto words -> C; only fiat words -> B.

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Crypto and fiat (Recommended) | Both card or bank payment companies and crypto payment companies are searched, with crypto keywords added to the primary group. Widest list, as RampMatch v3 asked. Crypto firms bring more MiCA and sanctions checks into the review. | 235 | facets.rails=both |
| B | Fiat only | Card, bank transfer and alternative-method companies only; crypto keywords become exclusions and crypto segments are dropped. A cleaner story for banks and acquirers reading the emails, but it leaves out a fast-moving part of the market. | 235 | rails=fiat; crypto keywords -> not_keywords |
| C | Crypto only | Crypto gateways, ramps, wallets and exchanges only; fiat-only processors are dropped. Fits crypto products such as card issuing for wallets. Expect a smaller list and more firms in grey-list or restricted countries, which stay excluded. | 235 | rails=crypto |

- **Payments facet `high_risk`**, header `High-risk`, single, "Are high-risk specialists in scope?". Recommended: the site mentions high-risk -> A; otherwise B.

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Include them (Recommended) | High-risk payment specialists and merchant account providers are searched alongside the rest, as RampMatch v3 asked for both high-risk and mainstream PSPs. More targets, but more of them sit in countries on the soft exclusion list. | 235 | high_risk=include |
| B | Leave them out | High-risk phrases become Apollo exclusions, so specialists in iGaming, adult or nutra payments drop out. Use it when the brand or its partners cannot serve high-risk sectors. Some mainstream firms that mention high-risk may drop too. | 230 | high_risk=exclude |
| C | Only high-risk | Searches only high-risk payment specialists and merchant account providers. A sharp segment for brands built for high-risk sectors, with its own pains and message. Smaller list, and acquirer appetite changes often, so leave-outs need care. | 235 | high_risk=only |

### R4: Filters, regions, roles, signals

#### C7 `c.filters`: header `Fit filters`, multi

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Keywords only (Recommended) | Uses the segment keywords, size, regions and exclusions only. Every filter is free to run and proven in the engine. Best for a first campaign; extra filters can be added with refine once you know which companies reply. | 220 | no extra filters |
| B | Add a technology they use | Keeps only companies Apollo sees using a named tool, such as a crypto checkout. Very precise, but Apollo detects few payment tools and each one needs a free test first. Name the tool in Other; untested tools are dropped. | 225 | currently_using_any_of_technology_uids |
| C | Load a named list | Searches a list of domains instead of keywords, such as firms on a public licence register or a competitor's partner page. The most exact list; it must be imported by hand first. Paste the source in Other; its URL is stored. | 230 | q_organization_domains_list (source url) |
| D | Lookalikes of customers | Adds up to five customer companies as seeds for Apollo's lookalike filter, labelled a hypothesis. Needs the customers named in the Evidence question. The filter is not yet tested on the free search, so it is checked before use. | 230 | lookalike_organization_ids (≤5) |

- Source: technographics (FW-S7); PA §1b; lookalike caveats (FW-S25).

#### D1 `q.regions`: §2.4. E1 `q.roles`: §2.5.

#### F1 `f.signals`: header `Signals`, multi (max 3 + "none")
- Fills `targeting.signals`; via build-apollo `apollo.signal_overlay`. Source `pack`: `segment.signals` of the primary segments, ranked apollo > register > research. Up to 3 options, then the static "No signals yet" last (or first, and Recommended, when Apollo is off or the signal params tested `ignored`).
- Descriptions for pack signals are stored per signal in the pack (static per signal):

| Signal | Label | Description | ~Chars |
|---|---|---|---|
| hiring_payments_roles | Hiring payments roles | Companies with open jobs such as head of payments or payments manager posted in the last 90 days: they are building out payments now. Found with Apollo's job filters, which are tested free first. Ranks them into tier A; nobody is dropped. | 240 |
| hiring_partnerships | Hiring partnerships or BD | Companies with open partnerships or business development jobs posted in the last 90 days: they are investing in partner channels. Found with Apollo's job filters, tested free first. Ranks them into tier A and gives email 1 its angle. | 235 |
| recent_funding | Raised money this year | Companies whose latest funding round is dated in the last 12 months: new money often funds new products. Apollo has no funding-stage filter, only the date and amount, so stage is not used. Ranks into tier A; nobody is dropped. | 230 |
| headcount_growth | Growing headcount | Companies whose headcount grew by a fifth or more in 12 months, a sign they are scaling and adding partners. Apollo needs both the period and the growth range set, and the filter is tested free before use. Ranks into tier A only. | 235 |
| crypto_checkout_tech | Uses a crypto checkout | Companies Apollo sees using BitPay or Coinbase Commerce, the two crypto checkouts it detects. They already take crypto, so card or fiat settlement offers fit. A fit filter, not a timing signal; it narrows the list a lot. | 225 |
| mica_casp_authorised | New MiCA licence | Crypto firms newly authorised on ESMA's MiCA register in the last 180 days, loaded as a domain list. A new licence often brings new products. The register file is imported by hand, so this adds a manual step before the run. | 230 |
| new_licence_emi_pi | New EMI or PI licence | Firms newly listed on the EBA register of payment and e-money institutions in the last 180 days, loaded as a domain list. A new licence needs revenue lines. Imported by hand from the register, so it adds a manual step. | 225 |
| competitor_customer | Buys from a competitor | Companies publicly named as customers or partners of a competitor, found with the engine's market research step; only confirmed pairings are used. They have the need and the budget. Free, but the research takes a separate step. | 230 |

- Static option, always present:

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| last (or first) | No signals yet | Every company that fits is treated alike (tier B) and no timing filter is run. Simplest and fully free, and the first campaign still sets a baseline. Signals can be added with refine once you know which companies reply. | 225 | signals=none |

- Generic pack signals use the same texts for `recent_funding` and `headcount_growth`. `hiring_buyer_title` uses the template: "Companies with open jobs for <tier 1 title> posted in the last 90 days: they are building the team the product serves. Found with Apollo's job filters, tested free first. Ranks them into tier A; nobody is dropped."
- Source: Clay, fit vs intent, max 2-3 signals (FW-S3, S4, S5); PA §2c.

### R5: Compliance and order

#### D3 `d.tiers`: header `Exclusions`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Hard and soft tiers (Recommended) | Hard: Cuba, Iran, North Korea, Crimea, Donetsk and Luhansk, never targeted. Soft, on by default: Russia, Belarus, Syria, Myanmar, other occupied Ukrainian regions, the FATF grey list (to verify) and Canada. Fits banks' scrutiny. | 229 (counted) | all entries applied |
| B | Lift a soft country | Keeps both tiers but allows one or more soft-tier countries, for example where the brand is licensed or has partners. Name them in Other; the next question asks the reason, which is saved in the profile and shown in every brief. | 230 | -> D3b |
| C | Add more countries | Keeps both tiers and adds countries the brand cannot serve, for example where its partners do not operate. Name them in Other; they join the soft tier with your reason, so a later run can lift them again if things change. | 225 | soft extra + reason |

- A request to lift a hard-tier country is refused in one line that names the basis (OFAC FAQ 10).

#### D3b `d.liftwhy`: header `Reason`, single (only after D3 = B; asked in the next round, or as a follow-up call in the same step)

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Brand serves there (Recommended) | The brand or its regulated partners are licensed for, or already serve, companies based there. Saved as the reason with today's date. Hard-tier countries cannot be lifted for any reason, and the lift is shown in every brief. | 225 | soft_lifted scope=profile |
| B | Counsel cleared it | Legal or compliance has confirmed outreach to companies based there is fine for this brand. Saved as the reason with today's date; add who cleared it and when in Other if you can, so the next rep can see it at a glance. | 225 | soft_lifted scope=profile |
| C | This run only | A business reason for one run only, typed in Other. Use it for a test in a new market. The country is allowed for the next run and then goes back on the soft list automatically, and the run prompt shows it under the run-only rules. | 240 | soft_lifted scope=next_run |

#### D4 `d.consent`: header `Consent`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Team default by region (Recommended) | Canada out under CASL. US and UK limited companies open, with sole traders and free-mail addresses skipped in the UK. Elsewhere allowed with a logged legitimate-interest note, flagged for counsel before sending to more than 500 in a region. | 245 | consent=defaults |
| B | Include Canada, with checks | Lifts Canada for this brand, for example a Canadian-registered brand. Only published business addresses that fit the role are used, the sender is clearly identified and every email has a working unsubscribe, as the email skill's CASL note requires. | 250 | CA lifted (reason) + CASL lines |
| C | UK and US only | Targets only the two markets whose rules were confirmed from primary guidance, and drops the EU and other regions. The safest choice, but it cuts the EU, which is a core region for several brands. Use until counsel reviews the rest. | 225 | regions narrowed to GB, US |

- Source: D7; PA §4b; HCE compliance.md.

#### D5 `d.companies`: header `Exclude cos`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Customers, partners, rivals (Recommended) | Leaves out the brand's own customers, partners and direct competitors, plus the brand itself. Paste names or domains in Other, or say where the list is. Matched on all known domains in Apollo, so a renamed company is still caught. | 230 | exclusions.companies from Other |
| B | Nothing extra | No company list beyond the defaults: the brand's own domain, anyone who bounced, replied or unsubscribed before, and any company another brand has contacted. Fine for a brand with no customers yet; the brief records 'none' explicitly. | 235 | companies=none |
| C | Import a file | Use a CSV of company names or domains that you name in Other, such as a CRM export. Large lists are fine. Only names and domains are read, never people, and the domains are stored in the profile so every run of this brand skips them. | 232 | companies from file (names/domains only) |

- Source: Rework account disqualifiers (FW-S23); ENG defaults §4; v3.

#### E2 `e.order`: header `Order`, single
- Fills `people.priority_order` order. Option A is runtime (E1's ladder); B and C are static.
- Template A: `<1. tier 1>, <2. tier 2>, <3. tier 3>, then <rest>. When a company has more than the limit, the top people in this order are kept. <Engine relation clause>.`

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | This order (Recommended) | (runtime, from E1) | n/a | ladder order |
| B | Most senior first | Ranks people only by seniority, founders and C-suite first, then heads, directors and managers, whatever their department. Simple and close to the engine's own sort, but a CEO may crowd out the partnerships head who really decides. | 230 | order by seniority |
| C | Function first | Ranks by department first, in the order of the chosen roles, then by seniority inside each department. Puts the real decision makers on top in larger companies. Saved as a run rule, since it changes the engine's order. | 220 | order by function then seniority |

### R6: People rules

#### E3 `e.max`: header `Per company`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | At most 3 (Recommended) | The engine's default and what both rep briefs asked for. Three people reach the decision maker, a champion and a backup without the same email landing on many desks. Note the email skill's router says 2; the run's pre-checks flag it. | 230 | max=3 |
| B | At most 2 | Matches the email skill's router rule of two contacts per company per sequence. Fewer emails per office and less spam risk, but one less chance to reach the real decision maker. Saved as a run rule, passed to the engine's sort step. | 230 | max=2 |
| C | Only 1 | One person per company, the top of the role order. The lightest touch and the cleanest for small companies, but replies depend on one inbox. Best for very small firms or a sensitive market. Saved as a run rule for this brand. | 225 | max=1 |

- See QUESTIONS_FOR_USER Q2 in the design review: if the user picks "2 by default", A and B swap.

#### E4 `e.fallback`: header `Fallback`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Founder or CEO under 50 (Recommended) | At a company under 50 people where nobody matches the chosen roles, take the founder or CEO instead, as RampMatch v3 did. Small firms often have no partnerships or payments head, so this keeps good small companies in the list. | 225 | fallback below 50, up_to 1 |
| B | Founder or CEO at any size | Wherever nobody matches the chosen roles, take the founder or CEO, whatever the company's size. Keeps more companies in, but at large firms the CEO rarely answers cold email about one product, so expect fewer replies there. | 225 | fallback any size |
| C | No fallback | A company with nobody in the chosen roles is skipped and logged with that reason. The cleanest list, and the log shows how many companies were lost this way, which tells you whether to widen the roles in a later version. | 225 | fallback=none |

#### E5 `e.never`: header `Never`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Engine list, adjusted (Recommended) | The engine's never-contact roles, minus any the chosen roles bring back in. HR, legal, compliance, design, support and junior roles always stay out. Any role brought back is shown under the run-only rules, as RampMatch v3 did. | 230 | never = default - delta |
| B | Engine list as is | Marketing, sales, business development, affiliates, HR, legal, compliance, design, support and junior roles are all skipped. No override at all. Pick this only if the chosen roles do not include any of them, or they will be dropped. | 240 | never = default |
| C | Add more roles | Keeps the adjusted engine list and adds roles you name in Other, such as finance at a brand sold to product teams. Added roles go into Apollo's excluded titles, so they never reach the sort step and never cost a credit. | 225 | never += Other; person_not_titles |

- `validate` rejects a profile whose `never_contact` contains a role that is also in `priority_order`.

#### F2 `f.nosignal`: header `No signal`, single (asked only if F1 picked ≥1 signal)

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Tier B, send anyway (Recommended) | Companies that fit but show no signal are still emailed with the standard segment message, after tier A. Nothing good is held back, and the first campaign shows whether signals matter for this brand at all. Tier C near-fits stay a small test. | 250 | tiers A then B; C ≤20% |
| B | Tier A first, rest later | Only companies with a live signal go into the first campaigns; the rest wait for a second wave. Sharper first emails and fewer credits up front, but a smaller first list and slower learning about the wider market. | 220 | tier A only, B in wave 2 |
| C | Signals as angle only | Every company that fits is emailed at once, and a signal only changes the first line of its email, not the order. Simplest to run. Loses the chance to spend credits on the warmest companies first if the cap is reached. | 220 | no ordering by tier |

### R7: Segments and volume

#### G1 `g.basis`: header `Segment by`, single (static_ranked)
- Recommended: ≥2 primary segments with different pains -> B; GLOBAL or ≥2 regions -> A; otherwise C. C is never Recommended when `categories_mode = replace` (the role groups finance, leadership and tech do not fit replaced roles).

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | By region | One campaign per region (LATAM, NA, EU, MEA, SEA, rest of APAC), sent in each region's timezone, as RampMatch v3 did. Best with one buyer group across many countries. A region under 20 leads merges into the nearest timezone. | 235 | basis=region; merge=nearest_timezone |
| B | By buyer type | One campaign per kind of company, such as wallets, exchanges and gateways, each with its own pain and angle, as the ApeCard brief asked. Best when buyer types differ. A type under 20 leads merges into the closest type. | 225 | basis=buyer_type; merge=closest_type |
| C | By role (engine default) | One campaign per role group: finance, leadership and tech, the engine's default split, because the same product hurts a CFO and a CTO in different places. Best for one buyer type in one region. Groups under 20 leads merge. | 230 | basis=role; merge=engine |

#### G2 `g.split`: header `Big lists`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Split by region over 500 (Recommended) | If more than 500 companies qualify, split them by region and show the count per region before finding people, as both rep briefs asked. Keeps each list workable and lets you approve credits region by region. The 500 matches the engine's own stop point. | 260 | split 500 by region |
| B | Split by buyer type | If more than 500 companies qualify, split them by kind of company first, then by region if a type is still over 500. Fits brands with several buyer types. Counts are shown per type before people are searched, and credits are approved type by type. | 245 | split 500 by type then region |
| C | Tighten filters instead | If more than 500 companies qualify, stop and tighten the keywords or size first, since a list that big usually means a loose filter, as the engine warns. Slower, but the list stays focused on the best-fitting companies. | 225 | split=tighten |

#### G3 `g.credits`: header `Credit cap`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | 500, split and ask (Recommended) | Never more than 500 Apollo credits in total without asking. If the list needs more, it is split by region and you approve an allowance for each part, with the number, as RampMatch v3 set. Every spend still needs your named yes. | 235 | cap 500; above: split_and_ask |
| B | 250 to test first | Caps the first run at 250 credits, enough for a test list across one or two segments. Learn which segments reply before spending more. Every spend still needs your named yes, and the cap can be raised with refine. | 215 | cap 250 |
| C | 1,000 for a full run | Allows up to 1,000 credits before asking, for a brand going live across several regions. Fewer pauses, but more spent before results come in. Each spend still needs your named yes with the number; this cap only sets the ceiling. | 225 | cap 1000 |

- `validate` rejects anything that reads as pre-approval (ENG defaults §5 Fixed).

#### G4 `g.real`: header `Run type`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Test run (Recommended) | Campaign names carry TEST, the engine's default, so the team can tell trial runs from real ones in Smartlead and in the log. Campaigns are drafts either way. Switch to real in refine once the list and emails are approved. | 225 | real_run=false |
| B | Real run | Campaign names drop TEST, as RampMatch v3 asked, with the pattern '<List> \| <Brand> \| <Segment>'. The engine allows this on your word, and this profile records it. Campaigns are still created as drafts that you start yourself. | 230 | real_run=true |

### R8: Messaging

#### H1 `h.pain`: header `Pain`, single (one question per primary segment, max 2; the rest default to pack p1)
- Fills `messaging.pains[]`. Source `pack` + site. Options: A = p1 or p2, whichever the site's wording supports (Recommended); B = the other; C = "Both, one per email".
- Template A/B: `"<pain text>". The situation <segment label> are in, from <pack | site page>. Email 1 opens on it; later emails rotate angles. Stated as their problem, never as a promised result. <Trade-off>.`
- Every pain text passes `claims-precheck` before it is offered.

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| C (static) | Both, one per email | Email 1 opens on the first pain and a later email on the second, so each email has its own angle, as the engine requires. Covers more readers, but each email has less room for the feature and the call to action. | 215 | pains=[p1,p2] |
| fallback B (generic, no pack pains) | Type the pain | Describe in Other the problem these companies have that the brand solves, in a sentence. It is stored word for word, checked against the claims rules, and used for email 1's opening. Best when you hear it on calls every week. | 220 | pains=[Other] |

- Source: CHAMP and GPCT, challenges first (FW-S18, S21); persona pains by vertical (S30).

#### H2 `h.angles`: header `Angles`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Email skill's rotation (Recommended) | The email skill proposes its rotation for the brand, one new angle per email, and you approve it at the writing step. It knows which angles stay inside the claims rules, so this is the safest and fastest choice for a first run. | 225 | angles=email_skill |
| B | Feature, pain, then proof | Email 1 leads with the feature and any promo, email 2 with the segment's pain, email 3 with proof such as lookalike companies. A clear story arc. Saved as the angle order; the email skill still checks every line. | 215 | angles=[feature,pain,proof] |
| C | I'll name them | Type the angle of each email in Other, in order, for example 'free listing, then how matching works'. They are used as written if they pass the claims rules; if one does not, you get a compliant version to approve. | 215 | angles=Other |

#### H3 `h.sequence`: header `Sequence`, single (static_ranked; B is Recommended when a blackout overlaps)

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | 3 emails: 0, +2, +3 (Recommended) | The engine's default: email 1 on day 0, email 2 two days later and email 3 three days after that, each with a new angle and the later ones in the same thread. Nothing to override, and enough touches to get a reply. | 215 | 3, [0,2,3] |
| B | 2 emails, second in thread | Email 1, then a reply in the same thread four days later, as RampMatch v3 did. Shorter, kinder over holidays and easy to schedule around a blackout. Fewer touches, so fewer replies; saved as a run rule, since the engine's default is three. | 245 | 2, [0,4] |
| C | 4 emails, last a short close | The default three plus a short closing email a few days later, which the engine allows when the rules ask for four. One more chance to reply, but more load on the mailboxes and more risk of annoying the reader. Saved as a run rule. | 240 | 4, [0,2,3,4] |

#### H4 `h.cta`: header `CTA`, single
- Source `research` (URLs, as Q6's builder). Template: `<CTA type> at <URL>. <"Page opened fine" | "Page could not be opened">. The email skill keeps links out of email 1, so email 1 asks for a reply and later emails carry the link. <Start rule: must be live>.`
- Static fallback:

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Ask for a reply (Recommended) | Every email ends with a short question the reader can answer in one line, with no link. Best for deliverability and needs nothing to be ready before the start. Replies come to the sending mailbox, so someone must watch it. | 220 | cta.type=reply |
| B | Book a call | Later emails link to a booking page you give in Other; email 1 asks for a reply, since the email skill keeps links out of it. Saves back-and-forth, but the page must be live, and the start check confirms it before a start is offered. | 235 | cta.type=call, in_emails=[2..] |
| C | Fill in a form | Emails point to a sign-up or partner form on the brand's site, given in Other, as RampMatch v3 did. Good for partner programmes. The form must be live and working before any start is offered, and that is checked. | 215 | cta.type=form |

### R9: Sending

#### H5 `h.lang`: header `Language`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | English (Recommended) | Every email in English, the engine's default and what all rep briefs used. Works for most business buyers in every region and is the simplest to check against the claims rules. Replies in other languages are handled by the reps by hand. | 240 | language=English |
| B | Local language by region | Spanish or Portuguese for LATAM and the local language elsewhere where the email skill can write it, English otherwise. Warmer opening, but every version needs the claims check and a reader for that language. Saved as a run rule. | 230 | language=by_region |
| C | English plus LATAM | English everywhere except LATAM, which gets Spanish, or Portuguese for Brazil. A middle path: the local language where it is likely to matter most, with two extra versions to check. Needs a reader for each language before approval. | 235 | language=en+latam |

#### I1 `i.mailboxes`: header `Mailboxes`, single
- `run.mailboxes.domain` is pre-filled from the website's domain. Senders and addresses go to `local.json` (design decision 20).

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Brand domain, check later (Recommended) | Uses mailboxes on the brand's own domain, as found in Smartlead at the mailbox step, with each mailbox's own signature as the sender. Nothing personal is stored here. The engine shows which are warmed up before you attach any. | 225 | mailboxes.domain; senders=from_signatures |
| B | Name the senders | Name each sender and their title, with the mailbox address, in Other. They are saved in a local file that git ignores, and filled into your copy of the run prompt so the engine checks each one exists and is warmed up. | 215 | senders -> local.json; titles -> profile |
| C | Senders, with a date gate | As naming the senders, plus a date before which a mailbox must not be attached, for example while it is still warming up, as RampMatch v3 set. On or after that date the mailbox still has to pass the ready check. | 210 | + mailbox_gates |

#### I2 `i.timing`: header `Timing`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Office hours, local (Recommended) | 09:00 to 17:00, Monday to Friday, in each campaign's region timezone, and GMT+1 for a campaign that mixes regions. Emails land in the working day. The engine shows the timezone it proposes for each campaign for your answer. | 225 | 09:00-17:00 Mon-Fri, region tz, mixed UTC+01:00 |
| B | 09:00 to 21:00, local | 09:00 to 21:00, Monday to Friday, in each region's timezone, GMT+1 for mixed campaigns, as RampMatch v3 set. A longer window spreads the load over fewer days, but evening emails sit unread until the next morning. | 215 | 09:00-21:00 |
| C | One timezone for all | Every campaign sends 09:00 to 17:00, Monday to Friday, in one timezone you name in Other. Simplest to schedule and check, but companies far from that timezone get emails at night and may reply less. Fits a single-region run. | 220 | fixed tz |

#### I4 `i.start`: header `Start`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | When checks pass (Recommended) | As soon as every attached mailbox is ready and any CTA page is live with a working form. The engine shows both results before it offers a start, and still never starts anything until you ask for it and confirm. | 210 | start=asap_after_checks |
| B | On a set date | Not before a date you give in Other, and only once the same checks pass. Useful for a product launch or after a holiday. The engine still never starts a campaign itself: it reports the checks on that date and waits for your go. | 220 | start=date |
| C | Hold until I say | No start date at all: campaigns stay as drafts after loading until you say the word in a later chat. Use it when something outside the run, such as a partner's approval, must happen first. The checks still run when you return. | 220 | start=hold |

### R10: Calendar and review

#### I3 `i.holidays`: header `Holidays`, single
- Source: `data/blackouts.json` + `run.blackouts`, against start date + sequence span. Asked with templates when there is an overlap; with the static set otherwise.
- Templates (overlap):
  - A "Waves around <window name> (Recommended)": `No email from <from> to <to>. Wave A gets email 1 before it and later emails from <first weekday after>; leads that do not fit go in wave B after it. The engine shows the wave A count at 25 per mailbox per day and a calendar.` (~235 instantiated for year-end 2026)
  - B "Start after <window name>": `All campaigns start on <first weekday after> with normal delays. The simplest plan, with no split into waves, but nothing goes out for <n> days and the first replies come later. Fine if the list is not time-sensitive.` (~220)
  - C "No pause": `Emails go out through <from> to <to> as normal. Fastest, but many readers are away over this period and the emails may sit unread under holiday mail. Not recommended for partner outreach, which needs a considered reply.` (~225)
- Static (no overlap):

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | No pause needed (Recommended) | No known blackout falls inside this run's dates, so emails go out on the normal schedule. If a local holiday matters, such as a national holiday in one region, pick the next option and type its dates in Other. | 215 | blackouts=[] |
| B | Add a blackout | Type the dates and the regions in Other, for example a national holiday. No email is sent to those regions on those dates, and later emails are pushed past them. Saved in the profile, so the next run of this brand sees it too. | 220 | blackouts += Other |

#### J1 `j.metric`: header `Success`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | Positive replies and meetings (Recommended) | A segment works if it brings positive replies and booked meetings, counted per segment. Replies alone mislead, and small lists only give a direction. Refine uses this to decide what to keep, narrow or drop in the next version. | 225 | success_metric=positive_and_meetings |
| B | Meetings only | Only booked meetings count. The truest measure of fit, but meetings are few, so most segments will be too small to judge for several campaigns. Good for brands with a long sales cycle where replies rarely mean intent. | 215 | meetings |
| C | Any reply | Every reply counts, positive or not. Gives a reading fastest on small lists, but out-of-office notes and 'not interested' inflate it, so it can keep a weak segment alive. Use it only for a first quick test of a brand-new market. | 225 | any_reply |

#### J2 `j.review`: header `Review`, single

| Opt | Label | Description | ~Chars | Sets |
|---|---|---|---|---|
| A | After the first campaign (Recommended) | Review when the first campaign's sequence has finished for every lead, usually two to three weeks after the start. The first real numbers for this brand arrive then, and refine sets the next review date from that point onward. | 225 | review_by = last scheduled email + 14d |
| B | Monthly | Review on the same day each month, whatever has been sent. Keeps the profile fresh while volumes are low, though early months may show too little data to change anything. The review date is saved and shown in each brief. | 220 | +30d |
| C | Quarterly | Review every three months, the cadence vendors such as Apollo suggest for an ICP. Less effort, and more data per review, but a weak segment can run for weeks before anyone looks. Signals and exclusions may date in between. | 225 | +90d |

---

## 4. Refine bank (2 rounds)

Round 1: RF1, RF2 (one per segment with data, max 3), RF3. If RF2 needs more than 2 questions, RF3 moves to round 2.
Round 2: RF4, RF5, RF6.

#### RF1 `r.trigger`: header `Trigger`, multi
- Recommended: whatever the rep's message already contains; else A.

| Opt | Label | Description | ~Chars |
|---|---|---|---|
| A | Campaign results (Recommended) | Numbers from Smartlead per segment: delivered, replies, positive replies and meetings, pasted here or read from Smartlead if connected. Counts only are kept. Small numbers are labelled directional and do not drive changes on their own. | 240 |
| B | Won or lost deals | Companies that signed or dropped out, with a reason such as compliance, size or a competitor. Won companies are excluded from cold email and can seed lookalikes; lost reasons can become leave-outs or soft country exclusions. | 230 |
| C | Rep notes | What you heard on calls or in replies, typed in Other, such as 'talk to our BD head' or 'we only work with licensed PSPs'. Summarised in three lines in the changelog. Strong for roles and leave-outs even when numbers are small. | 230 |
| D | Scheduled review | The review date in the profile has come, with or without new data. Checks dates on the exclusion lists, such as the FATF grey list after its plenary, and asks whether anything in the market or the offer has changed. | 215 |

#### RF2 `r.segment`: header = segment label (≤12 chars, e.g. `LATAM`), single
- Options are built from the sample-size rules (design §8.2). "Pause" is offered only when the 100+ rule allows it. Recommended: "Keep" below 100 delivered; otherwise by the suggestion rules (design §8.2).
- Template prefix for each option: `<Segment>: <n> delivered, <p> positive, <m> meetings (<"too early" | "directional" | "comparable">). ` followed by the static text below, shortened if needed to stay ≤300.

| Opt | Label | Static text | ~Chars |
|---|---|---|---|
| Keep | Keep as is | Keep it unchanged so the next campaign adds data to it. The right call when a segment has under 100 delivered emails, since a reply rate on so few sends is mostly luck. Its numbers stay in the changelog for the next review. | 225 |
| Narrow | Narrow one thing | Change one thing only, such as the size floor, one leave-out or the top role, based on what the replies said. One change per version keeps cause and effect readable next time. Name the change in Other if it is not suggested. | 225 |
| Merge | Merge into <neighbour> | Fold this segment into its nearest neighbour by timezone or buyer type, so its leads get a bigger campaign with one message. Good for a small segment that is not failing, just thin. The merge is recorded in the changelog. | 220 |
| Pause | Pause it | Stop sending to this segment in the next run. Offered only with 100 or more delivered, no positive replies and at least three negative replies sharing one reason. The reason is logged, and refine can bring the segment back. | 225 |

#### RF3 `r.roles`: header `Roles`, single
- Option A is runtime when the wrong-person rule fires: `Move <role> up: <k> of <n> coded replies pointed to <role>. Moves it to tier <t> (or adds it), a single change. Small numbers, so it is a direction to test, not proof; the next campaign checks it.` (~230)

| Opt | Label | Description | ~Chars |
|---|---|---|---|
| B (A if no rule fires) | Keep the order | Keeps the role order as it is. The right choice when few replies were coded or none pointed at another role. The order is checked again at the next review, when more replies have been coded with the same reason codes. | 225 |
| C | Change it myself | Type the new order or the role to add in Other, for example 'BD before sales'. Saved as one change in this version, with your note as the reason. If the role is on the engine's never-contact list, it becomes a run-only rule. | 230 |

#### RF4 `r.exclusions`: header `Exclusions`, multi
- Recommended: A if any deal was won; C if the country rule fires; else D.

| Opt | Label | Description | ~Chars |
|---|---|---|---|
| A | Add won customers | Companies that signed are added to the company exclusions so they never get a cold email, and up to five become lookalike seeds for the next search, labelled a hypothesis until more deals confirm the pattern. | 220 |
| B | Leave out a kind | Lost or bad-fit companies shared a type, such as resellers or consultancies. It becomes a leave-out with Apollo exclusion phrases, or a manual check at review where Apollo cannot express it. Name the type in Other if not suggested. | 235 |
| C | Soft-exclude a country | Two or more deals were lost on the same country for compliance reasons. The country joins the soft tier with that reason logged, so it is skipped by default from now on and can be lifted again later with a new reason. | 210 |
| D | No change | Keeps the exclusions as they are. Fine when no deals were won or lost since the last version. Exclusion data past its review date, such as the FATF grey list, is still flagged in the brief for someone to check. | 210 |

#### RF5 `r.message`: header `Message`, single

| Opt | Label | Description | ~Chars |
|---|---|---|---|
| A | Keep the messaging (Recommended) | Keeps pains, angles, promo and call to action as they are. Best when numbers are small or replies did not complain about the message. Changing the message and the targeting at once hides which change made the difference. | 225 |
| B | New angle for one segment | Changes one email's angle for one segment, for example to the competitor angle when several replies said they use a competitor. The email skill writes it at the next run. Recorded as the single change for that segment. | 220 |
| C | Change the offer | The promo, proof or call to action changed, such as a new free offer or a form that is now live. Type it in Other; it is pre-checked against the claims rules before saving, and the email skill has the final word. | 210 |

#### RF6 `r.save`: header `Save`, single

| Opt | Label | Description | ~Chars |
|---|---|---|---|
| A | Save as v<N+1> (Recommended) | Saves the changes as version <N+1> with a changelog entry: why, what changed from what to what, the sample sizes and the next review date. The brief and run prompt are re-rendered. Committed to git only after your yes. | 225 |
| B | Save as a draft | Saves the new version marked draft, with a one-line note, so the run prompt says 'draft profile' and nobody runs it by mistake. Good when the changes need the sales lead's look first. A later refine or edit can mark it approved. | 225 |
| C | Discard | Throws away this session's changes and keeps the saved version exactly as it was. Nothing is written or committed. The inputs you gave are not kept anywhere, so paste them again next time if you want them considered. | 215 |

---

## 5. Cut list (asked by nobody, used by nothing downstream)

| Considered | Why cut | Source |
|---|---|---|
| Prospect budget (BANT) | Not knowable before a reply; invites invented figures | FW §3 |
| Decision process, metrics, champion/blocker map (MEDDIC) | Call-stage; no Apollo filter | FW §3 |
| Revenue range | Currency undocumented | PA §1a |
| Funding stage | No Apollo filter; funding date used instead | PA §1a |
| Department headcount | No API parameter | PA §1a |
| Demographic and psychographic persona traits | Consumer-style; no filter | FW-S11 |
| HQ vs person location for targeting | Apollo company location is HQ only; person location is used only for consent exclusions | PA §1a |
| `include_similar_titles` | Fixed: true for search, false for counts (ENG research-market.md) | ENG |
| Email quality | Engine rule (verified only; catch-all held); shown, not asked | ENG defaults §3 |
| Minimum segment size | Team default: merge under 20 (plan) | plan.md |
| Signal recency | Stored per signal (`recency_days`); not worth a question | FW-S4 |
| TAM sanity question | Shown as Apollo counts in the research report instead | FW-S5 |
| Campaign order | Low value; defaulted (primary first) | ApeCard |
| Test email recipients | The engine cannot send tests; kept as an optional `local.json` field, rendered if present | v3 |
| "Outcome to optimise" (Clearbit) | Folded into J1 | FW-S10 |
