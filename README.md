<img src="assets/icon.svg" width="64" height="64" alt="">

# ZepaPay Emails GTM

Created in [T3 Code](https://t3.codes).

## ICP Builder skill

A multiple-choice walkthrough that defines and refines a brand's ideal customer
profile and full run brief, then saves it as an Apollo-ready profile the
`zepapay-gtm` workflow can run. It never spends credits and never touches Apollo,
Smartlead or Notion.

| You get | Where |
|---|---|
| `profile.json`: Apollo search filters, people rules, exclusions, segments, messaging, sending plan | `icp-profiles/<brand>/` |
| `brief.md` (to approve) and `run-prompt.md` (for a zepapay-gtm session in another folder or in Claude chat) | `icp-profiles/<brand>/` |
| A worked example, RampMatch v3 | `icp-profiles/rampmatch/` |

### Install

It is recommended with the [zepapay-gtm](https://github.com/iam-joey/zepapay-gtm)
outbound workflow and is listed in its marketplace. In Claude Code, if you
already have zepapay-gtm:

```
/plugin marketplace update zepapay-gtm
/plugin install zepapay-icp-builder@zepapay-gtm
```

Or straight from this repo:

```
/plugin marketplace add knivef/zepapay-emails-gtm
/plugin install zepapay-icp-builder@zepapay-emails-gtm
```

In Claude chat or Cowork, upload `dist/icp-builder.skill` under Settings > Skills.

Open Claude in your outbound work folder (the one zepapay-gtm uses). Profiles
are saved there in `icp-profiles/<brand>/`, and a zepapay-gtm session in the
same folder runs one when you say "run <Brand>'s ICP".

The skill is `icp-builder`. Sender names, mailbox addresses and test recipients
go in a git-ignored `local.json` (start from
`skills/icp-builder/templates/local.example.json`), never in the profile.

Build the upload file again after changing the skill, from the repo's top folder:

```
(cd skills && zip -q -r -X ../dist/icp-builder.skill icp-builder -x 'icp-builder/evals/*' -x '*.pyc' -x '*__pycache__*' -x '*.DS_Store')
```

### Run it

Say what you want in plain words. The skill picks the mode from your message.

| Say | You get |
|---|---|
| "Set up an ICP for RampMatch, the quick version" | 7 multiple-choice questions, each pre-filled from free research, the last one a screen of defaults to confirm (about 5 minutes) |
| "Advanced setup for ApeCard" | 39 questions in 10 rounds of up to 4: evidence, leave-outs, signals, consent, segments, messaging and sending (20 to 30 minutes) |
| "Refine RampMatch, here are the results" | Asks what changed, treats small samples as directional only, saves the next version with a changelog entry |
| (paste a brief) | Imports it and asks only what it left empty |

It works one step at a time and ends every step with a clickable multiple-choice question (a numbered list in Claude chat). Every question has an "Other" for your own words.

For maintainers, the script is stdlib only (Python 3.9 or newer):
`python3 -I skills/icp-builder/scripts/icp.py check-options --all` checks every
option text is 200 to 300 characters, and `validate`, `refresh`, `score` and
`render` work on any profile, and `selftest` runs the script's own checks.

