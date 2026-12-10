# Option rules

Every question the rep sees follows these rules. `icp.py check-options` enforces
the ones it can, on the bank files at build time and on every runtime payload
before the question tool is called.

## 0. Every step ends with a question

Every ICP step closes with a clickable multiple-choice question (the question
tool), never with a bare list of numbered replies. It follows every rule below.
The sets that recur (after start, research, the questions, the review, the
save) are in `questions/next-steps.json`: use them as written, and
`icp.py check-options --all` covers them. In Claude chat, where there is no
question tool, print the same question as a numbered list with the same context
text under each option, and let the rep answer with a number or their own words.

## 1. The rules

| Rule | Detail |
|---|---|
| Count | 2 to 4 options per question. The tool adds "Other"; never write an "Other" option |
| Order | The Recommended option is first. Its label ends with ` (Recommended)`. One per single-select question |
| Label | 5 words or fewer, not counting the ` (Recommended)` marker |
| Header | 12 characters or fewer |
| Question | Ends with `?` |
| **Description** | **200 to 300 characters** (Python `len()`, Unicode code points): what it means, what it changes, the trade-off |
| Claims | No rates, fees, reserves, settlement times, approval promises or invented facts in any option |
| Plain words | No internal codes in anything the rep reads: not "I1 to I4", "D3", "C16", "32/32", "tier A" or "9 terms matched". Say "the priority list", "people per company", "32 of 32 checks pass" |
| Neutral core | The banks in `questions/` are industry-neutral. Industry wording (payments, crypto, PSPs) lives in `packs/` and reaches the rep through pack-supplied text |

Ask no open question in prose. The rep can always type their own answer through
"Other".

## 2. Where the options come from

Each question record in `questions/*.json` has `options_source`:

| Value | Built from | If the source is missing |
|---|---|---|
| `static` | The texts in the bank | n/a |
| `static_ranked` | The texts in the bank; which one is Recommended is decided at runtime | Bank order |
| `pack` | The pack's segments, ladders, signals, leave-outs and facets, ranked by research | The pack's `quick_fallback` texts |
| `research` | Website phrases, URLs, a promo found | The static fallback in the bank |
| `profile` | The saved profile (refine) | n/a, refine needs a profile |
| `next-steps` | `questions/next-steps.json`, the closing question of each step | n/a |
| `runtime_profiles` | Saved profiles and the email skill's brand list (brand question) | The static fallback |

**Recommended precedence** (first that applies): the rep's existing profile value
(refine) > what the rep wrote in this chat or a pasted brief > website evidence >
Apollo counts > pack default > engine default.

## 3. Runtime description template

Every runtime option:

`<What it means for this brand, in the site's own words where possible>. <What it sets, or "Becomes a run-only rule">. <Evidence: "Site: /partners", "Apollo: ~1,200 people (estimate)">. <Trade-off>.`

Each question's own `template` field gives the slots for its options.

## 4. Fixing length before the call

Build the payload, run `python3 -I SKILL_DIR/scripts/icp.py check-options -`
with the JSON on stdin (the same shape the question tool takes: `questions[]`
with `question`, `header`, `multiSelect`, `options[]` of `label` and
`description`), and fix what it lists.

- **Under 200 characters:** add to the trade-off clause.
- **Over 300 characters:** drop the evidence clause first, then shorten the meaning clause. Never cut the trade-off.
- Do not pad with filler. Say a real consequence: what the answer changes later, or what it costs.

Without Bash (Claude chat), count by hand and aim for 210 to 260.

## 5. "Other" answers

Stored verbatim in `meta.source_answers[].other_text`. Map the text to fields; the
next reply's first bullet echoes the mapping ("Other: 'orchestration only' ->
segment `orchestration`"). Text that cannot become an Apollo parameter is stored in
`targeting.manual_checks[]` and shown in the brief as "manual check".

## 6. Example payload

```json
{"questions": [{
  "question": "What company size should we target?",
  "header": "Size",
  "multiSelect": false,
  "options": [
    {"label": "11 to 200 employees (Recommended)", "description": "Small and mid-size firms where a founder or one head of department decides fast. Skips 1 to 10, where Apollo's data often is not a real business. A smaller list than a wide band, but replies come from people who can say yes."},
    {"label": "11 to 1,000 employees", "description": "A wider net that adds established mid-market firms, close to RampMatch's 10 to 1,000. A bigger list with larger buying teams, so the role order and the 3-per-company limit matter more. Good when the niche is small."}
  ]}]}
```
