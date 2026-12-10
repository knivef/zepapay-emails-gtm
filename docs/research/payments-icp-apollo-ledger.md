# Payments ICP and Apollo mapping: research ledger

Author: Vesper, Intelligence Scout (Lodestar Syndicate). Compiled 2026-12-10.
Scope: ZepaPay outbound (ApeCard, RampMatch and sibling brands). Source types: **primary** (regulator, network, Apollo's own docs), **practitioner** (law firm, trade press), **vendor** (vendor blog, treat as a lead). "Not found" means I searched and did not locate it; nothing is filled from memory. Pages that returned 403 to my fetcher are marked.

---

## 0. What the existing engine uses (read first)

Read: `flows/find-companies.md`, `flows/find-people.md`, `flows/research-market.md`, `rules/defaults.md` (v8, 2026-11-18), and the reps' briefs.

| Engine element | What it does today | Gap or risk found in this research |
|---|---|---|
| Company search | Free `apollo_organizations_lookup` (connector), filters: `q_organization_keyword_tags`, `organization_locations`, `organization_num_employees_ranges`, `q_organization_fuzzy_name`, `currently_using_any_of_technology_uids`, `organization_not_locations`, `not_organization_naics_codes` | Apollo's REST "Organization Search" costs **1 credit per page of up to 100** (docs). The connector's free lookup is a different tool; I could not verify its parameter list or pricing from public docs. See Q-gap 1 below. |
| Company details | `apollo_mixed_companies_search`, 1 credit per 100, only with the rep's yes | Matches REST org search pricing. The only way (in the docs) to get industry, size, description, funding, jobs. |
| People search | `apollo_mixed_people_api_search`, `person_titles`, `person_locations`, `organization_ids`, `q_organization_keyword_tags` | `q_organization_keyword_tags` is **not in the documented parameter list of People API Search** (it is documented on Organization Search only). The engine and `research-market.md` rely on it for people-by-description searches. Needs a live test before the skill promises it. |
| Seniority, departments, email status | Not used; titles and a script (`leads.py pick`) do the sorting | Apollo documents `person_seniorities[]` and `contact_email_status[]`. **No `departments` parameter exists in the documented People API Search** (not found). |
| Exclusions | Locations and NAICS only | Apollo also offers `q_not_organization_keyword_tags[]`, `not_organization_websites_list[]`, `organization_not_industry_tag_ids[]`, `person_not_titles[]`, `not_organization_sic_codes[]`, `currently_not_using_any_of_technology_uids[]` (people search). Unused today. |
| Reps' briefs | ApeCard: wallets, gateways, exchanges (primary); fintech/neobank/other (secondary); 10-200 employees; split by LATAM/SEA/NA/APAC/MEA/EU if >500. RampMatch: PSPs, payfacs, aggregators; 10-1000 employees; "exclude sanctioned countries"; titles Partnerships/Sales/Marketing/BD/Growth. | RampMatch's titles (sales, marketing, BD, growth) conflict with `defaults.md` section 1, which says marketing, sales and BD are **never contacted**. Needs a rep-level rule or an ICP-level override. "Sanctioned countries" is undefined in the brief (see section 4). |

---

## 1. Apollo.io search capabilities

### 1a. Findings

| Claim | Source URL | Source type | Date | How it applies |
|---|---|---|---|---|
| Organization Search takes 36 optional query params; **1 credit per page, up to 100 results/page**; up to 500 pages, 50,000 records display limit. | https://docs.apollo.io/reference/organization-search (and `.md` variant) | primary | fetched 2026-12-10 | Company discovery by REST costs credits; budget it. |
| People API Search: **0 credits**; 100/page, 500 pages, 50,000 limit; returns no emails or phone numbers, only `has_email`-type indicators. Needs master key or OAuth scope. | https://docs.apollo.io/reference/people-api-search | primary | 2026-12-10 | Confirms engine's "search is free, enrichment costs" model. |
| API pricing: people enrichment 1 credit (email) up to 9 (mobile adds 8); bulk enrichment same per person, 10 per request; org search 1 credit/page; org enrichment 1/company; job postings 1/page; "all other endpoints" free. | https://docs.apollo.io/docs/api-pricing | primary | 2026-12-10 | Credit rules in `defaults.md` section 5 are consistent. |
| Organization Job Postings endpoint: 1 credit per page, up to 10,000 results per page, needs `organization_id`. | https://docs.apollo.io/reference/organization-jobs-postings.md | primary | 2026-12-10 | Verifying "hiring Head of Payments" per company costs credits; do it only on a shortlist. |
| `organization_industries[]` needs **exact lowercase Apollo industry names**; values come from the `industries` field of org enrichment. No partial matching. The docs do not list all names. | https://docs.apollo.io/reference/organization-search.md | primary | 2026-12-10 | Do not guess industry strings; harvest them from enriched sample companies. Full industry list: not found in docs. |
| `organization_locations[]` is **HQ only**; a Chicago office of a Boston-HQ company will not match. Postal codes supported for US, DE, UK. | same | primary | 2026-12-10 | Region splits in briefs ("where they are registered") map reasonably; operating-market targeting does not. |
| `organization_headcount_growth_past_n_months` accepts only 6, 12, 24 and must be paired with `organization_headcount_growth_range[min/max]` or it is skipped. | same | primary | 2026-12-10 | Usable as a "scaling" signal. |
| `lookalike_organization_ids[]`: max 5 seed companies, seeds excluded from results. | same | primary | 2026-12-10 | Good for "find companies like our best customers". |
| `person_seniorities[]` values: owner, founder, c_suite, partner, vp, head, director, manager, senior, entry, intern; matches **current title only**. | https://docs.apollo.io/reference/people-api-search | primary | 2026-12-10 | Seniority is a cleaner net than 40 title strings. |
| `contact_email_status[]` values: verified, unverified, likely to engage, unavailable. Docs do not say whether `verified` is evaluated before enrichment. | same | primary | 2026-12-10 | Whether it can pre-filter to verified-only before spending credits: **not found**; test. |
| Title matching returns similar titles unless `include_similar_titles=false`. `person_titles` + `person_not_titles` must total under 100 unique values (422 otherwise). | same | primary | 2026-12-10 | Matches `research-market.md` (uses false for counting). |
| Funding **stage** (seed, Series A...) as an API parameter: **not found**. API offers funding amount, total funding and latest funding date only. UI help-centre article blocked (403). | org-search docs; https://knowledge.apollo.io/hc/en-us/articles/4412665755661 (403) | primary / unreachable | 2026-12-10 | Use `latest_funding_date_range` as the "recently funded" trigger; do not promise stage. |
| Knowledge base lists a "# of employees by department" filter (UI). API equivalent: **not found**. | search result for knowledge.apollo.io (snippet only) | primary (snippet) | 2026-12-10 | Do not offer "companies with a payments team of N" through the API. |
| Currency of `revenue_range` and funding ranges: **not found**; docs say integers, no symbols or decimals. | org-search docs | primary | 2026-12-10 | Treat as USD by assumption and say so; ask Apollo or test. |
| Apollo marketing "Insights" pages claim 65+ filters and a 230M+ contact base. | https://www.apollo.io/magazine/advanced-filtering-apollo | vendor | n/d | Not used for any filter claim. |

Discrepancies recorded: engine says `q_organization_fuzzy_name`; the REST docs name `q_organization_name` (partial matches). The connector may differ from the REST API; unverified. NAICS/SIC are available on both endpoints. Apollo's tech list is a downloadable CSV (`api.apollo.io/v1/auth/supported_technologies_csv`); I did not download it, so the engine's `bitpay` and `coinbase_commerce` uids are **unverified by me** (taken from the engine file).

### 1b. Field-mapping table: ICP field -> Apollo parameter

Cost column: Free = no credit in REST docs; 1c/page = org search; enrich = credit at enrichment.

| ICP field | Apollo parameter | Allowed values / format | Search cost | Notes |
|---|---|---|---|---|
| Business type (words the industry uses) | `q_organization_keyword_tags[]` | free-text keywords, e.g. `payment processing`, `payment gateway`, `crypto card` | 1c/page (org search); people search: **undocumented** | Primary lever for payments. Use 3-6 tags in the industry's own vocabulary. |
| Business type to exclude | `q_not_organization_keyword_tags[]` | exact phrase, matched on keywords, name and description; up to 150 | 1c/page | Good for "exclude directories, blogs, consultancies, ISOs". Org search only. |
| Industry | `organization_industries[]` / `organization_industry_tag_ids[]` | exact lowercase Apollo names / Apollo IDs | 1c/page; free on people | Harvest names via org enrichment. Industry labels for payments are coarse (financial services, information technology & services). |
| Industry exclude | `organization_not_industry_tag_ids[]` | IDs | same | ID-only. |
| NAICS | `organization_naics_codes[]`, `not_organization_naics_codes[]` | code, prefix, or range `a-b` | same | Prefix matching. Census confirms 522320 is titled "Financial Transactions Processing, Reserve, and Clearinghouse Activities" (title only confirmed; scope text not fetched). Coverage of fintechs in Apollo's NAICS data: not found. |
| SIC | `organization_sic_codes[]`, `not_organization_sic_codes[]` | code or prefix, no ranges | same | |
| HQ country / region | `organization_locations[]` | city, US state, country, postal code | same | HQ only. "Region" (LATAM, MEA...) must be expanded into countries by us; Apollo has no region token (not found). |
| HQ exclusions | `organization_not_locations[]` | same | same | Use for sanctions list; see section 4. |
| Employees | `organization_num_employees_ranges[]` | `"min,max"` strings, repeatable, e.g. `10,200` | same | Briefs: ApeCard 10-200, RampMatch 10-1000. Engine advice: start at 11. |
| Revenue | `revenue_range[min]`, `revenue_range[max]` | integers | same | Currency undocumented. |
| Funding amount | `latest_funding_amount_range[min/max]`, `total_funding_range[min/max]` | integers | 1c/page | |
| Funding recency | `latest_funding_date_range[min/max]` | `YYYY-MM-DD` | 1c/page | Trigger: "raised in last 12 months". Stage not available. |
| Tech stack | `currently_using_any_of_technology_uids[]` (org + people); `currently_using_all_of_technology_uids[]`, `currently_not_using_any_of_technology_uids[]` (people) | uid, underscores for spaces/periods; 1,500+ techs | 1c/page org | Payments-relevant uids (Stripe, Adyen, Checkout.com, Nuvei, Rapyd, Marqeta...): **not verified**; check the CSV. |
| Hiring signal: titles | `q_organization_job_titles[]` | free text, e.g. `head of payments`, `payments product manager` | 1c/page | Active postings only. Strong trigger. |
| Hiring signal: location, count, date | `organization_job_locations[]`, `organization_num_jobs_range[min/max]`, `organization_job_posted_at_range[min/max]` | location strings; ints; dates | 1c/page | Date range turns it into "posted in the last 30 days". |
| Headcount growth | `organization_headcount_growth_past_n_months` + `organization_headcount_growth_range[min/max]` | 6/12/24; whole-number percent | 1c/page | Both required. |
| Lookalike | `lookalike_organization_ids[]` | up to 5 Apollo org IDs | 1c/page | Seeds from named best customers or competitors' customers. |
| Named company/domain | `q_organization_name`, `q_organization_domains_list[]` (up to 1,000), `organization_ids[]` | string / domains without www / IDs | org 1c/page; people free | Domain list is the clean way to load a researched list (e.g. MiCA register firms). |
| Exclude companies | `not_organization_websites_list[]` | domain, URL or email; matches all known domains | free on people | Customers, competitors, already contacted. |
| Buyer titles | `person_titles[]` + `include_similar_titles` | free text; boolean | Free | Similar titles on by default; set false for counts. |
| Exclude titles | `person_not_titles[]`, `person_not_past_titles[]` | free text; fewer than 100 combined | Free | Use to drop marketing, HR, compliance if rules say so. |
| Seniority | `person_seniorities[]` | owner, founder, c_suite, partner, vp, head, director, manager, senior, entry, intern | Free | Current role only. |
| Person location | `person_locations[]`, `person_not_locations[]` | city/state/country/postal | Free | Where the person lives, differs from HQ. Relevant for GDPR/CASL targeting. |
| Department / function | none documented | | n/a | **Not found** in API. Use titles or `q_keywords`. |
| Free-text keyword | `q_keywords` (people) | string | Free | Searches person data; semantics undocumented. |
| Email quality | `contact_email_status[]` (search); enrichment returns status | verified, unverified, likely to engage, unavailable | Free to filter; 1 credit to reveal | `defaults.md` also requires verification age under 180 days. |
| Paging | `page`, `per_page` | per_page max 100 | | 500 pages max (50,000). Engine stops at 5 pages and asks. |

---

## 2. Payments and fintech ICP specifics

### 2a. Findings

| Claim | Source URL | Source type | Date | How it applies |
|---|---|---|---|---|
| Visa: a payment facilitator signs merchant agreements on behalf of an acquirer and/or receives settlement for sponsored merchants; the acquirer remains responsible. A PF cannot sponsor another PF; Visa also lists a separate "High Risk ISO" category. | https://usa.visa.com/dam/VCOM/global/support-legal/documents/visa-acceptance-entities.pdf ; https://usa.visa.com/dam/VCOM/global/support-legal/documents/visa-payment-facilitator-model.pdf ; https://ae.review.visa.com/content/dam/VCOM/tpa-types-functional-descriptions.pdf | primary | undated | Keep PSP, payfac, ISO, acquirer as separate segments; they buy RampMatch differently (a payfac wants merchant flow; an ISO is a reseller). |
| Practical difference: a payfac runs a master account with sub-merchants; an ISO places merchants on their own acquirer account. | https://wise.com/gb/blog/payfac-vs-iso | vendor | undated | Supports vocabulary list for keyword tags. |
| Mastercard's current payfac registration rules: **not found** (only a vendor remark and an old bulletin). | n/a | | | Do not state scheme rules in outreach. |
| Crypto card issuing runs through a BIN sponsor and a program manager; Mastercard has a Crypto Card program and "Crypto BIN Sponsors" via Engage; crypto converts to fiat before the network. | https://www.mastercard.com/pt/pt/empresarial/payments/consumer-payments/next-gen-payments/digital-asset-solutions/crypto-card-program.html ; https://engagepartners.mastercard.com/English/solutions/solution/Crypto%20Card | primary (network marketing) | undated | ApeCard's buyers are wallets/exchanges/gateways that lack a BIN; competitors are program managers (e.g. Wallester is a Visa-listed issuer advertising white label and crypto cards). |
| Wallester (Visa partner directory) advertises white-label, BIN sponsorship and crypto cards. | https://partner.visa.com/site/partner-directory/wallester-as.html ; https://wallester.com/card-payment-platform/bin-sponsorship | primary / vendor | undated | Named competitor lead for `research-market.md` (confirm before using). |
| Visa and Bridge (Stripe-owned): stablecoin-linked cards live in 18 countries, plan to exceed 100 by end 2026; Phantom and MetaMask named as platforms using them. Press release dated 3 March 2026. | https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-bridge-stablecoin-linked-card-expansion.html | primary | 2026-03-03 | Market is growing but big competitors target the same wallets. Disagreement: secondary press cites "130+ programs in 50+ countries" and later "160 live programs, Q2 FY2026" (crypto.news); the Visa page I fetched gives **no program total**. Do not quote a number in emails. |
| Nium launched a stablecoin-funded card issuance platform across Visa and Mastercard. | https://cointelegraph.com/news/nium-launches-stablecoin-card-issuance-platform-across-visa-and-mastercard | practitioner (trade press) | n/d | Competitor/adjacent: fintech APIs now sell the same thing. |
| Mastercard Crypto Partner Program: 100+ firms; MetaMask US stablecoin card spending. | https://finance.yahoo.com/news/mastercard-visa-deals-jolt-stablecoins-204520644.html | practitioner | 2026 | Existing programme participants are warm but possibly locked in; flag for suppression/priority. |
| Payments buyer titles have no convention: a 2026 analysis of 112 job descriptions found 80+ title variants; Head of Payments is most common; also Head of Payments Strategy, Head of Cross-Border Payments, Payment Infrastructure Lead, Money Movement PM, Head of Merchant Acquiring, SVP Merchant Payments. | https://corefy.com/blog/the-state-of-the-payment-manager-role ; https://fintech.global/globalpaytechsummit/participants/ ; https://kitalent.com/financial-services-and-professional-services-recruitment/payments-recruitment/merchant-acquiring-recruitment/head-of-merchant-acquiring-recruitment.md | vendor / practitioner | 2025-26 | Titles lists need many variants; use `person_seniorities` + `person_titles` together and keep `include_similar_titles` true for discovery. I did not open the 112-JD source myself; relayed from search summary. |
| iGaming: the Head of Payments owns contractual and operational PSP relationships; day-to-day work often sits one level below. | https://fluidpayments.io/articles/head-of-payments-igaming-job-guide/ | vendor | undated | For RampMatch's merchant side and ApeCard's iGaming prospects, directors/managers below Head may be the real operator. |
| "Head of Payments" hiring at a vertical SaaS "bringing payments in-house" is a clear build-payments signal. | https://www.careers-page.com/dexterous-careers/job/7XW54Y75 (and similar) | practitioner (job posts) | undated | Supports the `q_organization_job_titles` trigger. |

### 2b. Segment -> buyer titles -> signals

Segment definitions follow Visa/Mastercard vocabulary where sourced. Buyer titles are my synthesis from the sources above plus the engine's default categories; titles without a source are marked (inference). Signals marked "register" have a sourced registry in 2c.

| Segment | Who it is (industry vocabulary) | Buyer titles (CEO-level first, per engine ordering) | Useful signals (Apollo-detectable in bold) | Brand fit |
|---|---|---|---|---|
| PSP / payment gateway | Payment service provider, gateway, merchant services provider, payment orchestration | Founder, CEO, MD, Head of Partnerships, Head of Payments, CBO, Head of Business Development (note engine bars BD), Head of Growth | **Hiring** (`q_organization_job_titles`: partnerships, merchant onboarding), **new funding**, new licence (EMI/PI/CASP), new market entry | RampMatch primary |
| Payfac / aggregator | Payment facilitator, sub-merchant model, master merchant | CEO, Head of Payments, Head of Partnerships, Head of Risk (excluded by default), Head of Sales | **Headcount growth**, **hiring**; registration with acquirer/scheme (not public: not found) | RampMatch primary |
| ISO / ISV reseller (high-risk ISO) | Independent sales organization, merchant account reseller | Owner, MD, Head of Sales (inference) | Often tiny; Apollo size data unreliable under 11 employees (engine note) | RampMatch (verify fit with rep) |
| Acquirer / bank acquirer | Acquiring bank, merchant acquirer | Head of Merchant Acquiring, Head of Acceptance Solutions, SVP Merchant Payments, Chief Commercial Officer | Rarely cold-email targets; slow cycles (inference) | Probably out of ICP; ask |
| EMI / PI / BaaS | E-money or payment institution, banking-as-a-service | CEO, CBO, Head of Partnerships, Head of Product | Register of the national authority / EBA register; new authorisation | ApeCard secondary |
| Crypto gateway / crypto PSP | Crypto payment processor, crypto checkout | Founder, CEO, CBO, Head of Partnerships, Head of Payments | **Tech**: `bitpay`, `coinbase_commerce` (engine), **hiring**, CASP authorisation or MSB/VASP registration | ApeCard primary; RampMatch (crypto side) |
| On/off-ramp | Fiat-to-crypto ramp, ramp provider | CEO, CBO, Head of Partnerships | **Funding**, new licence | RampMatch (could be listing partners); ApeCard (adjacent) |
| Crypto wallet app | Self-custodial or custodial wallet | Founder, CEO, CPO/Head of Product, Head of Partnerships | **Funding**, **headcount growth**; known: Phantom and MetaMask now issue stablecoin cards via Bridge/Mastercard (so competitors are active in the segment) | ApeCard primary |
| Crypto exchange | CEX/DEX, trading platform | CEO, CBO, Head of Partnerships, Head of Payments / Fiat | **MiCA CASP authorisation** (register), **funding**, **new market launches** | ApeCard primary |
| Neobank / fintech app | Challenger bank, digital wallet, money app | CEO, CPO, Head of Partnerships, Head of Payments | **Hiring** cards/payments product roles, funding, EMI licence | ApeCard secondary |
| iGaming operator | Online casino, sportsbook | Head of Payments, Payments Manager, Finance Director, CFO | PSP churn pain; payments hiring | ApeCard (other platforms) / RampMatch demand side; confirm |
| Forex / CFD broker | Retail FX broker, prop trading | Head of Payments, CFO, MD | Past engine targets (iGaming, forex, VPN/hosting) | Historical campaigns |
| High-risk merchant (demand side) | Nutra, adult, CBD, gaming, forex merchants | Owner, Head of Payments | Not a RampMatch buyer (RampMatch brief targets PSPs, not merchants); ask whether merchants are ever in scope | n/a |

### 2c. Trigger events and where to find them

| Trigger | Source / registry | URL | Source type | Date | Apollo hook |
|---|---|---|---|---|---|
| MiCA CASP authorisation: ESMA Interim MiCA Register, five CSVs (CASPs, ART issuers, EMT issuers, other white papers, non-compliant entities), published weekly. Page states the register is CSV "until mid-2026" when it moves into ESMA's IT systems; whether that has happened: not confirmed. Page "last update" shows a date that looks like a typo; a search snippet showed 19 Oct 2026. Counts reported by press: 309 CASPs (27 Jul 2026), non-compliant list 162. | https://www.esma.europa.eu/esmas-activities/digital-finance-and-innovation/markets-crypto-assets-regulation-mica | primary (counts: practitioner, cointelegraph) | 2026 | Download CASPS.csv, load domains via `q_organization_domains_list[]`. Newly authorised CASPs are a licence trigger. |
| MiCA transitional period ended EU-wide on 1 July 2026 (30 June / 1 July wording differs by source); unauthorised CASPs had to wind down; pending application is not authorisation; some member states ended earlier. | https://www.esma.europa.eu/sites/default/files/2026-06/ESMA75-113276571-1710_Public_Statement_MiCA_transitional_period_ends.pdf ; https://www.klgates.com/MiCAR-Transitional-Period-for-Crypto-Asset-Service-Providers-Expires-What-Luxembourg-Market-Participants-Need-to-Know-Now-7-8-2026 | primary / practitioner | 2026-06 to 07 | Two cohorts: newly authorised CASPs (can add card/payments features) and firms that lost EU access (de-risking and pivot signal). Exclude firms on the non-compliant list. I read the ESMA statement only via the search listing, not its full text. |
| EU PSD2: EBA central register of payment and electronic money institutions (and agents), national authorities authorise; each state keeps its own register. | https://www.eba.europa.eu/risk-and-data-analysis/data/registers/payment-institutions-register | primary | live | Source list for EMI/PI segment; new entries = licence trigger. |
| UK: crypto firms register under the MLRs today; the FSMA cryptoasset regime starts 25 Oct 2027; FSMA applications open 30 Sep 2026; MLR applications after 31 Jul 2027 unlikely to be decided before start. Registration is not FSMA authorisation. The public register list itself: not found in my results. | https://www.fca.org.uk/firms/new-regime-cryptoasset-regulation/registration-under-mlrs-ahead-new-fsma-regime | primary | 2026 | UK crypto firms are now in an authorisation cycle: a "licence in progress" trigger. |
| Hiring: Head of Payments or payments product roles | Apollo `q_organization_job_titles[]` plus `organization_job_posted_at_range` | https://docs.apollo.io/reference/organization-search | primary | live | Cheapest, self-contained trigger. |
| Funding | Apollo `latest_funding_date_range` | same | primary | live | |
| Processor de-risking / shutdown | FTC chair warning letters (26 Mar 2026) to two card networks and two processors on debanking (Holland & Knight summary). Other items are vendor marketing; the "73% of high-risk merchants" claim is unsupported and **rejected**. Specific named PSP exits in 2026: **not found**. | https://www.hklaw.com/en/insights/publications/2026/03/ftc-issues-debanking-warning-letters-to-payment-industry | practitioner | 2026-03-31 | Do not claim a market-wide shutdown in copy. Treat de-risking as a hypothesis the rep verifies per named competitor (`research-market.md` step 3). |
| Card network programme news (Visa, Mastercard, Bridge) | press pages above | | primary | 2026 | Named partner-lists: confirm each pairing first. |
| Market entry, new product launches, new CASP in a country | press / company blogs | not systematically searched | | | Not found as a structured source; manual research flow. |

---

## 3. Region-specific note on titles and segments

Fully sourced facts are limited; the engine's `research-market.md` counting approach (people count per country using `per_page: 1` and `total_entries`) is the right way to size regions. I found nothing public that gives an ICP-sized count of payments companies per region.

---

## 4. Compliance exclusions and consent rules

### 4a. Sanctions and FATF findings

| Claim | Source URL | Source type | Date | How it applies |
|---|---|---|---|---|
| OFAC FAQ 10 lists jurisdictions subject to "broad sanctions (at times referred to as comprehensive)": **Cuba, Iran, North Korea, Ukraine's Crimea region, and Ukraine's Donetsk and Luhansk regions** ("so-called" people's republics). | https://ofac.treasury.gov/faqs/topic/1501 | primary | page undated | Core hard-exclude list for US-nexus compliance. |
| Syria: US comprehensive program ended with an executive order effective 1 July 2025; successor PAARSS program (listed active, updated 24 Sep 2026); State Sponsor of Terrorism designation rescinded effective 24 Aug 2026 (per a law-firm summary). Syria is **on the FATF grey list**. | https://ofac.treasury.gov/sanctions-programs-and-country-information/syria-sanctions-inactive-and-archived ; https://ofac.treasury.gov/sanctions-programs-and-country-information ; https://www.hklaw.com/en/insights/publications/2026/08/a-new-sanctions-landscape-in-the-middle-east | primary / practitioner | 2025-07; 2026-08 | Not comprehensively sanctioned by the US, but high risk. Some law-firm guides still list Syria as comprehensive: disagreement recorded; OFAC's own FAQ list does not include it. Recommend exclude by default, with the reason "FATF grey list and residual designations" and let the rep override. |
| OFAC lists 36 active programs (e.g. Russia Harmful Foreign Activities, Belarus, Venezuela, Burma, Libya, Sudan, Yemen, Nicaragua, Iraq, Lebanon, Mali, South Sudan, Somalia, CAR, DRC, Balkans, Afghanistan, Hong Kong) but the page does not classify which are comprehensive. Iran and Russia programs updated 8 Dec 2026. | https://ofac.treasury.gov/sanctions-programs-and-country-information | primary | 2026-12-10 | Program-based (list-based) sanctions: screen people and companies against the SDN list, not by country alone. |
| Cuba sanctions regulations published 29 Sep 2026 implementing a 1 May 2026 order (OFAC recent action); Hughes Hubbard March 2026 advisory names Iran, North Korea, Cuba, Crimea as comprehensive. | https://ofac.treasury.gov/recent-actions/20260929_33 ; https://files.hugheshubbard.com/files/CLIENT-ADVISORY-US-Sanctions-in-a-Snap-March2026.pdf (PDF unreadable by my fetcher; relied on search snippet) | primary / practitioner | 2026 | Consistent with OFAC FAQ 10. |
| EU 20th Russia package adopted 23 April 2026: sector-wide ban on dealings with Russian crypto providers and platforms (effective 24 May 2026 per HSF Kramer), digital rouble access ban, RUBx ban, a Kyrgyz exchange (A7A5) designated, four third-country institutions banned, 20 Russian banks, Belarus mirrored crypto bans. | https://www.eeas.europa.eu/eeas/russian-energy-revenues-trade-crypto-and-military-industries-targeted-20th-round-eu-sanctions_en ; https://www.hsfkramer.com/de/notes/crt/2026-05/sanctions-tracker-eu-sanctions-package-targets-energy-revenues-the-shadow-fleet-and-financial-circumvention | primary / practitioner | 2026-04-23 | Russia and Belarus are not comprehensive embargoes, but crypto and payments dealings are heavily restricted in the EU. Default exclude: Russia, Belarus and Russian-linked crypto/payment firms. |
| EU and UK lists of occupied-region and comprehensive prohibitions (Crimea, Sevastopol, Zaporizhzhia, Kherson etc.) and UK OFSI measures: **not found** in this pass. | n/a | | | Check EU Regulation 2022/263 and OFSI before finalising. |
| FATF call for action (black list), 30 Oct 2026 plenary, unchanged: **DPRK, Iran** (countermeasures), **Myanmar** (enhanced due diligence). | https://www.fatf-gafi.org/en/publications/Fatfgeneral/outcomes-fatf-plenary-october-2026.html (403 to my fetcher); https://www.regulationtomorrow.com/2026/11/outcomes-fatf-plenary-october-2026/ ; https://regreportingdesk.com/fatf-october-2026-plenary-list-updates/ | primary (unreachable) / practitioner | 2026-10-30 | List taken from the two secondary sources; the full lists are not reproduced in the regulationtomorrow article, so black-list membership rests on regreportingdesk alone. Verify on fatf-gafi.org before shipping. |
| FATF grey list (18, after 4 removals: Bulgaria, Cote d'Ivoire, DRC, Monaco; none added): **Angola, Bolivia, Bosnia and Herzegovina, Cameroon, Haiti, Iraq, Kenya, Kuwait, Lao PDR, Lebanon, Nepal, Papua New Guinea, South Sudan, Syria, Venezuela, Vietnam, Virgin Islands (UK), Yemen**. Vietnam is on watch for next steps. Algeria left in June 2026. Next plenary February 2027. | https://www.fatf-gafi.org/en/publications/High-risk-and-other-monitored-jurisdictions/increased-monitoring-october-2026.html (403); https://regreportingdesk.com/fatf-october-2026-plenary-list-updates/ ; Algeria/June changes from search summary (https://www.fatf-gafi.org/en/publications/Fatfgeneral/outcomes-fatf-plenary-june-2026.html) | primary (unreachable) / practitioner | 2026-10-30 | The 18-name list comes from one secondary article that derived it by subtraction (22 names in June minus 4). The FATF page itself was not readable; mark **verified-by-secondary only**. |
| FATF plenary agreed to accelerate virtual-asset standards implementation and launched a targeted review and accelerated follow-up for jurisdictions with material VA activity. | https://www.regulationtomorrow.com/2026/11/outcomes-fatf-plenary-october-2026/ | practitioner | 2026-11 | Crypto firms in grey-listed jurisdictions face more scrutiny; banks are the readers of ApeCard emails. |
| MiCA register has a non-compliant entities list (162 in July 2026 per press). | ESMA page above; cointelegraph | primary / practitioner | 2026 | Add to exclusion suppression: never cold-email firms on it. |

### 4b. Consent and anti-spam, as it affects who can be targeted

| Claim | Source URL | Source type | Date | How it applies |
|---|---|---|---|---|
| UK (PECR/ICO): the PECR email-marketing rule "does not apply to corporate subscribers" (companies, LLPs); it **does** apply to sole traders and some partnerships (need consent or soft opt-in); if unclear treat as individual. Must not conceal identity and must give a valid opt-out address. | https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/business-to-business-marketing/ | primary | fetched 2026-12-10 | UK limited companies emailable; avoid sole traders/partnerships. Gmail/free-mail addresses are a red flag for sole traders. |
| UK GDPR still applies to named business contacts: lawful bases are consent or legitimate interests (three-part test); privacy information required; the right to object to direct marketing is absolute; keep a suppression list. | same | primary | 2026-12-10 | Record an LIA (legitimate interest assessment) per campaign; honour any objection and suppress. |
| US CAN-SPAM: "no exception for business-to-business email"; accurate headers, honest subject, ad disclosure, physical postal address, opt-out honoured within 10 business days, opt-out works 30 days; penalties up to $53,088 per email (FTC page says updated Jan 2024; one vendor says Jan 2025: disagreement, check current figure). | https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business | primary | 2026-12-10 | No region exclusion needed; templates need address and opt-out. |
| Canada (CASL) requires consent before commercial electronic messages; implied-consent rules for published business addresses, identification and penalty details: **not found** in primary text (CRTC page 403; ISED page lacked detail). A vendor blog says the address must be conspicuously published. | https://ised-isde.canada.ca/site/canada-anti-spam-legislation/en ; https://resources.rework.com/libraries/outbound-prospecting/cold-outreach-laws-explained | primary (thin) / vendor | 2026-12-10 | CASL is the strictest of the three; default to excluding Canada unless counsel clears it (see QUESTIONS). |
| Other EU/EEA member-state rules on B2B cold email (national implementations of ePrivacy): **not researched** | n/a | | | Gap. EU is the ApeCard core region; get a lawyer's read before a large EU send. |
| Singapore, Hong Kong, UAE, Brazil (LGPD), Australia (Spam Act) rules: **not researched** | n/a | | | Gap for SEA/APAC/LATAM/MEA splits in the briefs. |

### 4c. Proposed default exclusions list (for the ICP skill)

Each line: item | basis | status. Hard = block with no override; Soft = default on, rep can override with a reason logged.

| # | Exclusion | Type | Basis and date | Apollo expression |
|---|---|---|---|---|
| 1 | Cuba, Iran, North Korea (HQ) | Hard | OFAC FAQ 10; FATF black list (Iran, DPRK), 2026-10-30 | `organization_not_locations[]` and `person_not_locations[]` |
| 2 | Crimea, Donetsk, Luhansk regions | Hard | OFAC FAQ 10. Apollo's handling of these strings: **not found**; test | `organization_not_locations[]`, plus domain suppression |
| 3 | Russia, Belarus | Soft (recommend on) | EU 20th package crypto and banking bans, 2026-04-23; US program active | `organization_not_locations[]` |
| 4 | Syria | Soft (recommend on) | FATF grey list; US program replaced July 2025 | `organization_not_locations[]` |
| 5 | Myanmar | Soft (recommend on) | FATF call for action (EDD), 2026-10-30 | `organization_not_locations[]` |
| 6 | FATF grey-list HQs: Angola, Bolivia, Bosnia and Herzegovina, Cameroon, Haiti, Iraq, Kenya, Kuwait, Laos, Lebanon, Nepal, Papua New Guinea, South Sudan, Venezuela, Vietnam, British Virgin Islands, Yemen | Soft (rep choice) | FATF 2026-10-30 (secondary-sourced list); review at the Feb 2027 plenary. Note Vietnam and Kenya are large markets; BVI hosts many offshore holding structures | `organization_not_locations[]` |
| 7 | Entities on the ESMA MiCA non-compliant list | Hard | ESMA register, weekly | `not_organization_websites_list[]` |
| 8 | OFAC SDN-listed or EU/UK-listed persons and companies | Hard | List-based sanctions; screening needed, not available in Apollo | Out-of-Apollo screening step (not found in engine) |
| 9 | UK sole traders and partnerships; free-mail addresses on UK targets | Hard for UK | ICO PECR guidance | Check email domain at clean-up |
| 10 | Canada (HQ or person) until counsel clears CASL | Soft (recommend on) | CASL consent regime; primary details not found | `organization_not_locations[]`, `person_not_locations[]` |
| 11 | Existing customers, partners, competitors, already contacted, anyone who unsubscribed or bounced | Hard | `defaults.md` section 4; briefs | `not_organization_websites_list[]` plus Smartlead check |
| 12 | Not-contacted roles: marketing, sales, BD, affiliates, HR, legal, compliance, support, junior | Soft (rep override needed for RampMatch) | `defaults.md` section 1 vs RampMatch brief | `person_not_titles[]` |
| 13 | Companies outside sizes in the brief; 1-10 employees by default | Soft | Engine note on Apollo data quality | `organization_num_employees_ranges[]` |
| 14 | Directories, blogs, consultancies, comparison sites that match payments keywords | Soft | Engine note that keyword search returns blogs about the topic | `q_not_organization_keyword_tags[]` |

Dated exclusions need a review date: FATF lists change three times a year (next plenary February 2027); OFAC FAQ 10 undated; EU packages change several times a year.

---

## What this means for ZepaPay

- **Apollo can express most of an ICP; three things it cannot:** funding stage, department headcount, and region tokens (LATAM, MEA, SEA). The ICP skill should expand regions into country lists itself and use funding date and hiring as triggers instead of stage.
- **Credit model is more nuanced than the flows say.** REST org search costs 1 credit per page; people search is free; the engine's "free" company lookup is a connector tool I could not verify. Before the skill promises free company search, test it and confirm the cost with the connector.
- **`q_organization_keyword_tags` is undocumented for people search**, yet the engine depends on it (find-people from a description; the region-count flow). Run a controlled test (same filter, with and without it) before building on it; fall back to company search then `organization_ids`.
- **Best sourced triggers are public registries and Apollo's own signals:** ESMA MiCA register (weekly CSV), EBA PSD2 register, FCA authorisation cycle (gateway open since 30 Sep 2026, regime 25 Oct 2027), Apollo hiring and funding filters. "Processor shutdown" is not supported by independent evidence in my search; present it as a per-competitor check, not a market claim.
- **Default exclusions should be a two-tier list:** hard (Cuba, Iran, DPRK, Crimea/Donetsk/Luhansk, MiCA non-compliant, SDN-listed, unsubscribed) and soft (Russia, Belarus, Syria, Myanmar, FATF grey list, Canada). Dates and a review schedule must be stored with the list; FATF-list contents here rest on secondary sources.
- **Two brief conflicts need a decision:** RampMatch wants sales/marketing/BD titles that the fixed-looking default rules bar; RampMatch's "exclude sanctioned countries" needs a concrete list. ApeCard's briefs have blanks (regions, excluded countries).
- **Consent:** UK corporate and US B2B email are workable with identification, address and opt-out; Canada, other EU states and APAC/LATAM were not resolved from primary sources and should not be treated as cleared.

---

## Candidate questions for the ICP walkthrough

Format: Question | suggested MCQ options (first is the suggested default) | Apollo field filled. Atlas expands each option to 200-300 characters of context before asking.

| # | Question | Suggested options | Apollo field |
|---|---|---|---|
| 1 | Which buyer type is this campaign for? | A. One segment per campaign (Recommended); B. Primary segments first, secondary later; C. Mixed | segment tag -> `q_organization_keyword_tags[]` |
| 2 | Which kind of payments company counts: PSP, payfac, ISO, acquirer, EMI, orchestration? | A. PSP + payfac + aggregator (Recommended for RampMatch); B. Add ISOs and resellers; C. Add acquirers and banks | `q_organization_keyword_tags[]`, `organization_industries[]` |
| 3 | For crypto: which crypto businesses? | A. Wallets, gateways, exchanges (Recommended for ApeCard); B. Add on/off-ramps; C. Add neobanks and fintech apps | `q_organization_keyword_tags[]`, `currently_using_any_of_technology_uids[]` |
| 4 | Do you want fiat-only, crypto-only or both? | A. Both (Recommended for RampMatch); B. Crypto only; C. Fiat only | `q_organization_keyword_tags[]` |
| 5 | Are high-risk verticals (iGaming, forex, adult, nutra) in or out? | A. In only where the brand allows (Recommended); B. Out; C. In | `q_organization_keyword_tags[]`, `q_not_organization_keyword_tags[]` |
| 6 | Which headcount band? | A. As briefed (ApeCard 10-200, RampMatch 10-1000) (Recommended); B. 11-50 only; C. 51-500 | `organization_num_employees_ranges[]` |
| 7 | Do you want a revenue floor? | A. No (Recommended; currency unclear); B. Yes, in USD | `revenue_range[min/max]` |
| 8 | Which regions are in? | A. Named list from the brief (Recommended); B. Global minus exclusions; C. EU/UK first | `organization_locations[]` |
| 9 | Does "where registered" mean HQ country? | A. Yes, HQ (Recommended; Apollo is HQ-only); B. Operating markets (needs research) | `organization_locations[]` |
| 10 | Which sanction rule applies? | A. Hard list + soft list (Recommended); B. Hard list only; C. Custom list | `organization_not_locations[]` |
| 11 | Exclude FATF grey-list HQs? | A. Yes, except where rep overrides (Recommended); B. Black list only; C. No | `organization_not_locations[]` |
| 12 | Is Canada in scope given CASL? | A. Exclude until cleared (Recommended); B. Include | `organization_not_locations[]`, `person_not_locations[]` |
| 13 | Which triggers raise priority? | A. Hiring payments/partnership roles (Recommended); B. Funding in last 12 months; C. New licence (MiCA/EMI) | `q_organization_job_titles[]`, `latest_funding_date_range`, domain list from register |
| 14 | How recent must a trigger be? | A. 6 months (Recommended); B. 12 months; C. 90 days | `organization_job_posted_at_range`, `latest_funding_date_range` |
| 15 | Do you want growth-stage companies only? | A. No; B. Headcount growth over 20% in 12 months | `organization_headcount_growth_past_n_months`, `_range` |
| 16 | Which buyer roles? | A. Founder/CEO/CBO + Head of Partnerships + Head of Payments (Recommended for ApeCard); B. Add product and finance; C. RampMatch: add sales/BD/growth/marketing (needs rule override) | `person_titles[]`, `person_seniorities[]` |
| 17 | Strict or similar titles? | A. Similar titles on (Recommended for discovery, then trim); B. Strict | `include_similar_titles` |
| 18 | Max people per company and order? | A. 3, finance/payments heads first (Recommended; engine default); B. 3 with CEO first (ApeCard brief); C. 2 | post-search rule |
| 19 | Email quality rule? | A. Verified only (Recommended); B. Verified + likely to engage | `contact_email_status[]` |
| 20 | Do we exclude companies already served by competitors or networks (named customers)? | A. Exclude customers and partners, keep competitors' customers as a priority list (Recommended); B. Exclude all | `not_organization_websites_list[]`, `q_organization_domains_list[]` |
| 21 | Should we use lookalikes from best customers? | A. Yes, up to 5 seeds (Recommended); B. No | `lookalike_organization_ids[]` |
| 22 | UK targeting: limited companies only? | A. Yes, skip sole traders (Recommended); B. Include with consent evidence | `person_locations[]`, email domain check |
| 23 | Credit allowance and list split? | A. Allowance per region/category (Recommended per RampMatch brief); B. One allowance | enrichment (not search) |
| 24 | What happens above 500 companies? | A. Split by region (Recommended; in both briefs); B. Split by segment; C. Raise filters | `organization_locations[]` |
| 25 | Which MiCA/EBA registers to use as lead sources? | A. ESMA CASP CSV for exchanges and wallets (Recommended for ApeCard); B. EBA EMI register; C. None | `q_organization_domains_list[]` |

---

QUESTIONS_FOR_USER
Q1. RampMatch's brief asks for Sales, Marketing, BD and Growth titles, but the default rules say those roles are never contacted. Which applies?  [header: Title rule]
  A. Override for RampMatch only (Recommended) — Treat this brief as a rep rule in `my-rules.md` for RampMatch, since a directory sells to partnership, sales and growth people. The default stays for other brands. Wider titles mean more people to sort per company.
  B. Keep the default rule — Contact only finance, payments, partnerships, product and C-suite. Fewer matches for RampMatch and possibly missing the real buyers, but the engine stays consistent and no brief needs a rule exception.
  C. Add Category 2 for all brands — Define a second category (sales, BD, growth, marketing) as lower priority for every brand, used only when Category 1 has fewer than 3 people. Changes `defaults.md` and every campaign's segments.
Q2. Which sanctions and risk list should "exclude sanctioned countries" use by default?  [header: Sanctions]
  A. Hard plus soft tiers (Recommended) — Hard: Cuba, Iran, North Korea, Crimea, Donetsk, Luhansk. Soft, default on: Russia, Belarus, Syria, Myanmar and the FATF grey list. Reps can override the soft tier with a logged reason. Reviewed after each FATF plenary.
  B. Hard list only — Only the OFAC comprehensive jurisdictions. Widest reach, but sends to FATF-listed and EU-restricted markets (Russia, Belarus), which the banks that read these emails may dislike.
  C. Hard list plus Russia and Belarus — The OFAC comprehensive list plus EU-restricted Russia and Belarus, nothing from the FATF lists. A middle path with simple wording for reps.
Q3. How should Canada, other EU states and APAC/LATAM be treated, since I could not confirm their B2B cold email rules from primary sources?  [header: Consent]
  A. Exclude Canada, check EU first (Recommended) — Exclude Canada by default and have counsel review EU and APAC rules before large sends. UK limited companies and US are workable now from primary guidance.
  B. Proceed everywhere, log basis — Send with an identified sender and opt-out in all regions and record a legitimate-interest note. Fastest, but the Canadian and several EU national rules are unconfirmed.
  C. Limit to UK and US for now — Only target markets whose rules I confirmed. Safest, but cuts the EU, which is ApeCard's core market.
Q4. Should the ICP skill treat the FATF lists in this ledger as verified?  [header: FATF lists]
  A. Verify on FATF's site before use (Recommended) — The FATF pages returned 403 to my tool, so the 18-name grey list rests on one secondary article. Someone opens the FATF 30 Oct 2026 page and confirms before the list is stored in the skill.
  B. Accept secondary sources — Use the list as written and review it after the Feb 2027 plenary. Fast, with a small chance of one wrong name.
  C. Use only the black list — Store DPRK, Iran and Myanmar and skip the grey list entirely. Least maintenance, but grey-listed markets stay in.
