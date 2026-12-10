# Plan: ICP Builder skill

Owner: Atlas (PM). Team: the Lodestar Syndicate (`.claude/agents/TEAM.md`).

## Goal
A skill that helps any ZepaPay rep identify and refine the ICP for a brand,
in two modes:

- **Quick walkthrough:** 5 to 7 multiple-choice questions, "Other" for custom context.
- **Advanced setup:** a longer multiple-choice question bank, same "Other" rule.

It is a module of the Sales Email GTM engine: its output is what the
`zepapay-gtm` workflow reads before step 1 (Find companies), so no rep retypes
the ICP into a run.

## What the samples tell us
The attached ICP training doc shows the same brief getting sharper over time:

| Version | What it has | What was missing |
|---|---|---|
| ApeCard draft | Brand, USP, primary/secondary ICP, size, people, 3 per company | Regions, exclusions, priority order, segmentation basis, credits cap |
| RampMatch v1 | Structured brief sections | Leave-out list, sanctioned countries named, region by HQ, role order |
| RampMatch v3 | One buyer group, proposed secondaries, leave-outs (negative ICP), HQ-based regions, named sanctions, ordered role priority, founder fallback under 50 people, credits cap per region, segment by region, one brand per company | (target quality bar) |

The skill's job is to get a rep from "ApeCard draft" to "RampMatch v3" in one
sitting.

## Work packages

| # | Package | Owner | Model | Output | Done when |
|---|---|---|---|---|---|
| 1 | Research: ICP frameworks of top sales teams | Vesper | sonnet | `docs/research/icp-frameworks-ledger.md` | Sourced ledger + candidate questions |
| 2 | Research: payments ICP, Apollo filter map, exclusions | Vesper | sonnet | `docs/research/payments-icp-apollo-ledger.md` | Field → Apollo map + segments + exclusions |
| 3 | Design decisions from the user (MCQ) | Atlas | opus | answers recorded below | 4 decisions made |
| 4 | Design: ICP schema, question banks, scoring, flow | Oracle | opus | `docs/design/icp-builder-design.md` | Every question maps to a schema field and a downstream use |
| 5 | Build the skill | Forge | sonnet | `skills/icp-builder/` | SKILL.md, flows, question banks, schema, template, examples, evals |
| 6 | QA | Sentinel + Ledger | opus + haiku | review notes | PASS; every MCQ option 200-300 chars where the skill asks the user |
| 7 | Fixes, commit, hand-off | Atlas | opus | commit on a branch | User has the skill + how to run it |

## Decisions (user, 2026-12-10)

1. **Fit:** standalone skill/plugin in this repo now; a short hook PR into
   `zepapay-gtm` later, once the ICP format has settled.
2. **Storage:** git, `icp-profiles/<brand>/`, versioned. No personal data in it.
3. **Output:** Apollo-first. The engine's automation is wired to Apollo, so the
   primary output is a machine-readable profile whose fields are real Apollo
   search parameters (company + people), ready to run. A short brief for the
   rep to approve is rendered from it, never the other way round.
4. **Scope:** the full run brief: targeting, people, exclusions, segments,
   message inputs (pains, triggers, proof, promo, CTA), credits cap, senders
   and mailboxes, timing, holidays, start rules. Sending stays draft-only and
   the engine's fixed rules still win.

5. **Industry-agnostic.** The skill is not payments-only. Core questions are
   generic; industry knowledge (segments, titles, signals, keywords) lives in
   swappable industry packs, payments being the first.
6. **Country exclusions:** hard + soft tiers, for every brand and industry.
   Hard: never targeted. Soft: excluded by default, a rep may lift it for a run
   with a logged reason.
7. **Consent by region:** Canada excluded by default (CASL); US and UK limited
   companies open; EU/APAC/LATAM allowed with a logged legitimate-interest
   note, flagged for counsel before large sends.
8. **FATF grey list:** stored as "to verify" until someone confirms it on
   FATF's 30 Oct 2026 page.
9. **Role overrides (Atlas):** a profile may widen or change the engine's
   people categories for its brand (as RampMatch v3 did), stored as run rules,
   never as edits to `defaults.md`. Fixed rules still win.

Team defaults (Atlas, not asked): sanctioned-country exclusion list applied by
default with a one-line confirm; segments under 20 leads merged, as the
engine's defaults already say.
10. **Team data:** sender names, mailbox addresses and test recipients live in
    a git-ignored `local.json`; profiles hold sender roles and the brand
    domain only.
11. **People per company:** default 3; the email skill's "at most 2" rule is
    listed as an open item in every brief for the sales lead to settle.
