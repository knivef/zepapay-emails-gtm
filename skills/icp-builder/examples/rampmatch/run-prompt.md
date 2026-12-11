Run the zepapay-gtm workflow for RampMatch. Go one step at a time and wait
for my reply after each step. Start with the pre-run checks, then the brand
step.

ICP profile: icp-profiles/rampmatch/profile.json, version 3 (approved).
Use its Apollo filters exactly as written below.
Everything under "RULES FOR THIS RUN ONLY" applies to this run. Do not save
it to my-rules.md.

BRAND
- Brand: RampMatch
- Website: https://rampmatch.com/
- What it does: A directory for payment processors that connects merchants to PSPs.
- Feature to lead with: Create and set up an account for your payment brand and get connected to merchants looking for payment options in ecommerce, marketing, iGaming, nutra and other sectors. RampMatch is for both high-risk and non-high-risk PSPs.
- Proof points you may use: Lookalike source: https://nominal.top/en/catalog/psp. Lookalikes of companies listed there, plus facts sourced from rampmatch.com. No names in emails.
- Promo: Set up an account and list your payment brand for free. (pre-check: pass; the email skill has the final word)
- The highrisk-cold-email skill does not know RampMatch. In the pre-run checks, tell me whether it will write for RampMatch; if it will not, stop there and tell me what it needs.
- This is partner outreach to payment companies, not merchant outreach.
- The claims rules still apply: no promise of merchant volume, leads or approvals.

WHO TO TARGET
- Primary, as one buyer group: Payment processors, payment facilitators and payment aggregators, crypto and fiat.
- In the brand step, do not ask me to pick one of several buyer types. Confirm this group, then propose secondaries for me to accept or drop.
- Secondaries to propose: Payment gateways; Payment orchestration platforms; ISOs and merchant acquirers (non-bank); High-risk merchant account providers; Crypto payment gateways and processors; On/off-ramps; Open banking and alternative payment method providers; EMIs, payment institutions and BaaS.
- Leave out: Other PSP directories and comparison sites; Payment consultants and brokers; Banks; Card schemes.
- Company size: 10 to 1,000 employees.
- Regions: Global, by headquarters country (Apollo has no registration country; tell me if you find a better field).
- Exclude: Cuba, Iran, North Korea, Crimea, Donetsk, Luhansk, Russia, Belarus, Syria, Zaporizhzhia, Kherson, Myanmar, Angola, Bolivia, Bosnia and Herzegovina, Cameroon, Haiti, Iraq, Kenya, Kuwait, Laos, Lebanon, Nepal, Papua New Guinea, South Sudan, Venezuela, Vietnam, British Virgin Islands, Yemen, Canada (the other occupied regions of Ukraine, Myanmar and the FATF grey list: to verify).
- Consent:
  - Canada excluded (CASL) unless lifted with a reason.
  - US: brand postal address in the mailbox signature; working opt-out (CAN-SPAM).
  - UK: limited companies only. Skip sole traders, partnerships and free-mail addresses (PECR).
  - EU: legitimate interest logged. Counsel review before sending to more than 500 leads in this region in one run.
  - LATAM: legitimate interest logged; local rules not researched. Counsel review above 500 leads.
  - MEA: legitimate interest logged; local rules not researched. Counsel review above 500 leads.
  - SEA: legitimate interest logged; local rules not researched. Counsel review above 500 leads.
  - Rest of APAC: legitimate interest logged; local rules not researched. Counsel review above 500 leads.
- Exclude these companies: rampmatch.com.
- If more than 500 companies qualify, split them by region: LATAM, NA, EU, MEA, SEA, APAC_REST. Show me the count per region before finding people.

