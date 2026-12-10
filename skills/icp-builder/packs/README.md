# Industry packs

A pack is one industry's vocabulary for the ICP Builder. The questions are
generic; a pack supplies the options that make them specific. `payments` is the
first pack, `generic` is the fallback.

## Format (JSON)

```json
{
  "id": "payments", "version": 1, "name": "Payments and fintech",
  "applies_when": { "min_hits": 3, "terms": ["psp", "acquiring", "payfac", "..."] },
  "segments": [ {
    "id": "psp_processor", "label": "...", "vocabulary": [],
    "keywords": ["3-6 phrases, in the words the industry uses"],
    "primary_keywords": ["2-3 best, used when this segment is searched with others"],
    "keywords_status": "to_verify", "tech_uids": [],
    "size_default": ["11,49", "50,200"], "ladder_default": "payments_buyer",
    "titles": ["..."], "pains": [{"id": "p1", "text": "..."}, {"id": "p2", "text": "..."}],
    "signals": ["recent_funding"], "adjacent": ["payment_gateway"],
    "leave_outs_default": ["psp_directories"], "brand_fit": ["..."], "sources": ["..."]
  } ],
  "role_ladders": [ { "id": "...", "label": "...", "engine_relation": "default|order_change|extends|replaces",
                      "categories_mode": "engine_default|order_change|extend|replace",
                      "tiers": [ {"rank": 1, "label": "...", "titles": ["..."], "seniorities": ["head"]} ],
                      "never_contact_delta": [] } ],
  "signals": [ { "id": "recent_funding", "label": "...", "description": "200-300 characters",
                 "detect": "apollo|register|research|manual", "apollo": {}, "cost": "...", "recency_days": 365, "angle": "...", "source": "..." } ],
  "leave_outs": [ { "id": "psp_directories", "label": "...", "not_keywords": ["two words or more"], "why": "..." } ],
  "facets": [ { "id": "rails", "header": "Rails", "question": "...?", "options": [ {"label": "...", "description": "200-300 characters", "value": "both"} ],
                "effects": { "both": { "add_keywords": [], "add_not_keywords": [], "drop_segments": [], "replace_keywords_from_segments": [] } } } ],
  "quick_fallback": { "q2_buyers": [ {"label": "...", "description": "200-300 characters", "sets": {}} ], "q5_roles": [ "..." ] },
  "claims_notes": ["..."]
}
```

## Rules for every pack

- `keywords`: 3 to 6 per segment, in the words the industry uses for itself. `keywords_status` stays `to_verify` until a free count returns more than 0 for each. The research step records the result in the profile, never in the pack.
- `not_keywords`: two words or more, so a short word cannot drop real targets ("bank" would drop "neobank").
- Titles plus `person_not_titles` stay under 100 combined (Apollo rejects 100 or more).
- `people.include_similar_titles` defaults to false, matching the engine.
- No funding stage anywhere. Apollo has no stage filter.
- Pains describe the prospect's situation, never a promised outcome.
- A pack never contains countries. Exclusions are global (`data/exclusions.json`).
- Every option description a rep sees (`signals[].description`, `facets[].options`, `quick_fallback`) is 200 to 300 characters. `icp.py check-options --all` checks them.

## Picking a pack

Research counts the distinct `applies_when.terms` found on the brand's site. A pack
needs at least `min_hits` (3) distinct **specific** terms. Generic words (merchant,
gateway, wallet, payout, payment on its own) never pick a pack, so keep them out of
`terms`.

## How build-apollo uses a pack

`primary_keywords` of each primary segment are interleaved (one segment's first,
then the next's first, and so on), then facet `add_keywords` are appended; the
total is capped at 6. A single primary segment uses its full `keywords`.
Secondary segments are searched with their first 4 `keywords`. Leave-outs'
`not_keywords` go to `q_not_organization_keyword_tags`. A facet value's
`effects` add or remove keywords and segments.

## The generic pack

No segments ship. Research builds up to 3 from the customer types the site names
("for X", "built for Y"), with keywords from the site's phrase plus up to 3 common
industry terms, all `to_verify`. For a pack-less profile put the keywords in
`targeting.primary.keywords` (3-6) and, for secondaries,
`targeting.secondary.keywords` (a map of segment id to keywords); `build-apollo`
uses them; labels go in `targeting.segment_labels`. Quick-mode Q2 writes these for the
generic pack. `icp.py selftest` builds a B2B SaaS brand this way and checks it
scores. No invented segments: if the site names none, Q2 uses
`quick_fallback.q2_buyers`.

## Adding a pack

1. Copy `generic.json`, set `id`, `name`, `applies_when.terms` (at least 6 terms).
2. Add segments with sources. Mark unverified facts `to_verify`.
3. Run `python3 -I SKILL_DIR/scripts/icp.py check-options --all`.
4. Build a worked example profile and run `validate`, `refresh` and `render` on it.
