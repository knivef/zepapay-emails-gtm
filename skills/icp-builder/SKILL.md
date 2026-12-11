---
name: icp-builder
description: Builds and refines a brand's ICP (ideal customer profile) and full run brief for ZepaPay's outbound engine, as a multiple-choice walkthrough, quick (7 questions) or advanced (39 questions), and saves an Apollo-ready profile.json, a rep brief and a paste-ready zepapay-gtm run prompt under icp-profiles/<brand>/ in the rep's work folder, where the zepapay-gtm workflow reads it. Use this whenever a rep or the team mentions ICP, ideal customer profile, "who should we target", "who do we go after", defining, setting up, updating or refining targeting for a brand, a new brand, "set up a run brief", "quick setup", "advanced setup", "run brief", buyer types, segments, exclusions, role priority or credit caps, pastes a brief like the RampMatch or ApeCard one, or shares campaign results (replies, meetings, won or lost deals) to learn from, even if they never say "ICP". Run it before the zepapay-gtm workflow, so nobody retypes targeting into a run.
---

# ICP Builder

A walkthrough that takes a rep from "ApeCard draft" to "RampMatch v3": one
buyer group, leave-outs, named countries, ordered roles, a credit cap, a
sending plan. Every question is multiple choice. The answer is saved as a
profile the `zepapay-gtm` workflow runs: in a zepapay-gtm session opened in
the same folder, "run RampMatch's ICP" starts at its step 1 with the
profile's filters, no prompt to paste.

Four ways in: **quick** (7 questions, the last one on a defaults screen), **advanced** (39
questions in 10 rounds), **refine** (a saved profile plus results), **import**
(the rep pastes a brief). Industry knowledge is not in the questions: it lives
in packs (`packs/`), payments first, `generic` for anything else.

## Fixed rules

