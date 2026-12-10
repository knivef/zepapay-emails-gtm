# ICP step 1: Brand and mode

Work out which brand and which mode, ask only what is missing, in **one**
question tool call. Close with the next-step question, then stop; research is the next reply.

## 1. Read the rep's message

Look for:

| Look for | Sets |
|---|---|
| A brand name, a website | brand, website |
| "quick", "advanced", "refine", "update", "results", "run prompt" | mode |
| A pasted or attached brief (RampMatch v1 or v3 style) | mode = **import** |
| Campaign numbers, won or lost deals, "this didn't work" | mode = **refine** |

Then look for `icp-profiles/<slug>/profile.json` (slug = brand name in
lowercase, letters and digits only: "Ape Card" becomes `apecard`).

## 2. Ask what is missing (`questions/entry.json`)

- **Q0 Brand** (header `Brand`): only if no brand was named. Options are built at
  runtime: saved profiles, newest first, then active brands from the
  `highrisk-cold-email` skill's `references/brands.md`, up to 4. A new brand
  comes in through "Other": name and website. Static fallback: RampMatch, ApeCard.
- **Q00 Mode** (header `Mode`): only if no mode was named and no brief was pasted.
  Recommended: Refine if a profile exists, otherwise Quick.

Runtime options follow `questions/option-rules.md`. Run `check-options` on the
payload before the call.

## 3. Import mode

If the rep pasted a brief: parse it into a draft profile (`icp.py init`, then
fill every field the brief answers). Run Quick mode, but ask only the questions
whose fields the brief left empty. The defaults screen still runs. Record each
brief-answered question as `{"q": "<id>", "choice": "from_brief"}` in
`meta.source_answers`.

Names, mailbox addresses and test recipients in a pasted brief go to
`icp-profiles/<slug>/local.json` (`templates/local.example.json`), never into
`profile.json`. Sender roles go into `run.senders` as `{ref, title}`.

## 4. No website

For a new brand with no website, ask for it through Q0's "Other". If the rep
has none, research falls back to the rep's own words and the static options.
Say so in the step 2 report.

## 5. Reply

```
ICP step 1 of 5: Brand and mode. Done.

- Brand: ExampleCo (saved profile v3, updated 2026-12-10)
- Mode: Refine
- Site: https://exampleco.example/

[question tool: "What should we do next?" (ns.start)
 1. Start the free research (Recommended): <200-300 characters of context>
 2. Change the mode: <200-300 characters of context>
 3. Change brand or website: <200-300 characters of context>]
```

Close with the `ns.start` question (`questions/next-steps.json`), through the
question tool. In Claude chat, print the same options as a numbered list with the
same context text. If nothing needed asking (the rep named brand, site and
mode), still close with it.
