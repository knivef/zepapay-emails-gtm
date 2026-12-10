# ICP step 3 (refine): learn from results and change what is wrong

Use when a profile exists and the rep brings results, won or lost deals, notes,
or a review date has come. Question bank: `questions/refine.json`.

## 1. Inputs (at least one)

| Input | How it arrives | Stored in the profile |
|---|---|---|
| Campaign results per segment: delivered, bounced, replies, positive replies, meetings | The rep pastes numbers or a Smartlead CSV export; or, with the Smartlead connector, read-only analytics for campaigns whose name starts with `run.list_name` | Counts only, in the changelog entry |
| Reply codes | Counts per code, or reply texts the rep shows you (never stored). Codes: `wrong_person, uses_competitor, too_small, too_big, not_now, not_interested, unsubscribe, positive` | Counts per code |
| Rep notes | Free text | A summary of up to 3 lines in the changelog |
| Closed-won or closed-lost | Company names or domains + reason codes `price_terms, compliance_country, wrong_type, timing, competitor, no_response` | Won domains go to `exclusions.companies` and lookalike seeds; lost reasons become suggestions |

Files under `gtm-runs/` may be read for counts. Nothing from them is copied into
the profile.

## 2. Sample-size rules (decide what may change)

| Delivered in a segment | What may change | Say |
|---|---|---|
| under 100 | No change based on rates. Allowed: roles (from reply codes), exclusions (from won or lost), messaging angle | "Too early to judge <segment>: <n> delivered. Directional at best." |
| 100-749 | Narrow or pause only if positive = 0 **and** at least 3 coded negatives share one reason; one variable per segment | "Directional: <n> delivered, not enough to compare rates reliably." |
| 750 or more | Rate comparisons between segments allowed; still one variable per segment per version | "Enough to compare a 3% vs 6% reply rate." |

Positive replies and meetings are the main metric. Never quote vendor
benchmarks as targets. One variable per segment per version.

## 3. Suggestion rules (they set the Recommended option)

- `wrong_person` at 30% or more of coded replies (at least 5 coded): move the role named in "talk to X" replies up one tier, or add it.
- `too_small` 3 or more: raise the size floor one Apollo band. `too_big` 3 or more: lower the cap.
- `uses_competitor` 3 or more: the `competitor_customer` signal or an angle change, not a drop.
- Lost `compliance_country` 2 or more for one country: a soft exclusion for it, with the reason logged.
- Won 1 or more: add the won domains to the exclusions and up to 5 as lookalike seeds (`lookalike_organization_ids`, to_verify).

## 4. Questions

Round 1: RF1 Trigger, RF2 Segment action (one per segment with data, at most 3;
the rest stay "keep"), RF3 Roles. Round 2: RF4 Exclusions, RF5 Message, RF6 Save.
Header: `ICP step 3 of 5: Refine, round 1 of 2.`

"Pause" is offered only when the 100+ rule allows it. Option text for each
segment starts `<Segment>: <n> delivered, <p> positive, <m> meetings (too early |
directional | comparable).` Run `check-options` before each call.

## 5. Save

Only the fields chosen in RF2-RF5 change. Then:

```bash
python3 -I SKILL_DIR/scripts/icp.py bump icp-profiles/<slug>/profile.json --mode refine \
  --why "<evidence with sample sizes>" --change "<path>|<from>|<to>|<reason>" \
  --held "<segment held for too little data>" --inputs "<what the rep gave>" --review first_campaign
python3 -I SKILL_DIR/scripts/icp.py refresh icp-profiles/<slug>/profile.json
```

`bump` adds 1 to `meta.version`, sets `meta.updated` and `meta.review_by`, and
appends the changelog entry (`templates/changelog-entry.md.tmpl`). RF6 "Save as
a draft" adds `--status draft`. RF6 "Discard" writes nothing. Then close with `ns.questions_done` (`questions/next-steps.json`) and go to ICP step 4. The `--change` value uses a vertical bar as separator, so URLs and times survive.
