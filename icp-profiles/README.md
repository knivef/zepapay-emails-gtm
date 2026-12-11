# ICP profiles

One folder per brand. Each is built by the `icp-builder` skill
(`skills/icp-builder/`) and read by the `zepapay-gtm` workflow. A rep's profiles
live in their own work folder, next to `gtm-runs/`, and are versioned in git
only when that folder is a repo. This folder holds the team's reference copies.

```
icp-profiles/<brand-slug>/
  profile.json         primary artifact: Apollo-ready, versioned (meta.version = v1, v2, v3 ...)
  brief.md             rendered, for the rep to approve
  run-prompt.md        rendered, paste-ready zepapay-gtm prompt (placeholders for people)
  CHANGELOG.md         rendered from meta.changelog
  research.md          company-level public facts with URLs; no people
  local.json           GIT-IGNORED: sender names, mailbox addresses, test recipients
  run-prompt.local.md  GIT-IGNORED: run-prompt.md with local.json filled in
```

The brand slug is the brand name in lowercase, letters and digits only
("Ape Card" becomes `apecard`).

## What goes in git, and what never does

| In git | Never in git |
|---|---|
| `profile.json`, `brief.md`, `run-prompt.md`, `CHANGELOG.md`, `research.md` | `local.json` (sender names, mailbox addresses, test recipients) |
| Sender **roles** (a ref and a title), the brand's mailbox **domain** | `run-prompt.local.md` (the run prompt with names and addresses filled in) |
| Company-level public facts, with URLs | Any lead, lead email or CSV, anything under `gtm-runs/` |

`.gitignore` covers `local.json`, `**/local.json`, `**/run-prompt.local.md`,
`*.csv` and `gtm-runs/`. `icp.py validate` fails a profile that contains an email
address. Start `local.json` from `local.example.json` (a copy sits next to each
profile and in `skills/icp-builder/templates/`).

## Worked example: `rampmatch/`

RampMatch v3, the reps' best brief, re-expressed as a profile. It passes all 32
completeness checks. Read `rampmatch/brief.md` first, then `profile.json`.

Differences from the reps' brief v3, all from the team's decisions: the soft
country tier (Russia, Belarus, Syria, Myanmar, other occupied Ukrainian regions,
the FATF grey list marked "to verify", Canada) and consent by region are applied by
default; pains come from the payments pack; names and addresses live in
`local.json`; the people-per-company conflict with the email skill (3 vs 2) is an
open item for the sales lead.

Check it any time:

```bash
python3 -I skills/icp-builder/scripts/icp.py validate icp-profiles/rampmatch/profile.json
python3 -I skills/icp-builder/scripts/icp.py score    icp-profiles/rampmatch/profile.json
python3 -I skills/icp-builder/scripts/icp.py render   icp-profiles/rampmatch/profile.json --check
```

`brief.md`, `run-prompt.md` and `CHANGELOG.md` are rendered. Change the profile
(through refine, or `bump` and `refresh`), then render again. Never edit the
rendered files by hand.
