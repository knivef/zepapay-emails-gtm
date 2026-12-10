# ICP step 3 (quick): seven questions

Question bank: `questions/quick.json`. Option rules: `questions/option-rules.md`.
Research (step 2) pre-fills the recommendations. Start the profile with
`icp.py init <Brand> --website <url> --pack <pack>`: it writes
`icp-profiles/<slug>/profile.json` with every default filled in and a `TODO`
marker on each field a question must set. `validate` rejects any TODO left.

## Rounds (one tool call per reply)

| Round | Questions |
|---|---|
| 1 | Q1 Offer, Q2 Buyers, Q3 Size, Q4 Regions |
| 2 | Q5 Roles, Q6 Emails |
| 3 | Defaults screen, then Q7 Defaults (Q7b only on "Change a few") |

Header for each reply: `ICP step 3 of 5: Quick questions, round 1 of 3.` (round 3 is the defaults screen and question 7).

Build each question's options from its `options_source` (`static`,
`static_ranked`, `pack`, `research`). Recommended first, precedence: the rep's
profile value (refine) > what the rep wrote or pasted > the site > Apollo counts
> pack default > engine default. Run `check-options` on the payload.

If the Q1 answer changes **what the brand sells** (not only the lead feature),
rebuild the Q2-Q4 options and ask them again before round 2.

## Mapping answers to the profile

| Answer | Fields set |
|---|---|
| Q1 Offer | `brand.lead_feature` (and `what_it_does` if confirmed); `messaging.sequence.email_plan[0].angle` |
| Q2 Buyers | `targeting.primary` {label, segments, as_one_group}; with the generic pack (no segments in the pack) also write `targeting.primary.keywords` (3-6, the site's own words), `targeting.secondary.keywords` (a map of segment id to keywords) and `targeting.segment_labels` (id to plain label), because `build-apollo` uses them; `targeting.secondary` {proposed, adjacent segments}; `targeting.leave_outs` (pack `leave_outs_default` of the chosen segments); `meta.pack`; `brand.outreach_type` (partner if the site has a directory, channel or partner programme) |
| Q3 Size | `targeting.size` {label, min, max}. "10 to 1,000" becomes min 10, max 1000 |
| Q4 Regions | `targeting.regions.include`; `targeting.split_rule.labels`; `exclusions.consent.rules` for those regions (from `data/consent.json`) |
| Q5 Roles | `people.ladder`, `people.categories_mode`, `people.priority_order` (the ladder's tiers), `people.never_contact` (engine list minus the ladder's `never_contact_delta`) |
| Q6 Emails | `messaging.sequence` {emails, delays_days, email_plan}, `messaging.cta` {type, url, in_emails, must_be_live, status_at_save} |

"Other" text is stored verbatim in `meta.source_answers[].other_text`. Map it to
fields; if it cannot become an Apollo parameter, put it in
`targeting.manual_checks[]` and say "manual check" in the brief.

Also set, from the answers and research: `brand.*` (name, website,
what_it_does, outreach_type, email_skill_status), `messaging.pains` (pack pain
p1 for each primary segment), `messaging.promo` (found promo; run
`claims-precheck`; a hit sets `needs_approved_line`), `messaging.proof`,
`exclusions.consent.li_note` (template in `data/consent.json`),
`run.list_name` (`<Brand> <primary label, 3 words or fewer>`), the pack's
`claims_notes`.

## Defaults screen (the third reply)

Show a table `Field | Default for <brand> | From` from
`questions/defaults-screen.json`, with the real values for this brand. Flag with
`!` any conflict or `to_verify` item: the FATF grey list and Myanmar are
`to_verify`; **people per company is 3 and the email skill says 2** (decision
11: say it plainly, it is an open item for the sales lead). Then ask Q7.

Derived defaults to compute, not copy:

- `segments.basis`: **region** if GLOBAL or 2 or more regions with one buyer group; **buyer_type** if 2 or more primary segments with different pains; else **role**. Set `segments.units` and `segments.merge.into` (nearest_timezone, closest_type, engine_default) to match.
- `run.blackouts` and `run.waves`: `icp.py init` sets them when the run overlaps the year-end window (`data/blackouts.json`). Run `icp.py waves <profile>` again if the start moves; `score` check C31 tells you when waves are missing.
- `meta.review_by`: last scheduled email + 14 days.

| Q7 answer | Next |
|---|---|
| Use all defaults | ICP step 4 |
| Change a few | Q7b (multi select) is the switch to **partial advanced**: say so in the reply ("switching to partial advanced setup for the rows you picked"). Ask only the advanced questions behind the chosen groups (sending and timing: I1-I4; exclusions and consent: D3-D5; people rules: E3-E5; segments and credits: G1-G4; these slot codes are for you, never show them to the rep), in rounds of up to 4, then show the defaults screen again |
| Full advanced setup | `flows/advanced.md`, skipping answered questions |

Messaging (pains, proof, promo, angles) is reached through "Other" on Q7b
("messaging" asks A3, A4, H1, H2).

Record every answer in `meta.source_answers` as `{q, round, mode, choice,
other_text, version}`. Then go to ICP step 4 (`flows/review.md`).

## Closing

Q7 is the last question of this step. After "Use all defaults" (or when a partial
or full advanced round ends) go to ICP step 4. A round that ends with an answer
needing no further question closes with `ns.questions_done`
(`questions/next-steps.json`).