PEOPLE (RULES FOR THIS RUN ONLY)
- Contact: Partnerships, BD, sales, growth, marketing. This replaces the default categories and the default 'never contacted' list for this run. Still skip: HR, legal, compliance, design, support, junior roles (analyst, assistant, intern).
- At most 3 per company. When there are more, keep them in this order:
  1. Head, VP or Director of Partnerships: Head of Partnerships, VP Partnerships, Director of Partnerships, Partnerships Director
  2. Head, VP or Director of Business Development: Head of Business Development, VP Business Development, Director of Business Development
  3. Head, VP or Director of Sales, or CRO: Head of Sales, VP Sales, Director of Sales, Sales Director, Chief Revenue Officer
  4. Head, VP or Director of Growth: Head of Growth, VP Growth, Director of Growth
  5. Head, VP or Director of Marketing, or CMO: Head of Marketing, VP Marketing, Director of Marketing, Marketing Director, Chief Marketing Officer
  6. Managers in those areas: partnerships, BD, then marketing: Partnerships Manager, Business Development Manager, Marketing Manager
- At a company under 50 people with none of these, take one person: Founder, Co-Founder or CEO.
- The email skill's router says at most 2 contacts per company per sequence; this profile says 3. Show me that conflict in the pre-run checks and keep 3 unless I say otherwise.
- Verified emails only. Hold back catch-all addresses.
- Apollo credits: never go over 500 in total without asking me. If the list needs more, split it by region and ask me for an allowance for each part, with the number. Every spend still needs my named yes.

SEGMENTS AND CAMPAIGNS (RULES FOR THIS RUN ONLY)
- Segment by region, not by role: LATAM, North America, Europe, MEA, Southeast Asia, Rest of APAC. One campaign per segment. Merge a segment under 20 leads into the nearest timezone and tell me.
- This run is for real. Name campaigns "RampMatch PSP Partners | RampMatch | <Region>" with no TEST.
- One company hears from RampMatch only. Skip anyone who bounced, replied or unsubscribed in an earlier campaign.

EMAILS (RULES FOR THIS RUN ONLY)
- 2 emails per campaign. Language: English.
- Email 1: Lead with the feature and the free listing.
- Email 2: A different angle, sent as a reply in the same thread.
- Pain to speak to, per segment: Payment processors (PSPs): Each new merchant vertical needs its own sales effort and acquiring set-up; Payment facilitators and aggregators: Sub-merchant growth depends on a steady flow of new merchants.
- Call to action: fill in the form at https://rampmatch.com/partners, in email 1 and 2. highrisk-cold-email keeps links out of email 1; it decides how email 1 points to the form. The page must be live before any start is offered.
- Sign off with %signature%, opt-out line last.
- Holiday timing: No email from 2026-12-24 to 2027-01-03. Wave A: email 1 before 2026-12-24, later emails not before 2027-01-04. Wave B: separate campaigns named with " | Wave B" from 2027-01-04, delays [0, 4]. Show me the wave A count (ready mailboxes x 25 x weekdays before 2026-12-24) and a day-by-day calendar before loading.

SENDING
- Senders: sender_1, Head of Partnerships [FILL IN: sender_1 name and mailbox in local.json]; sender_2, Partnerships Lead [FILL IN: sender_2 name and mailbox in local.json]; sender_3, Partnerships Lead [FILL IN: sender_3 name and mailbox in local.json]; sender_4, Partnerships Lead [FILL IN: sender_4 name and mailbox in local.json]
- Mailboxes, rampmatch.com only: [FILL IN: sender_1 mailbox], [FILL IN: sender_2 mailbox], [FILL IN: sender_3 mailbox], [FILL IN: sender_4 mailbox]. Confirm each one exists in Smartlead and show its warmup status.
- Do not attach sender_1's mailbox [FILL IN: sender_1 mailbox] before 2026-12-17. On or after that date it still has to pass the ready check.
- Check that each mailbox's signature has the sender's name and title.
- The mailboxes are shared by all the campaigns. Work out the daily load per mailbox across every campaign together, not per campaign.
- Order: none.
- Timing: 09:00-21:00 in each campaign's own region timezone, Monday to Friday. Where a campaign mixes regions, use UTC+01:00. Show me the timezone you propose for each campaign and wait for my answer.
- Test emails go to my own address only, as the engine's rules say. I forward them to [FILL IN: test recipients from local.json] myself.
- Attaching the mailboxes I confirm, the test email, the timing and the start (steps 9 to 12) each need my yes in the chat. Nothing in this profile pre-approves them. Before you attach, check and show me: every attached mailbox passes the ready check (warmup on, reputation 95 or more, 14 days or more, connects); https://rampmatch.com/partners loads and its form works. If one fails, tell me.
- Start: only when I ask for it in the chat and then choose Start on the list you show me. Earliest: as soon as the checks pass (tell me when they do).

