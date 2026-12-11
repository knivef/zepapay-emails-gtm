## 0.2.0 - 2026-12-11

- Works with zepapay-gtm Rules version 14 (13 steps). The defaults snapshot, run prompt, brief and start questions now say that attaching mailboxes, the test email, the timing and the start each need the rep's yes in the chat, and a start only after the rep asks and then confirms. Nothing in a profile pre-approves them.
- Profiles are saved in the rep's work folder (`icp-profiles/<brand>/`, next to `gtm-runs/`), where zepapay-gtm reads them: "run <Brand>'s ICP" starts at step 1 with the profile's filters. The run prompt stays for other folders and Claude chat.
- Export works in a folder that is not a git repo: the files are saved and nothing is committed (`ns.export_nogit`).
- Research reuses the brand profile from zepapay-gtm's brand step (`gtm-runs/_brands/<brand>.md`) when it is under 30 days old.
- Test emails go to the rep's own address only, as the engine requires.
- New profiles default to sending 09:00 to 18:00, the engine's own default.
- Installable from the zepapay-gtm marketplace as `zepapay-icp-builder`; `dist/icp-builder.skill` for Claude chat and Cowork.

## 0.1.0 - 2026-12-10

- ICP Builder skill in `skills/icp-builder/` with quick, advanced and refine modes, plus start, review and export flows.
- Payments and generic ICP packs in `skills/icp-builder/packs/`, with shared question banks, data rules and JSON schemas.
- `skills/icp-builder/scripts/icp.py` for option checks (200-300 characters) and profile validation.
- RampMatch worked example in `icp-profiles/rampmatch/` (profile, brief, run prompt, CHANGELOG) and the `icp-profiles/README.md` guide.
- Research ledgers and design docs in `docs/` (ICP frameworks, payments ICP, ICP Builder design, question banks, profile schema, plan).