1. **Free only.** Never spend Apollo credits. Use only `apollo_organizations_lookup` and `apollo_mixed_people_api_search` (per_page 1 for counts). Credits belong to the zepapay-gtm run, which asks for them.
2. **Read-only everywhere.** Create nothing in Apollo, Smartlead or Notion: no lists, accounts, contacts, campaigns or log rows.
3. **No personal data in git.** `icp-profiles/` never holds lead names, lead emails or the team's own names and addresses. Those go in `local.json`, which git ignores.
4. **Claims rules.** Pains, proof, promo and CTA text pass `icp.py claims-precheck`. A hit is shown to the rep with compliant wording. The `highrisk-cold-email` skill has the final word.
5. **The engine's Fixed rules win.** A profile cannot contain a value that breaks them: credits without a named yes; pre-approving the engine's attach, test email, timing or start steps (each runs only on the rep's yes in the chat, and a start only after the rep asks and then confirms); skipping the log; claims. `icp.py validate` rejects such a profile.
6. **Never edit zepapay-gtm's `defaults.md` or the rep's `my-rules.md`.** Differences become "RULES FOR THIS RUN ONLY" in the run prompt.
7. **Hard-tier countries cannot be lifted.** A soft-tier lift needs a reason, which is logged in the profile.
8. **Every question is multiple choice**: 2-4 options, Recommended first, 200-300 characters of context each, with "Other" available.
9. **Git:** only when the work folder is a git repo. Commit only after the rep says yes, on the current branch, and never push. A folder that is not a git repo just keeps the files.

## How to talk to the rep

The rep is a salesperson in the middle of the day. Every reply has this shape.

1. **First line: where they are.** `ICP step 3 of 5: Quick questions, round 1 of 3.`
2. **Then the result, as bullets.** Numbers first, a few words each. If the rep typed "Other", the first bullet echoes how you read it ("Other: 'orchestration only' -> segment `orchestration`").
3. **Anything the rep must do, as numbered steps**, one action per step.
4. **Last: a clickable question** (the question tool) with 2-3 next steps, your recommendation first, each with 200-300 characters of context. The next-step sets that recur are in `questions/next-steps.json`: use them as written. A reply never ends with a bare list of numbered replies.

```
ICP step 2 of 5: Research. Done.

- Site: invoicing software for small accountancies
- Industry pack: generic (no specific industry terms found)
- Email skill: does not know this brand yet (pre-run check needed)
- Apollo: connected; ~3,900 senior people at matching companies (estimate)

[question tool: "What should we do after the research?"
 1. Start the questions (Recommended): <200-300 characters of context>
 2. Switch quick or advanced: <200-300 characters of context>
 3. Fix the research first: <200-300 characters of context>]
```

**In Claude chat (no question tool)** print the same question and options as a
numbered list, each option with the same context text, and ask the rep to answer
with a number or their own words.

**One step per reply.** Finish a step, report it, give the three replies and
stop. A question round is one reply with one tool call, and the closing next-step question is that call. Never run two ICP
steps in one go, even when the rep says "carry on".

**Questions.** In Claude Code use the question tool: at most 4 questions per
call, a header of 12 characters or fewer, 2-4 options, Recommended first with
" (Recommended)" at the end of its label. The tool adds "Other"; never write an
"Other" option. In Claude chat with no question tool, print the same round as
numbered blocks with options A-D and "or type your own"; the rep answers
"1B 2A 3C". Before every tool call, including the next-step question, run the payload through
`python3 -I SKILL_DIR/scripts/icp.py check-options -` and fix any option that
is not 200-300 characters (rules: `questions/option-rules.md`). Without Bash,
count by hand.

## The five ICP steps

| ICP step | Name | Flow | Ends with |
|---|---|---|---|
| 1 | Brand and mode | `flows/start.md` | Question tool (only what is missing) |
| 2 | Research (free) | `flows/research-brand.md` | Report + 3 numbered replies |
| 3 | Questions | `flows/quick.md`, `flows/advanced.md` or `flows/refine.md` | Question tool, one round per reply |
| 4 | Review | `flows/review.md` | Brief summary, completeness, gaps + 3 replies |
| 5 | Save and hand off | `flows/export.md` | Files saved, git diff, 3 replies |

These are the ICP builder's steps. They are not the engine's steps 1-13, so
the header always says "ICP step".

## Where to start

| What the rep says or brings | Start at |
|---|---|
| "Build an ICP for X", "who should we target for X", "new brand" | ICP step 1 (Quick is the Recommended mode) |
| "Update", "refine", "results", "that campaign did X", won or lost deals | ICP step 1 with Refine Recommended |
| A pasted brief (like RampMatch v1 or v3) | Import: parse it into a draft profile, run Quick but ask only the empty fields, run the defaults screen |
| "Give me the run prompt for X" | ICP step 4, then 5, with the saved profile |
| "Run X's ICP", "find companies for X" with a saved profile | Not this skill: that is the zepapay-gtm run, which reads the profile itself. Say so in one line |
| "Quick setup" or "advanced setup" | Skip the mode question; go to step 2 |
| A question ("what is a soft-tier country?") | Answer it from `data/` without starting a step |

If the brand is not clear, ask the brand question (`questions/entry.json`).
If it is a new brand with no website, ask for the site in "Other"; research
then falls back to the rep's words and static options, and says so.

## Files

Profiles live in the rep's work folder: the folder their zepapay-gtm
sessions open in, next to `gtm-runs/`, never inside the skill. The
zepapay-gtm workflow looks for them there. In this repo,
`icp-profiles/rampmatch/` is the team's reference copy.

```
icp-profiles/<brand-slug>/
  profile.json         primary artifact, Apollo-ready, versioned (in git when the folder is a repo)
  brief.md             rendered: what the rep approves
  run-prompt.md        rendered: for a zepapay-gtm session in another folder or in Claude chat; placeholders for people
  CHANGELOG.md         rendered from meta.changelog
  research.md          company-level public facts with URLs; no people
  local.json           GIT-IGNORED: sender names, mailbox addresses, test recipients
  run-prompt.local.md  GIT-IGNORED: run-prompt.md with local.json filled in
```

**Team data (decision 10).** Sender names, mailbox addresses and test
recipients live only in `local.json`. Profiles hold sender roles (a `ref` and a
title) and the brand's mailbox domain. If a rep pastes a brief with names and
addresses, write them to `local.json`, never to the profile.
`templates/local.example.json` is the starting point.

**People per company (decision 11).** The default is 3. The email skill's router
says at most 2 contacts per company per sequence. Every brief lists that as an
open item for the sales lead; do not resolve it yourself.

`SKILL_DIR` means the folder this file is in. The script is stdlib only:

| Command | What it does |
|---|---|
| `icp.py validate <profile>` | Schema, Apollo parameter names, titles under 100, hard tier present, no email addresses, Fixed-rule and claims checks, review dates. Exit 0 ok, 1 errors, 2 warnings |
| `icp.py init <Brand> --website <url> --pack <id>` | Starts `icp-profiles/<slug>/profile.json` with every default filled in and a `TODO` on each field a question must set (`validate` rejects any TODO left). Sets the holiday waves if the run overlaps year-end |
| `icp.py build-apollo <profile>` | Writes the `apollo.*` blocks from the rest of the profile. Never edit them by hand |
| `icp.py expand-regions LATAM EU` | Prints a region's countries (`--minus-exclusions <profile>`) |
| `icp.py diff-defaults <profile>` | Writes `meta.engine_overrides` and `meta.open_items` |
| `icp.py score <profile>` | Completeness out of 32, blockers, extras; `--write` stores it |
| `icp.py refresh <profile>` | build-apollo, diff-defaults and score in one go |
| `icp.py waves <profile>` | Sets `run.blackouts` and `run.waves` when the run overlaps a blackout window |
| `icp.py render <profile> [--local local.json]` | Writes brief.md, run-prompt.md, CHANGELOG.md (and the local run prompt) |
| `icp.py check-options <file or ->` | Every option 200-300 characters, labels 5 words or fewer, 2-4 options. `--all` checks the banks and packs |
| `icp.py claims-precheck "<text>"` | Pass, or the claims pattern that hit |
| `icp.py tier <companies.csv> --profile <profile>` | Adds fit, timing and tier A/B/C to a company CSV (stays in `gtm-runs/`) |
| `icp.py bump <profile> --mode ... --why ... --change "path|from|to|reason"` | Version + 1, changelog entry, review date |
| `icp.py ladder <pack> <ladder> [--function F]` | Prints a role ladder's tiers as JSON (the function ladder needs `--function`) |
| `icp.py selftest` | Runs the script's own checks: claims patterns, size bands, the RampMatch example and a generic B2B SaaS brand |

Run it as `python3 -I SKILL_DIR/scripts/icp.py <command>`.

## Packs

A pack holds one industry's segments, keywords, titles, pains, signals,
leave-outs and quick-mode fallbacks (`packs/README.md`). Research picks it:
the pack with at least 3 distinct specific `applies_when.terms` on the brand's
site wins (generic words like "merchant" or "payment" alone never pick one); a brand the email skill knows, or a brief naming a payments vertical,
picks `payments` directly; otherwise `generic`. Say which pack and why in one
bullet. Packs never contain countries: exclusions are global (`data/`).

## Data the rep never edits

`data/` holds regions, country tiers (hard and soft, each `verified` or
`to_verify`), consent by region, blackouts, a snapshot of the engine defaults,
the allowed Apollo parameters, scoring weights and the completeness checks.
Whoever verifies the FATF list or an EU package changes `status` and `as_of`
there, in a commit.

## Precedence with the engine

Engine Fixed rules > this profile's run rules (this run only) > the rep's
`my-rules.md` > engine `defaults.md`. The claims rules and brand router of
`highrisk-cold-email` win over all of them for email content. If the live
`defaults.md` is not Rules version 14, say so in one bullet and use its values.

The engine also learns from the rep (its `defaults.md` section 13): a rule
the rep states goes to their `my-rules.md`. A profile's run rules are not
the rep's rules and are never copied there. A change to a profile goes
through this skill's refine mode, as a new version.
`flows/review.md` has the details.

## Lines not to cross

- Never spend credits, and never call `apollo_mixed_companies_search`, `apollo_people_bulk_match` or any `apollo_agent_*` tool.
- Never create anything in Apollo, Smartlead or Notion.
- Never put a lead, a lead email, a team member's name or a mailbox address in `icp-profiles/` (use `local.json`).
- Never lift a hard-tier country. Never drop a soft-tier country without the rep's reason.
- Never edit `defaults.md` or `my-rules.md`.
- Never start, schedule or attach mailboxes, and never offer to. Those are the engine's steps 9 to 12, each run only on the rep's yes in the chat, and a start only after the rep asks and then confirms. Nothing in a profile pre-approves them; the run prompt says so.
- Never commit without a yes, never push, never commit `local.json`, `*.csv` or `gtm-runs/`. Never run `git init` in a rep's folder.
- Never state rates, fees, reserves, settlement times, approval promises or invented facts in any profile text.
