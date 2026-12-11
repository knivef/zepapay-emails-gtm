# ICP step 4: Review

Turn the answers into the files the rep approves. Free and local. Show the
result, the gaps, and stop.

## 1. Run the script, in this order

```bash
python3 -I SKILL_DIR/scripts/icp.py refresh icp-profiles/<slug>/profile.json   # build-apollo + diff-defaults + score
python3 -I SKILL_DIR/scripts/icp.py validate icp-profiles/<slug>/profile.json [--mode advanced] [--local icp-profiles/<slug>/local.json]
python3 -I SKILL_DIR/scripts/icp.py render icp-profiles/<slug>/profile.json [--local icp-profiles/<slug>/local.json]
```

Fix every `ERROR` and re-run. Warnings are shown, not hidden. Exit codes:
`validate` 0 ok, 1 errors, 2 warnings only.

## 2. Check the engine's live defaults

Glob `**/zepapay-gtm/rules/defaults.md` under `~/.claude/plugins` (the zepapay-gtm plugin's `rules/defaults.md`, not a file in this repo). If its "Rules
version" is not 14, say so in one bullet and use the live file's values where they
differ. The snapshot (`data/engine-defaults.json`) is part of this plugin, not
the rep's folder: say it needs a refresh in the ICP builder's repo, and do not
edit it from a rep's session.

## 3. Claims and the email skill

`validate` runs the claims pre-check on the promo, pains and proof. Show any hit
with compliant wording (`data/claims-precheck.json` has a rewrite hint per
pattern). Conflicts with `highrisk-cold-email` are listed as OPEN ITEMS, never
resolved by the profile:

1. Brand status: Ape Card is "not sold by cold email"; RampMatch is unknown to the email skill.
2. People per company: the router says at most 2; this profile says 3 (the team default). **Always listed, for the sales lead.**
3. A CTA link in email 1: the email skill keeps links out of email 1 and decides the wording.
4. A promo with a percent sign or fee figure: `needs_approved_line`.

## 4. Precedence (say it once if overrides exist)

Engine Fixed rules > this profile's run rules (this run only) > the rep's
`my-rules.md` > the zepapay-gtm plugin's `rules/defaults.md`. Overrides are listed under "RULES FOR THIS
RUN ONLY" in the brief. They are never written to the plugin's `rules/defaults.md` or to `my-rules.md`.

## 5. Reply

Show: the completeness line (plain words, from the script), the checks that fail
(if any), the brief summary (primary group, size, regions, roles, credit cap, how
the rep starts), the run-only rules, the open items, and any exclusion data past its
review date. No codes: say "people per company", not "C16".

```
ICP step 4 of 5: Review. Done.

- Completeness: 32 of 32 checks pass (ready to run); extras 2 of 2
- Primary: small accountancy firms; 11 to 200 employees; global by HQ
- 2 rules for this run only (people)
- 4 open items: email skill status, 2 vs 3 per company, exclusion lists to verify, counsel review
- Brief: icp-profiles/exampleco/brief.md

[question tool: "What should we do with this brief?" (ns.review)
 1. Save and hand off (Recommended): <200-300 characters of context>
 2. Change something: <200-300 characters of context>
 3. Show the full brief here: <200-300 characters of context>]
```

If a check that blocks the run prompt fails (`score` exit 1): name the checks in
plain words and close with `ns.review_gaps` instead. The run prompt carries a
DRAFT banner, and the hand-off is not offered. In Claude chat print the same
options as a numbered list with the same context text.
