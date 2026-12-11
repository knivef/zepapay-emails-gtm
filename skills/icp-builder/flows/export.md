# ICP step 5: Save and hand off

## 1. Save

Files go to `icp-profiles/<slug>/` in the rep's work folder (the folder this
session is open in, next to `gtm-runs/`): `profile.json`, `brief.md`, `run-prompt.md`,
`CHANGELOG.md`, `research.md`. Render again if anything changed:

```bash
python3 -I SKILL_DIR/scripts/icp.py render icp-profiles/<slug>/profile.json --local icp-profiles/<slug>/local.json
```

`--local` also writes `run-prompt.local.md` (the run prompt with sender names and
mailbox addresses filled in). Without `local.json`, `run-prompt.md` carries
`[FILL IN: ...]` placeholders.

If a check that blocks the run prompt fails, or the profile is a draft, `render`
still writes the files but puts `DRAFT: do not run; these checks fail: ...` (or
`this profile is a draft`) at the top of **both** run prompts, and exits 1. Do not
offer the hand-off then; go back to `ns.review_gaps`.

Set `meta.status` to `approved` only when the rep says the brief is approved.
`draft` is a valid save.

## 2. Is the work folder a git repo?

```bash
git rev-parse --is-inside-work-tree
```

If it is not (most reps' outbound folders are not), skip sections 2b to 4: the
files are saved and that is the hand-off. Never run `git init` for the rep.
Close with `ns.export_nogit` instead of `ns.export`, and say in one bullet
"Git: this folder is not a repo, so the files are just saved".

## 2b. Check git ignores the team's data

```bash
git check-ignore icp-profiles/<slug>/local.json icp-profiles/<slug>/run-prompt.local.md
```

Both paths must be printed (that means ignored). If either is not, close with
`ns.export_ignore` and **stop**: on "Add the ignore lines" append `local.json`,
`**/local.json` and `**/run-prompt.local.md` to `.gitignore`, show the change, and
stop again so the rep can look at it. Do not continue to the commit in the same reply.

## 3. Show what changed, do not commit yet

```bash
git status --short icp-profiles/
git diff --stat icp-profiles/
```

`local.json`, `run-prompt.local.md`, any `*.csv` and `gtm-runs/` must not appear.
Show the count of changed files.

## 4. Commit only on the rep's yes

Message: `<Brand> ICP v<N>` plus one line on what changed. Current branch. Never push.
**Add only the named files**, never the folder and never `git add -A`:

```bash
git add icp-profiles/<slug>/profile.json icp-profiles/<slug>/brief.md \
        icp-profiles/<slug>/run-prompt.md icp-profiles/<slug>/CHANGELOG.md \
        icp-profiles/<slug>/research.md
```

(Skip a file that does not exist. `local.json` and `run-prompt.local.md` are never
added.)

## 5. Hand off

The zepapay-gtm workflow reads `profile.json` itself. In a zepapay-gtm session
opened in this same folder, the rep says "run <Brand>'s ICP" and the run starts
at step 1 with the profile's filters (the hook is described in
`docs/design/icp-builder-design.md` section 9.6). Say that first.

The run prompt is for everything else: a session in another folder, or Claude
chat. Its path is `icp-profiles/<slug>/run-prompt.local.md` (or `run-prompt.md`
if there is no local file). It says that nothing in the profile pre-approves
the engine's attach, test email, timing or start steps: each runs only on the
rep's yes in the chat, and a start only after the rep asks and then confirms.
This skill never starts anything.

## 6. Reply

```
ICP step 5 of 5: Save and hand off. Done.

- Saved ExampleCo v3: profile, brief, run prompt, changelog
- Completeness: 32 of 32 checks pass (ready to run)
- Git: 4 files changed, not committed yet; local.json is ignored
- Run it: say "run ExampleCo's ICP" in a zepapay-gtm session in this folder
- Run prompt, for anywhere else: icp-profiles/exampleco/run-prompt.local.md

[question tool: "What should we do with the saved files?" (ns.export)
 1. Commit these files (Recommended): <200-300 characters of context>
 2. Change something first: <200-300 characters of context>
 3. Show the run prompt here: <200-300 characters of context>]
```

Close with `ns.export` from `questions/next-steps.json` (`ns.export_nogit` if the
folder is not a git repo, `ns.export_ignore` if git does not ignore `local.json`). In Claude chat print the same options as a
numbered list with the same context text.

This skill writes no log row. The engine records the profile and its version in
the version release of every run that used it.
