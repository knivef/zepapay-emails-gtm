# ICP Frameworks Research Ledger

Prepared by Vesper, Intelligence Scout (Lodestar Syndicate). Research date: 2026-12-10.
Purpose: ground an MCQ walkthrough skill that produces an ICP for ZepaPay's cold-email engine (Apollo search, Smartlead sending).

## How to read this ledger

- **Source types:** `primary` = framework author's own page/book/talk or the company's own product docs; `practitioner` = named operator or independent publisher; `vendor blog` = vendor marketing/content (a lead, not proof); `secondary` = summary of someone else's work.
- **Verification level:** most pages were fetched and read. Where I only saw a search-result snippet, or the page returned HTTP 403, the row says **(search-snippet only)** or **(fetch blocked)**. Nothing here is filled from memory.
- **Dates:** only given where the page or search result showed one. Otherwise `n.d.` (not dated on page).
- **Not found** items are collected in section 8.
- Source IDs (S1...) are used in the question list at the end.

## Source index

| ID | Source | URL | Type |
|---|---|---|---|
| S1 | Winning by Design, ICP Development | https://winningbydesign.com/deploy/icp-development/ | primary (WbD) |
| S2 | Winning by Design, "How to uncover your ICP" blueprint | https://winningbydesign.com/resources/blueprints/how-to-uncover-your-icp | primary (WbD) |
| S3 | Clay, Ideal Customer Profile guide | https://www.clay.com/guides/ideal-customer-profile | vendor (Clay's own playbook) |
| S4 | Clay, How to identify buying signals | https://www.clay.com/guides/how-to-identify-buying-signals | vendor (Clay's own playbook) |
| S5 | Clay, Practical guide to GTM engineering | https://www.clay.com/gtm-engineering/guide | vendor (Clay's own playbook) |
| S6 | Clay, Total addressable market guide | https://www.clay.com/guides/total-addressable-market | vendor (Clay's own playbook) |
| S7 | Apollo, "What does ICP mean in sales" | https://www.apollo.io/insights/icp-meaning-sales | vendor blog (Apollo) |
| S8 | Apollo Knowledge Base, Identify your ICP | https://knowledge.apollo.io/hc/en-us/articles/4416471135245-Identify-Your-Ideal-Customer-Profile-ICP | vendor docs (fetch blocked; search-snippet only) |
| S9 | Apollo, How to prioritize accounts for outbound | https://www.apollo.io/insights/how-to-prioritize-accounts-when-planning-an-outbound-strategy | vendor blog (Apollo) |
| S10 | Clearbit, Ideal Customer Profile book, ch. 3 | https://clearbit.com/resources/books/ideal-customer-profile/data-driven-icp | vendor (Clearbit) |
| S11 | Salesforce, What is an ICP | https://www.salesforce.com/blog/ideal-customer-profile/ | vendor blog (Salesforce) |
| S12 | April Dunford, "A quickstart guide to positioning" (Lenny's Newsletter) | https://www.lennysnewsletter.com/p/positioning | primary (author, guest post) |
| S13 | Commoncog, Obviously Awesome summary | https://commoncog.com/obviously-awesome/ | secondary (book summary) |
| S14 | Geoffrey Moore on finding your beachhead (Lenny's Newsletter) | https://www.lennysnewsletter.com/p/geoffrey-moore-on-finding-your-beachhead | primary (author interview page; takeaways only, no transcript) |
| S15 | Christensen on Jobs to be Done (jobstobedone.org) | https://jobstobedone.org/radio/clay-christensen-on-jobs-to-be-done/ | primary (author, hosted by the JTBD community) |
| S16 | Bob Moesta on JTBD (Intercom podcast) | https://www.intercom.com/blog/podcasts/bob-moesta-on-unpacking-customer-motivations-with-jobs-to-be-done | practitioner (search-snippet only) |
| S17 | Salesforce, MEDDIC | https://www.salesforce.com/blog/meddic-sales/ | vendor blog (Salesforce) |
| S18 | HubSpot, GPCT(BA/C&I) | https://blog.hubspot.com/sales/gpct-sales-qualification | primary (HubSpot's own framework) |
| S19 | IBM partner BANT templates | https://public.dhe.ibm.com/partnerworld/pub/swg/emea_bant_template.pdf | primary (IBM; seen in search results only, not opened) |
| S20 | BANT origin summaries (Built In, Mailchimp, Umbrex) | https://builtin.com/sales/bant | vendor blog / secondary (search-snippet only) |
| S21 | CHAMP summaries (Rework, Salesmate) | https://resources.rework.com/libraries/pipeline-management/champ-framework | secondary (search-snippet only) |
| S22 | Gong, Win/Loss analytics help | https://help.gong.io/docs/analyze-review-winloss | primary (Gong product docs) |
| S23 | Rework, ICP for outbound | https://resources.rework.com/libraries/outbound-prospecting/ideal-customer-profile-for-outbound | vendor blog / practitioner guide |
| S24 | FirstSales, Account tiering for outbound | https://firstsales.io/blog/account-tiering-outbound | vendor blog |
| S25 | FirstSales, Lookalike account sourcing | https://firstsales.io/blog/lookalike-account-sourcing | vendor blog |
| S26 | Lavender, Segment cold email lists | https://lavender.ai/blog/segment-cold-email-lists | vendor blog (Lavender) |
| S27 | Lavender, Build your own sales email benchmarks | https://lavender.ai/blog/building-your-own-sales-email-benchmarks | vendor blog (Lavender) |
| S28 | Lavender persona benchmark posts (operations, HR, technical, marketing) | https://lavender.ai/blog/benchmark-learnings-emailing-operations | vendor blog (search-snippet only) |
| S29 | Instantly, B2B email list segmentation | https://instantly.ai/blog/b2b-email-list-segmentation-targeting/ | vendor blog (Instantly) |
| S30 | Tomba, Cold email verticals and personas | https://tomba.io/blog/sales-hub-cold-email-verticals-personas | vendor blog |
| S31 | Tomasz Tunguz, ICP and disqualification | https://www.tomtunguz.com/icp-and-disqualification/index.md | practitioner (investor), 2017-02-10 |
| S32 | Gartner buying-group figures via secondary sources | https://demandgenreport.com/demanding-views/check-the-date-on-your-buying-group-stats/54785 | secondary (Gartner press page returned 403) |
| S33 | Tyler and Donovan, Predictable Prospecting, ch. 2-3 | https://www.oreilly.com/library/view/predictable-prospecting-how/9781259835650/ch2.html | primary book (fetch blocked; title listing only) |
| S34 | Aaron Ross interviews/summaries (Badger Mapping, SaaStr Q&A, Goodreads highlights) | https://www.badgermapping.com/blog/aaron-ross-sales-predictable-revenue/ | secondary (search-snippet only) |
| S35 | Umbrex, Win rate by segment | https://umbrex.com/resources/company-analysis/sales/win-rate-by-segment/ | vendor/consultancy template (search-snippet only) |
| S36 | Anti-ICP pages (Saber, Leadhaste) | https://saber.app/glossary/anti-icp-scoring | vendor blog (search-snippet only) |
| S37 | Landbase / Unify / Octave lookalike guides | https://www.octavehq.com/post/gtm-engineers-guide-to-lookalike-modeling | vendor blog (search-snippet only) |
| S38 | Apollo, benchmark reply rates | https://www.apollo.io/insights/what-is-a-good-benchmark-for-reply-rates-in-cold-outreach | vendor blog (search-snippet only) |

---

## 1. Core ICP frameworks

| Claim | Source | Type | Date | How it applies to ZepaPay outbound |
|---|---|---|---|---|
| WbD defines ICP across three dimensions: firmographics (size, industry), demographics (role, buying authority), behaviors (how customers adopt and expand). Three phases: gather/analyze, define/validate (two review cycles), prioritize/hand off. | S1 | primary | n.d. | Gives a clean layer model for the intake: company layer, role layer, behaviour layer. |
| WbD: "ICP development starts with identifying customers you want more of, not just more customers"; uses SPICED as the fit lens; combines quantitative and qualitative data; ends in defined account segments; ICP is updated over time. Full method is in a gated 7-page PDF (not read). | S2 (blueprint dated 2022-05-09 per search result) | primary | 2022 | ZepaPay may have few or no won customers per vertical. Intake must handle "no data yet" by using the rep's best-customer interviews instead of CRM data. |
| WbD page only captions an image "ICP definition and development mapped to the Bowtie"; the text does not explain the mapping. | S1 | primary | n.d. | Do not claim a Bowtie-to-ICP mapping from WbD. Treat Bowtie as post-sale expansion context only. Not found: WbD's written explanation. |
| Clay: derive ICP from closed-won accounts, compare against closed-lost; attributes that look the same in wins and losses describe the market, not the ICP. | S3 | vendor | n.d. | The "separation test" is a good quality gate: only keep criteria that discriminate. |
| Clay: a demographic ICP says what a company is; a signal-based ICP adds what it is doing. Firmographic floor is the boundary, signals decide who is a fit right now. | S3 | vendor | n.d. | Two-stage ICP: static fit filters in Apollo, timing signals as a priority overlay. |
| Apollo describes six ICP components: firmographics, technographics, behavioural signals, business triggers, expansion attributes, negative ICP signals. Says negative ICP "is as valuable as knowing who to target". | S7 | vendor blog | n.d. | Use as the checklist of layers. Expansion attributes are low relevance for a first cold-email ICP. |
| Apollo KB: ICP is "a fictitious company that combines key characteristics" of the best customer; start by pulling CRM data; use filters then build personas. Snippet only. | S8 | vendor docs | n.d. | Confirms the Apollo workflow the engine already uses (filters then people). Verify against the live page; it returned 403. |
| Clearbit book: 5 steps (enrich CRM, pick success metric such as ACV or LTV, identify best-fit, analyse shared traits, outline ICP without making it too narrow). Says data "doesn't always tell the whole story", so talk to sales and CS. | S10 | vendor | n.d. | Ask which success metric the rep optimises (deal value vs speed to close vs retention). |
| Salesforce: ICP is the company; persona is the semi-fictional individual buyer. Lists demographics, geographic, psychographic, behavioural, technographic, firmographic attributes. Warns against too wide a net and ignoring team feedback. Businesses can keep multiple ICPs. | S11 | vendor blog | n.d. | ICP and persona must be separate outputs in the skill. Demographic/psychographic attributes are consumer-style and mostly not useful for B2B cold email. |
| April Dunford: best-fit customers are those who "really care a lot about your unique value"; ask what characteristics make a customer care a lot. Page gives no fixed attribute list. | S12 | primary | n.d. | Ask the rep what pain/value ZepaPay uniquely solves, then who feels it most. |
| Dunford (via summary): start with happiest customers (bought fast, became fans, referred others), target the narrowest subsegment that still meets sales goals; only list attributes with concrete proof. | S13 | secondary | n.d. | Supports "narrowest first" and a proof-required rule (no unsupported claims, consistent with house claims rules). |
| Moore: beachhead segment should be "big enough to matter, small enough to lead, and a good fit with your crown jewels". Page gives no further tests. | S14 | primary (takeaways) | n.d. | Use as the sanity check on the first segment: big enough for volume, narrow enough for one message. |
| Moore (search summaries only): choose one niche, concentrate resources; segment should open a path to adjacent segments; prefers one-page scenarios of target customer over numeric forecasts. | S14 search / secondary summaries | secondary | n.d. | Supports starting with 1-2 verticals and expanding. Verify against the 1991 book for exact wording. |
| Christensen: customers "hire" a product for a job; demographics correlate with buying but "what causes me to buy it is the job". | S15 | primary | n.d. | Add a "what triggers the need" question (new market entry, processor loss, licence granted) alongside firmographics. |
| Moesta (search snippet): organisations do not decide, people do; B2B JTBD stakeholder maps show who pushed, who blocked, who authorised. Course marketing claim, not independent evidence. | S16 | practitioner | n.d. | Informs the buying-committee questions (champion, blocker). Low evidence quality for B2B specifics. |
| Aaron Ross (secondary only): define ICP from top 5-10% of customers and their core challenges; narrow targeting is the lever; ICP covers kinds of accounts and types of contacts. Primary book pages blocked (403). | S34, S33 | secondary | n.d. | Supports "interview best customers". Treat the 5-10% figure as unverified against the book. |

### What this means for ZepaPay
- Build the ICP as three separate outputs: **account profile** (company layer), **persona list** (role layer), **trigger list** (timing layer). Frameworks agree that mixing them is the common error.
- Ask for **evidence-based best customers** first; if ZepaPay has none per vertical, record that and fall back to rep judgment tagged "hypothesis".
- Add a **value/pain question** (Dunford, Christensen) so the ICP is anchored on who feels ZepaPay's value most, not who merely exists in the vertical.
- Add the **beachhead test**: pick 1-2 verticals first (Moore), expand on evidence.
- Keep demographic/psychographic attributes out of the B2B intake; they add length without improving Apollo filters.
- Include **negative ICP** from the start, not as an afterthought (Apollo, Tunguz, section 2).

---

## 2. How top outbound teams operationalise it

| Claim | Source | Type | Date | How it applies to ZepaPay outbound |
|---|---|---|---|---|
| Clay: score fit and intent separately, combine for routing. High fit + high intent = act now; high fit + low intent = nurture; outside boundary = filter out. Keep both components visible. | S3 | vendor | n.d. | Maps to Smartlead priority: top-tier campaigns get personalised first lines; low-intent accounts get the generic segment message. |
| Clay buying-signals guide: fit signals say who, intent signals say when. "Urgency is signal strength times ICP fit times recency." Signals have decay windows (funding roughly 2-4 weeks, new exec first 30-60 days, hiring while open). Map each signal to a play before detecting it. | S4 | vendor | n.d. | Signals worth asking about for ZepaPay: new licence, new product launch, new market entry, processor change, funding. The windows are Clay's examples, not ZepaPay evidence. |
| Clay GTM guide: choose "two or three events that give a clear reason to reach out", start with one or two to learn which get replies; drop signals older than 30 days (Clay's example); backtest scores on past deals. | S5 | vendor | n.d. | Limit the signal question to a max of 3 picks. |
| Clay: TAM as "a search that keeps running", account count is the first draft of the prospect list; if count is far off from leadership expectations, one filter is usually wrong. | S5, S6 | vendor | n.d. | Show the rep an estimated account count after filters and ask if it matches expectations. Apollo can return counts. |
| Apollo tiers: Tier 1 = strong fit + active signal + 2 or more buying-committee contacts; Tier 2 = solid fit, weak signal; Tier 3 = partial fit, no signal, suppressed. 5-factor score: ICP fit 30, signals 30, committee coverage 20, engagement 15, data completeness 5. Weekly re-rank, quarterly recalibration. | S9 | vendor blog | n.d. | Weights are Apollo's example, not validated. Use tiers as a structure, not the weights. Max 3 contacts per company is a ZepaPay rule already; committee coverage fits. |
| FirstSales tiers by share of list: Tier 1 about 5-15%, Tier 2 about 30-40%, Tier 3 about 50%+. Research budget 20-30 / 5-10 / 1-3 minutes. Validate by comparing reply/meeting rate by tier; if Tier 3 equals Tier 1, Tier 1 research is overspent. | S24 | vendor blog | n.d. | Gives a cheap tier test after the first campaign. Percentages are a vendor rule of thumb. |
| Rework: make every criterion searchable ("could someone who has never met your team build the list from this page?"); separate must-have (fit) from nice-to-have (timing); tier A = fit + live signal, B = fit, C = near-fit used for small tests. | S23 | vendor blog | n.d. | Strong design rule for the skill: every ICP answer must translate to an Apollo filter or be marked "manual check". |
| Rework: disqualifiers in 3 groups: account (customers, open opps, recent closed-lost, competitors, out of size/country), contact (wrong roles, opt-outs), operational (recently contacted, unverified email). "Disqualifiers often shape the list more than inclusion criteria do." | S23 | vendor blog | n.d. | Negative ICP section of the intake. Add ZepaPay-specific: sanctioned jurisdictions and prohibited verticals the compliance team will not onboard. |
| Anti-ICP: mine closed-lost and churned accounts; keep the list short ("five enforced disqualifiers beat twenty aspirational ones"). Vendor blogs; customer-stated churn reasons only partly reliable. | S36 | vendor blog (snippet) | n.d. | Cap negative-ICP list at about 5 items in the skill. |
| Tunguz: non-ICP customers pull roadmap, dilute marketing, raise support cost and churn; ICP shifts should be deliberate. | S31 | practitioner | 2017-02-10 | Supports an explicit "who we say no to" step; useful for high-risk payments where onboarding fit matters. |
| Clay TAM: bottom-up (ICP accounts x ACV x penetration) preferred; top-down as cross-check; large divergence means an assumption is wrong. | S6 | vendor | n.d. | For ZepaPay, count Apollo accounts per segment as SAM proxy. SOM heuristic (5-15% of SAM) came from a vendor snippet; do not use as fact. |
| Gartner buying group size: commonly quoted "6 to 10 decision makers" but I could not open the primary report; sources conflict (5-16, 11, Dreamdata 10 vs 6.8, older CEB 5.4). | S32 | secondary | various | Do not cite a number to users. Build to "up to 3 contacts per company" and ask which roles. |
| Gong Labs claims (via search): closed-won deals have about twice as many buyer contacts; teams on won deals are 67% larger. Original studies not opened. | search result (gong.io) | vendor | n.d. | Justifies multi-threading (2-3 contacts) but treat numbers as unverified. |
| Josh Braun, Lavender, Pavilion, 30MPC, Outreach: no primary ICP-definition guidance found (see section 8). Lavender's guidance is on segmentation, covered in section 5. | see S26-S28 | n/a | n/a | Do not attribute ICP definitions to these. |

### What this means for ZepaPay
- Every ICP field must be **filterable in Apollo** or flagged as a manual check (Rework test).
- Use a **two-axis model**: fit (static) and timing (signal). Keep them visible separately in the output spec.
- Offer **3 tiers** (A fit + signal, B fit only, C near-fit test) and keep Tier C small and labelled as a test.
- Capture **disqualifiers in three groups** with a hard cap of about 5; include compliance-driven exclusions specific to ZepaPay.
- Ask for **max 3 signals** and tie each to an angle (a signal with no play is noise, per Clay).
- Persona priority ordering: pick one primary and one secondary role per segment; Apollo guidance and Gong claims support multi-threading, but no source gives an ordering rule. Mark as ZepaPay design decision.

---

## 3. Qualification frameworks (pre-outreach parts only)

| Claim | Source | Type | Date | How it applies to ZepaPay outbound |
|---|---|---|---|---|
| MEDDIC elements: Metrics, Economic buyer, Decision criteria, Decision process, Identify pain, Champion; "not sequential steps". Credited to Jack Napoli (Salesforce); HubSpot's MEDDPICC piece says Parametric Technology Corp. **Sources disagree on origin.** | S17 plus HubSpot MEDDPICC search result | vendor blog | 2024-10-22 (Salesforce post) | Pre-outreach parts: economic buyer, pain, champion. Decision process and metrics belong to the sales call, not the ICP. |
| BANT = Budget, Authority, Need, Timeline; widely credited to IBM, date varies (1950s vs 1960s). IBM partner templates exist. Critics: timeline is a weak disqualifier. | S19, S20 | primary (IBM templates) / vendor | n.d. | For cold email only **Authority** (target the right role) and **Need** (vertical/trigger) are usable pre-send. Budget is not knowable pre-send; do not ask the rep to guess it. |
| CHAMP = Challenges, Authority, Money, Prioritization; reorders BANT to lead with challenges. Summaries only; origin not verified (Chilton not found). | S21 | secondary | n.d. | "Challenges first" supports a pain-led ICP question. |
| GPCTBA/C&I: Goals, Plans, Challenges, Timeline, Budget, Authority, Negative Consequences, Positive Implications. HubSpot calls Challenges "the most important moment in any sale"; built for exploratory calls; article argues BANT "isn't good enough anymore". | S18 | primary | n.d. | Mostly call-stage. Pre-outreach takeaways: Goals and Challenges (angle), Authority (who). |
| GPCT critics: time-consuming, not for high-volume environments. | search results (Weflow, Sybill, Highspot) | vendor | n.d. | Confirms it should stay out of the quick path. |

### What this means for ZepaPay
- Take only **Authority/Economic buyer, Champion, Challenge/Pain** from these frameworks into the ICP intake.
- Everything on budget, decision process, metrics and competition is **call-stage**; keep it out of the ICP skill (maybe a later "reply handling" skill).
- Do not ask reps to estimate prospect budget; it is not observable before a reply and may tempt invented figures, which conflicts with the claims rules.
- "Timeline" maps better to trigger events (licence granted, launch date) than to a self-reported timeline.

---

## 4. ICP refinement loops

| Claim | Source | Type | Date | How it applies to ZepaPay outbound |
|---|---|---|---|---|
| Clay: firmographic boundary changes slowly, signal layer decays fast; refresh behavioural attributes on a schedule; re-derive full profile against new closed-won at least yearly. | S3 | vendor | n.d. | Set a review cadence in the output (signals monthly, ICP quarterly while volume is low). |
| Apollo: watch for ICP drift (falling win rates, rising cycle length); quarterly review "like a living data model"; "ICP should be provable, not assumed". Weekly re-rank of Tier 1-2; quarterly recalibration of weights. | S7, S9 | vendor blog | n.d. | Cadence reference. Cannot cite as validated. |
| Rework: split ICP into 3-5 test segments differing in 1-2 criteria, 100-200 contacts each, same message/offer; at that size reply-rate ranking is unreliable; about 750 per segment needed to separate 3% from 6% reply (80% power); about 2,300 for 1% vs 2% meeting rate. Judge on qualified meetings, not replies alone; log each change with date and reason. Code replies (wrong person, uses competitor, too small/big, not now). | S23 | vendor blog | n.d. | Key honesty point: ZepaPay lists will usually be smaller than these sizes. Report directional learning only and use positive-reply coding. |
| Lookalike: seed from healthy closed-won only; at least 30-50 wins in trailing 6-12 months; validate a 200-300 account batch for 2-3 weeks; "The model validated similarity. It did not validate conversion." Quarterly rebuild. | S25, S37 | vendor blog | n.d. | ZepaPay likely lacks 30-50 wins. Use competitor/peer lookalikes from public company lists as a hypothesis, labelled as such. |
| FirstSales claims baseline reply of 10-18% for a well-run sequence; vendor benchmark pages cite 3-6% as healthy for broad B2B. **Numbers conflict across vendors.** | S25, S38 | vendor blog | n.d. | Do not give the rep a benchmark target. Use own baseline from first campaign. |
| Lavender: best benchmark data "will come from your team"; test per trigger; clear learning goal; one step at a time. | S27 | vendor blog | n.d. | Supports "first campaign sets the baseline". |
| Lavender persona reply rates (Feb 2026 data per search snippet): marketing 3.2%, operations 3.4%, HR 3.4%, technical 5.2%. Primary report not fully opened; one secondary chart looked mislabeled. | S28 | vendor blog | 2026 | Shows persona matters, but none of it is fintech/payments data. Not applicable as a ZepaPay benchmark. |
| Gong win/loss tool compares number of contacts, power in deal (75% of participants Director+), deal duration, size, competitor mentions; requires at least 100 closed deals to show insights. | S22 | primary (product docs) | n.d. | Shows that rigorous win/loss needs volume; ZepaPay should rely on qualitative win/loss notes until it has volume. |
| Win rate segmented by ICP tier with decided-only vs including no-decision denominators. Template only (snippet). | S35 | vendor/consultancy | n.d. | Possible later reporting spec. |
| Tier validation: compare reply and meeting rates by tier after a full cycle; review cutoffs quarterly. | S24 | vendor blog | n.d. | Same as above; make "meetings booked per segment" the primary refinement metric. |

### What this means for ZepaPay
- The skill should output a **refinement plan** alongside the ICP: segments to test, one variable changed at a time, metrics (positive reply rate, meetings booked per segment), and a review date.
- State plainly that small lists give **directional** results (Rework's own sample-size maths); recommend 2-4 segments, not 10.
- Reply coding categories (wrong person, competitor, too small/big, not now) are a cheap, source-backed loop for small volumes.
- Win/loss analysis at ZepaPay's stage = notes from calls and replies, not statistics.
- No source gives a validated review cadence; quarterly is the common vendor suggestion, labelled as such.

---

## 5. Account segmentation for cold email

| Claim | Source | Type | Date | How it applies to ZepaPay outbound |
|---|---|---|---|---|
| Lavender: segment on 2 or more distinct factors, not job role alone. Example: Sales VPs, selling software, org size 50-200 was too wide; adding "previously IC" and "in role under 6 months" gave 117 people and one shared message. Implies one core message per segment. | S26 | vendor blog | n.d. | A segment = vertical + persona + (trigger or tech or region). Segment of about 100+ is feasible. |
| Instantly: one campaign per vertical; split persona into separate sequences; start with 4-6 core segments (top 2-3 verticals x 2 size bands); at least 500 contacts per segment before launch; about 500 per A/B variant; time zone matters for geographic segments. No region-campaign guidance. | S29 | vendor blog | n.d. | The 500 minimum is Instantly's own number and conflicts with others (below). |
| Tomba: target the vertical x persona intersection; grid with one core pain and one proof point per cell; start with 4 cells at most; reply under 3-5% suggests the pain hook is off; example retires a cell at 0.5% reply after 300 sends. | S30 | vendor blog | n.d. | Gives the matrix format the skill can output (vertical x persona x pain). |
| Minimum segment size **disagreement**: about 50 (below that you cannot separate a good segment from luck) vs 100-200 test segments (Rework) vs about 500 (Instantly) vs cap at 300 (another playbook). | search results (HubSpot/Tomba/others), S23, S29 | vendor blogs | n.d. | No tested threshold exists. Recommend: minimum viable = enough contacts to send for 2-3 weeks at safe Smartlead mailbox volume; flag segments under about 100 as "merge or test only". Decision for Oracle. |
| Persona differs by vertical: same title carries different pains in different industries. | S30 | vendor blog | n.d. | Persona pain statements should be per vertical (e.g. head of payments at a PSP vs compliance officer at an exchange). |
| Region-based campaigns: not found as a recommended primary axis; only time zone for send timing. | S29 | vendor blog | n.d. | Treat region as a filter/personalisation (licence jurisdiction), not as the main segmentation axis, unless regulation differs. |

### What this means for ZepaPay
- Primary axis = **vertical** (message hooks follow the vertical's operational reality), secondary = **persona**, region = filter or trigger. This follows the sources but they are vendor blogs, not tested.
- One segment = one core message; keep personalisation to a first line and one proof point, and respect ZepaPay claims rules (no rates, fees, approval promises).
- Start with **2-4 segments**; every source agrees on starting small.
- Minimum segment size needs a house decision because sources conflict; see QUESTIONS_FOR_USER.
- High-risk verticals (iGaming, forex) may have a different set of pains than fintech/PSP; do not share copy across them.

---

## 6. Cross-cutting disagreements and cautions

- **Min segment size:** 50 / 100-200 / 300 cap / 500 (see section 5).
- **Buying committee size:** 5.4 / 6-10 / 11 / 5-16 / 10 depending on source and year (S32). Primary Gartner report not read.
- **MEDDIC origin:** Salesforce says Jack Napoli; HubSpot says PTC. **BANT origin:** 1950s vs 1960s IBM.
- **Benchmark reply rates:** 3-6% (broad B2B, Apollo/Lemlist snippets) vs 10-18% (FirstSales baseline) vs persona-specific 3.2-5.2% (Lavender). Different definitions (reply vs positive reply, list quality).
- **Vendor bias:** almost all operational guidance (tiers, weights, thresholds) comes from vendors who sell the tooling. Use as design patterns, not evidence of effect.

## 7. Compliance flag found in research

- Clay's buying-signals page warns that California's CCPA B2B exemption expired in January 2023, so check jurisdiction rules before signal-based outreach (S4, as relayed in search summary; page text on this point not re-read). ZepaPay targets many jurisdictions; signal-based personalisation using personal data may need legal review. Raise with Atlas, not decided here.

## 8. Not found

- Josh Braun: no ICP or account-selection framework found; only messaging method ("poke the bear") via secondary summaries.
- 30 Minutes to President's Club: no ICP-definition material found (episode titles only).
- Pavilion: no authored ICP or outbound playbook found.
- Outreach.io: no Outreach-specific ICP or tiering guidance found.
- Gong Labs: no study of win rate by ICP segment found; only generic win/loss tooling and contact-count claims.
- HubSpot ICP-vs-persona page: not opened separately (Salesforce and Apollo cover the distinction).
- Winning by Design: written mapping of ICP to the Bowtie, and the full 7-page blueprint (gated).
- Aaron Ross / Tyler and Donovan: primary book text (O'Reilly pages returned 403); only secondary summaries.
- Geoffrey Moore: the 1991 book text; only takeaways and secondary summaries.
- Gartner buying-group primary report; Gartner Digital Markets ICP page (redirected/403).
- Lookalike modelling by 6sense: not found.
- Lemlist/Smartlead structural rules on campaigns-per-segment: not found.
- Chilton Consulting as CHAMP origin: not found.

---

## 9. Candidate questions for the ICP walkthrough

Format: `#. Question | framework (source) | path`. Paths: **Q** = QUICK (exactly 7 marked Q), **A** = ADVANCED only. Questions are to be asked in MCQ format per TEAM.md (2-4 options, 200-300 character context each); the skill designers write options. Questions avoid collecting rates, fees, reserves or settlement claims.

### A. Offer and value (why would they care)
1. Which ZepaPay product is this campaign for (crypto card issuing, PSP directory, high-risk processing, other)? | Beachhead / scope (S14) | **Q**
2. What is the single pain this product removes that alternatives do not? | Best-fit value (S12, S13), Challenges (S18) | **Q**
3. What proof can the rep legitimately cite (live customers, integrations, licences held), with nothing the claims rules forbid? | Dunford proof-required (S13) | A
4. What event usually makes a company start looking for this (launch, new market, processor loss, licence granted)? | JTBD trigger (S15, S16), Timeline (S18) | A
5. What do prospects use today instead (competitor, in-house, nothing)? | JTBD / Dunford alternatives (S12, S15) | A

### B. Best customers (evidence)
6. Do you have existing customers or warm deals to learn from, and how many in this vertical? | Closed-won analysis (S3, S10, S2) | **Q**
7. Which 3-5 best customers should the ICP resemble, and what do they share? | Ross top customers (S34), Dunford happiest (S13), WbD (S2) | A
8. What made those customers a good fit (closed fast, expanded, referred, easy onboarding)? | Dunford / Clearbit success metric (S13, S10) | A
9. Which deals were lost or stalled, and why (compliance, size, geography, price-first)? | Closed-lost analysis (S3, S22) | A
10. Which customers turned out to be a bad fit after signing, and what did they have in common? | Anti-ICP (S36, S31, S7) | A
11. What outcome do you optimise for in this campaign (deal value, speed to first call, long-term volume)? | Clearbit success metric (S10) | A

### C. Account profile (firmographic / technographic)
12. Which verticals should be targeted first (fintech, PSP, exchange, iGaming, forex, other)? | Segmentation by vertical (S29, S30); Moore (S14) | **Q**
13. Which company size band fits (employees or funding stage)? | Firmographic (S1, S7, S10) | **Q**
14. Which regions or licence jurisdictions are in scope? | Firmographic / region (S7, S29) | **Q**
15. Do they need a specific licence or regulatory status to be a fit (for example a payment or VASP licence)? | Fit signals (S4), firmographic floor (S3) | A
16. Which tech or stack signals indicate fit (for example uses a given payment stack, gateway, or card-issuing partner)? | Technographic (S7, S10, S11) | A
17. Which business models are in and out (B2B only, merchant-facing, consumer-facing)? | Firmographic (S1) | A
18. Should companies of this vertical be split into sub-segments with different messaging? | One message per segment (S26, S30) | A
19. How many companies do you expect Apollo to return, and does that match your sense of the market? | TAM sanity check (S5, S6) | A
20. Do you want a small hand-picked list or a wide list for this first campaign? | Tiering depth (S24, S9) | A

### D. Buyer roles (persona and committee)
21. Which role is the primary contact (founder/CEO, head of payments, head of partnerships, compliance, CTO)? | Persona / Authority (S11, S17, S18) | **Q**
22. Which secondary role should be contacted at the same company (max 3 contacts per company)? | Buying committee (S9, S17) | A
23. Who in these companies acts as the champion, and who as the economic buyer or blocker? | MEDDIC (S17), JTBD stakeholder map (S16) | A
24. Does the primary role differ by vertical or company size (for example founder in small PSPs, head of payments in larger)? | Persona differs by vertical (S30) | A
25. Which seniority levels and departments should be excluded? | Contact-level disqualifiers (S23) | A
26. If only one role answers, which would you rather hear from first? | Persona priority (design decision, no source) | A

### E. Timing and signals
27. Which one to three buying signals should raise priority (new funding, product launch, licence, hiring, leadership change, tool change)? | Signal-based ICP (S3, S4, S5) | A
28. How recent must a signal be to count (30 days, 90 days)? | Signal decay (S4, S5) | A
29. Should accounts with no signal still be emailed (generic segment message) or held back? | Fit x intent routing (S3, S9) | A
30. Which source will provide the signal (Apollo filters, news, LinkedIn, manual)? | Detection layer (S4); engine limits | A

### F. Negative ICP and disqualifiers
31. Which company types or jurisdictions must never be emailed (compliance exclusions, sanctioned regions, prohibited verticals)? | Account disqualifiers (S23), Anti-ICP (S36) | A
32. Which existing customers, open deals, competitors and recently contacted accounts must be suppressed? | Account/operational disqualifiers (S23) | A
33. Which company sizes are too small or too large to be worth it? | Anti-ICP (S31, S36) | A
34. Which roles are not worth contacting (no influence on payments decisions)? | Contact disqualifiers (S23) | A

### G. Prioritisation, segmentation and testing
35. If you can only run one segment first, which one (vertical x role) has the strongest pain? | Beachhead (S14), Vertical x persona (S30) | **Q**
36. How many segments do you want to run in the first campaign round (1, 2-3, 4+)? | Start small (S29, S30) | A
37. Do you want tiers (A fit+signal, B fit, C test) or a single list? | Tiering (S23, S24, S9) | A
38. What is the smallest segment you are willing to send to (under 100, 100-300, 300+)? | Min segment size (S23, S29; sources conflict) | A
39. Which metric decides if a segment works (positive replies, meetings booked, qualified opportunities)? | Refinement (S23, S24) | A
40. How often will you review results and adjust the ICP (weekly, monthly, quarterly)? | Refinement cadence (S7, S9, S3) | A
41. Do you have a way to log replies by reason (wrong person, uses competitor, too small/big, not now)? | Reply coding (S23) | A
42. Do you want lookalikes of an existing customer list as a hypothesis, and from which seed? | Lookalike (S25, S37) | A

### Highest-value QUICK questions (the 7 marked Q)

| Q# | Question (short) | Why it earns a QUICK slot |
|---|---|---|
| 1 | Which ZepaPay product | Everything downstream (pain, verticals, persona) depends on the product; multiple brands exist. |
| 2 | The single unique pain | Dunford and Christensen both anchor best-fit on who cares most; this drives the one-message-per-segment logic. |
| 6 | Existing customers to learn from | Every framework (Clay, Clearbit, WbD, Ross) starts from best customers; the answer decides whether the skill uses evidence or marks the ICP a hypothesis. |
| 12 | Target verticals | Primary segmentation axis for cold email and the main Apollo filter. |
| 13 | Company size band | Cheapest high-impact filter; also a key negative-ICP boundary (too small or too large). |
| 14 | Regions and licence jurisdictions | Compliance and relevance gate for payments; also an Apollo filter. |
| 21 | Primary buyer role | Apollo people search needs the title; frameworks agree on Authority/economic buyer. |

Considered but left in ADVANCED: signals (Q27) and disqualifiers (Q31) are high value, but a QUICK path capped at 7 cannot hold them. Suggestion for Oracle: QUICK can apply a default compliance-exclusion list and a "no signal required" default, then offer to continue into ADVANCED. Question 35 (first segment) is a strong candidate to swap in for Q14 if region is defaulted.

---

QUESTIONS_FOR_USER
Q1. What minimum segment size should the walkthrough enforce before recommending a campaign?  [header: Min segment]
  A. About 100 contacts, merge smaller ones (Recommended) — Matches the 100-200 test size in Rework's guide and Lavender's 117-person example. Realistic for niche payment verticals where Apollo returns few accounts. Results are directional only, not statistically reliable at this size.
  B. About 500 contacts per segment — Matches Instantly's guidance. Better for reply-rate comparisons, but many ZepaPay verticals (PSPs in one region, licensed exchanges) may not reach 500, forcing broader and less relevant segments.
  C. No minimum, warn only — Lets the rep run very small hand-picked lists (Tier 1 style, under 50). Fits high-touch outreach, but gives almost no learning and risks drawing conclusions from luck.

Q2. Should the QUICK path apply a default compliance-exclusion list (sanctioned regions, prohibited verticals) without asking?  [header: Exclusions]
  A. Yes, default list plus a one-line confirm (Recommended) — Keeps QUICK to 7 questions while preventing emails to excluded targets. Needs ZepaPay compliance to supply the list once. Reps can still add exclusions in the advanced path.
  B. No, always ask the rep — Safest for edge cases, but uses one of the 7 QUICK slots and relies on each rep remembering the exclusions correctly every time.
  C. Ask only for high-risk verticals (iGaming, forex) — Targets the verticals where exclusions matter most and skips it elsewhere, but adds a branch to the flow and a rule for which verticals count as high-risk.