APOLLO FILTERS (from the profile; use as written, except the untested ones listed at the end)
Company search: {
  "q_organization_keyword_tags": ["payment processing", "payment facilitator", "payment service provider", "payment aggregator", "merchant services", "crypto payment processing"],
  "q_not_organization_keyword_tags": ["payment directory", "psp comparison", "payment provider reviews", "comparison website", "payments consultancy", "payment consultant", "merchant account broker", "commercial bank", "retail bank", "banking group", "card network", "card scheme"],
  "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"],
  "organization_locations": [],
  "organization_not_locations": ["Cuba", "Iran", "North Korea", "Crimea", "Donetsk", "Luhansk", "Russia", "Belarus", "Syria", "Zaporizhzhia", "Kherson", "Myanmar", "Angola", "Bolivia", "Bosnia and Herzegovina", "Cameroon", "Haiti", "Iraq", "Kenya", "Kuwait", "Laos", "Lebanon", "Nepal", "Papua New Guinea", "South Sudan", "Venezuela", "Vietnam", "British Virgin Islands", "Yemen", "Canada"]
}
Region splits: LATAM: 36 countries; NA: 2 countries; EU: 49 countries; MEA: 59 countries; SEA: 8 countries; APAC_REST: 26 countries (full lists in profile.json)
People search: {
  "person_titles": ["Head of Partnerships", "VP Partnerships", "Director of Partnerships", "Partnerships Director", "Head of Business Development", "VP Business Development", "Director of Business Development", "Head of Sales", "VP Sales", "Director of Sales", "Sales Director", "Chief Revenue Officer", "Head of Growth", "VP Growth", "Director of Growth", "Head of Marketing", "VP Marketing", "Director of Marketing", "Marketing Director", "Chief Marketing Officer", "Partnerships Manager", "Business Development Manager", "Marketing Manager", "Founder", "Co-Founder", "CEO"],
  "person_not_titles": ["HR", "Human Resources", "Recruiter", "Talent Acquisition", "Legal", "General Counsel", "Compliance", "Designer", "Customer Support", "Support", "Intern", "Assistant", "Analyst"],
  "include_similar_titles": false,
  "person_seniorities": ["founder", "owner", "c_suite", "vp", "head", "director", "manager"],
  "person_not_locations": ["Cuba", "Iran", "North Korea", "Crimea", "Donetsk", "Luhansk", "Russia", "Belarus", "Syria", "Zaporizhzhia", "Kherson", "Myanmar", "Angola", "Bolivia", "Bosnia and Herzegovina", "Cameroon", "Haiti", "Iraq", "Kenya", "Kuwait", "Laos", "Lebanon", "Nepal", "Papua New Guinea", "South Sudan", "Venezuela", "Vietnam", "British Virgin Islands", "Yemen", "Canada"],
  "contact_email_status": ["verified"],
  "not_organization_websites_list": ["rampmatch.com"],
  "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"],
  "organization_ids": "$from_step_1"
}
Untested filters, and what to do if Apollo rejects or ignores one:
- q_not_organization_keyword_tags: Not tested yet. If Apollo rejects or ignores it, leave it out and drop companies whose name or description matches a leave-out phrase when you review the list.
- person_not_titles: Not tested yet. If Apollo rejects or ignores it, leave it out and drop people with those titles when you sort and trim.
- person_seniorities: Not tested yet. If Apollo rejects or ignores it, leave it out and check seniority by title when you sort and trim.
- person_not_locations: Not tested yet. If Apollo rejects or ignores it, leave it out and drop people in those countries when you clean the list.
- contact_email_status: Not tested yet. If Apollo rejects or ignores it, leave it out and keep only verified emails when you clean the list.
- not_organization_websites_list: Not tested yet. If Apollo rejects or ignores it, leave it out and drop those companies' domains when you clean the list.
- organization_not_locations: Crimea, Donetsk, Luhansk, Zaporizhzhia and Kherson may not match as Apollo locations: drop Ukrainian companies whose HQ city is in those regions at review.
