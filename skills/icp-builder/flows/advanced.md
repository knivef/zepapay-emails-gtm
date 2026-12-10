# ICP step 3 (advanced): 39 questions in 10 rounds

Question bank: `questions/advanced.json` (slots A1 to J2). The slots A2, C1, C4,
D1 and E1 are the quick questions with the same ids and texts: read them from
`questions/quick.json`. C5 and C6 come from the pack's `facets`. D3b is a
follow-up and is not counted. Option rules: `questions/option-rules.md`.

Start the profile with `icp.py init` (see `flows/quick.md`) unless one exists.

## Rounds (one tool call per reply, at most 4 questions)

| Round | Questions | Theme |
|---|---|---|
| R1 | A1 What, A2 Offer, A3 Proof, A4 Promo | Brand and offer |
| R2 | B1 Evidence, B2 Bad fit, C1 Buyers, C4 Size | Evidence and core targeting |
| R3 | C2 Secondary, C3 Leave out, C5 Facet 1, C6 Facet 2 | Company shape |
| R4 | C7 Fit filters, D1 Regions, E1 Roles, F1 Signals | Filters, regions, roles, signals |
| R5 | D3 Exclusions (+D3b), D4 Consent, D5 Exclude cos, E2 Order | Compliance and order |
| R6 | E3 Per company, E4 Fallback, E5 Never, F2 No signal | People rules |
| R7 | G1 Segment by, G2 Big lists, G3 Credit cap, G4 Run type | Segments and volume |
| R8 | H1 Pain, H2 Angles, H3 Sequence, H4 CTA | Messaging |
| R9 | H5 Language, I1 Mailboxes, I2 Timing, I4 Start | Sending |
| R10 | I3 Holidays, J1 Success, J2 Review | Calendar and review |

Header: `ICP step 3 of 5: Advanced, round 6 of 10.` After R5 and after R10 add a
one-line progress note.

No question depends on another in its own round. Questions that depend on an
earlier round (`depends_on` in the bank) are built from its answer.

## Rules

- **Skip** a question whose field is already set by quick answers or an import, unless the rep chose "Full advanced setup" from a refine.
- **Skip by `ask_if`:** C5 and C6 only if the pack has that many facets (the generic pack has none); F2 only if F1 picked a signal; D3b only after D3 = "Lift a soft country".
- **E3 (people per company):** 3 is the default and Recommended. The email skill says 2: the brief lists it as an open item. Do not swap the options unless the sales lead has settled it.
- **D3 and hard tier:** a request to lift a hard-tier country is refused in one line that names the basis (OFAC FAQ 10).
- **I1 Mailboxes:** option B and C ask for sender names and addresses in "Other". Write them to `local.json` (git-ignored), and put only `{ref, title}` and `mailbox_gates` in the profile. Never put a name or an address in `profile.json`.
- **A4 Promo and H1 Pain:** run `icp.py claims-precheck` on every promo, pain and proof text before it is offered or saved. A hit becomes a "reworded, no figures" or "get the line approved" option.
- **I3 Holidays:** use the overlap computed from `data/blackouts.json` and the start date plus the sequence span; if there is an overlap, offer the waves options.
- **J2 Review:** option A sets `meta.review_by` to the last scheduled email + 14 days.
- "Other" answers: store verbatim in `meta.source_answers[].other_text`, echo the mapping in the next reply's first bullet.

Fill the profile fields from `fills` in each question record. After R10, go to
ICP step 4 (`flows/review.md`).

## Closing

After R10 (or when the rep stops early) close the step with `ns.questions_done`
from `questions/next-steps.json`, through the question tool; in Claude chat print
it as a numbered list with the same context text.
