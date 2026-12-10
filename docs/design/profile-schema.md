# ICP Builder: profile schema

Companion to `docs/design/icp-builder-design.md`. The build writes §2 to
`skills/icp-builder/schema/profile.schema.json`, §3 to
`skills/icp-builder/examples/rampmatch/profile.json`, and §4 to
`schema/local.schema.json`. `icp.py validate` implements the same rules in
stdlib Python, because the `jsonschema` package is not available to reps. The
schema file serves as the spec and for editor support.

## 1. Blocks, fields and who uses them

| Block | Field | Type | Downstream use (engine step or skill) | Source |
|---|---|---|---|---|
| meta | profile_id, version (int), status (draft/approved), created, updated | | Run prompt header; version release line | D2; v1/v3 numbering |
| meta | pack {id, version}, engine_defaults_version, data_versions | | Review step (staleness warnings) | design |
| meta | evidence_level (hypothesis/evidence), success_metric, review_by | | Refine | FW §1, §4 |
| meta | engine_overrides[] (derived) | | RULES FOR THIS RUN ONLY; hook | D9 |
| meta | open_items[] (derived) | | Brief OPEN ITEMS; pre-run checks | design |
| meta | completeness (derived) | | Brief; export gate | v3 bar |
| meta | changelog[], source_answers[] | | CHANGELOG.md; audit of answers | user ask |
| brand | name, slug, website, what_it_does, lead_feature | | ENG pre-run check 4, step 6 | v3 BRAND |
| brand | outreach_type (partner/merchant/other), email_skill_status | | Q5 ladder rank; pre-run check | v3; HCE |
| targeting | primary {label, segments[], as_one_group, do_not_ask_to_pick} | | ENG brand step, step 1 | v3 |
| targeting | secondary {status, segments[]} | | ENG brand step (accept or drop) | v3 |
| targeting | leave_outs[], facets{}, size{}, regions{}, split_rule{} | | ENG step 1 | v3 |
| targeting | signals[], manual_checks[] | | Tiering; ENG review | FW-S3, S23 |
| apollo | company_search{} | Apollo params | ENG step 1 | PA §1b |
| apollo | secondary_searches{segment_id: {...}} | Apollo params | ENG step 1, if accepted | v3 |
| apollo | signal_overlay{} | Apollo params | Tiering (1 credit/page if not free; needs a yes) | PA §1b |
| apollo | region_splits{label: [countries]} | | ENG step 1 split | PA §1 |
| apollo | people_search{} | Apollo params | ENG step 2 | PA §1b |
| apollo | param_checks{}, post_filters[] | | ENG review of steps 1 and 3 | PA §0 |
| people | categories_mode, priority_order[], max_per_company, fallback{}, never_contact[], email_rules{} | | ENG steps 3 and 5 | ENG defaults §1-3; v3 |
| exclusions | country_tiers{hard[], soft_applied[], soft_lifted[], extra[]} | | ENG step 1 (not_locations); brief | D6, D8 |
| exclusions | consent{}, companies{}, domain_lists[], contact_history{}, screening_note | | ENG steps 1, 5 | D7; ENG §4, §6 |
| segments | basis, units[], merge{}, campaign_per_segment | | ENG steps 5, 7 | v3; ENG §6 |
| messaging | pains[], proof{}, promo{}, claims_notes[], cta{}, sequence{}, sign_off, language | | ENG step 6 | v3 |
| run | list_name, real_run, campaign_name_pattern, credit_cap{} | | ENG steps 4, 7 | v3 |
| run | mailboxes{}, senders[], mailbox_gates[], per_mailbox_per_day, timing{}, blackouts[], waves{}, start{}, order, test_recipients_ref | | ENG step 8; start checks | v3; ENG §9b |
| scoring | weights override (optional) | | `icp.py tier` | design §7.1 |

Derived fields (written only by `icp.py`, never by hand): `apollo.*`, `meta.engine_overrides`, `meta.open_items`, `meta.completeness`.

## 2. JSON Schema (`schema/profile.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "icp-builder/profile.schema.json",
  "title": "ZepaPay ICP profile",
  "type": "object",
  "additionalProperties": false,
  "required": ["meta", "brand", "targeting", "apollo", "people", "exclusions", "segments", "messaging", "run"],
  "properties": {
    "$schema": { "type": "string" },
    "meta": { "$ref": "#/$defs/meta" },
    "brand": { "$ref": "#/$defs/brand" },
    "targeting": { "$ref": "#/$defs/targeting" },
    "apollo": { "$ref": "#/$defs/apollo" },
    "people": { "$ref": "#/$defs/people" },
    "exclusions": { "$ref": "#/$defs/exclusions" },
    "segments": { "$ref": "#/$defs/segments" },
    "messaging": { "$ref": "#/$defs/messaging" },
    "run": { "$ref": "#/$defs/run" },
    "scoring": { "$ref": "#/$defs/scoring" }
  },
  "$defs": {
    "date": { "type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$" },
    "slug": { "type": "string", "pattern": "^[a-z0-9]+$" },
    "regionLabel": { "enum": ["GLOBAL", "NA", "LATAM", "EU", "MEA", "SEA", "APAC_REST"] },
    "sizeRange": { "type": "string", "pattern": "^\\d+,\\d+$" },
    "stringList": { "type": "array", "items": { "type": "string" } },

    "meta": {
      "type": "object",
      "additionalProperties": false,
      "required": ["profile_id", "version", "status", "created", "updated", "pack", "engine_defaults_version", "evidence_level", "changelog", "source_answers"],
      "properties": {
        "profile_id": { "$ref": "#/$defs/slug" },
        "version": { "type": "integer", "minimum": 1 },
        "status": { "enum": ["draft", "approved"] },
        "mode_last_used": { "enum": ["quick", "advanced", "refine", "import", "edit"] },
        "created": { "$ref": "#/$defs/date" },
        "updated": { "$ref": "#/$defs/date" },
        "pack": { "type": "object", "required": ["id", "version"], "properties": { "id": { "type": "string" }, "version": { "type": "integer" } } },
        "engine_defaults_version": { "type": "integer" },
        "data_versions": { "type": "object", "additionalProperties": { "$ref": "#/$defs/date" } },
        "evidence_level": { "enum": ["hypothesis", "evidence"] },
        "success_metric": { "enum": ["positive_and_meetings", "meetings", "any_reply"] },
        "review_by": { "$ref": "#/$defs/date" },
        "engine_overrides": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["section", "rule", "default", "profile"],
            "properties": {
              "section": { "enum": ["PEOPLE", "SEGMENTS AND CAMPAIGNS", "EMAILS", "SENDING", "WHO TO TARGET"] },
              "rule": { "type": "string" },
              "default": { "type": "string" },
              "profile": { "type": "string" },
              "engine_note": { "type": "string" }
            }
          }
        },
        "open_items": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["id", "text", "owner"],
            "properties": {
              "id": { "type": "string" },
              "text": { "type": "string" },
              "owner": { "enum": ["engine_pre_run", "rep", "sales_lead", "counsel", "data_maintainer"] }
            }
          }
        },
        "completeness": {
          "type": "object",
          "properties": {
            "v3_bar": { "type": "string", "pattern": "^\\d+/32$" },
            "extras": { "type": "string", "pattern": "^\\d/2$" },
            "label": { "enum": ["v3-ready", "usable", "draft"] },
            "missing": { "$ref": "#/$defs/stringList" },
            "checked": { "$ref": "#/$defs/date" }
          }
        },
        "changelog": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/changelogEntry" } },
        "source_answers": { "type": "array", "items": { "$ref": "#/$defs/sourceAnswer" } }
      }
    },

    "changelogEntry": {
      "type": "object",
      "additionalProperties": false,
      "required": ["version", "date", "mode", "why", "changes"],
      "properties": {
        "version": { "type": "integer" },
        "date": { "$ref": "#/$defs/date" },
        "mode": { "enum": ["quick", "advanced", "refine", "import", "edit"] },
        "why": { "type": "string" },
        "changes": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["path", "to", "reason"],
            "properties": { "path": { "type": "string" }, "from": {}, "to": {}, "reason": { "type": "string" } }
          }
        },
        "held": { "$ref": "#/$defs/stringList" },
        "inputs": { "$ref": "#/$defs/stringList" },
        "review_by": { "$ref": "#/$defs/date" }
      }
    },

    "sourceAnswer": {
      "type": "object",
      "required": ["q", "choice"],
      "properties": {
        "q": { "type": "string" },
        "round": { "type": "integer" },
        "mode": { "type": "string" },
        "choice": { "type": "string" },
        "other_text": { "type": ["string", "null"] },
        "version": { "type": "integer" }
      }
    },

    "brand": {
      "type": "object",
      "additionalProperties": false,
      "required": ["name", "slug", "website", "what_it_does", "lead_feature", "outreach_type", "email_skill_status"],
      "properties": {
        "name": { "type": "string" },
        "slug": { "$ref": "#/$defs/slug" },
        "website": { "type": "string", "format": "uri" },
        "what_it_does": { "type": "string", "maxLength": 300 },
        "lead_feature": { "type": "string", "maxLength": 400 },
        "outreach_type": { "enum": ["partner", "merchant", "other"] },
        "email_skill_status": { "enum": ["active", "not_cold_email", "unknown"] }
      }
    },

    "targeting": {
      "type": "object",
      "additionalProperties": false,
      "required": ["primary", "secondary", "leave_outs", "size", "regions", "split_rule", "signals"],
      "properties": {
        "primary": {
          "type": "object",
          "required": ["label", "segments", "as_one_group"],
          "properties": {
            "label": { "type": "string" },
            "segments": { "type": "array", "minItems": 1, "items": { "type": "string" } },
            "as_one_group": { "type": "boolean" },
            "do_not_ask_to_pick": { "type": "boolean" }
          }
        },
        "secondary": {
          "type": "object",
          "required": ["status"],
          "properties": {
            "status": { "enum": ["proposed", "accepted", "none"] },
            "segments": { "$ref": "#/$defs/stringList" }
          }
        },
        "leave_outs": {
          "oneOf": [
            { "const": "none" },
            { "type": "array", "minItems": 1, "items": { "type": "string" } }
          ]
        },
        "facets": { "type": "object", "additionalProperties": { "type": "string" } },
        "size": {
          "type": "object",
          "required": ["label", "min", "max"],
          "properties": { "label": { "type": "string" }, "min": { "type": "integer" }, "max": { "type": "integer" } }
        },
        "regions": {
          "type": "object",
          "required": ["basis", "include"],
          "properties": {
            "basis": { "const": "hq" },
            "include": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/regionLabel" } },
            "note": { "type": "string" }
          }
        },
        "split_rule": {
          "type": "object",
          "required": ["when_companies_over", "by"],
          "properties": {
            "when_companies_over": { "type": "integer" },
            "by": { "enum": ["region", "buyer_type", "tighten"] },
            "labels": { "type": "array", "items": { "$ref": "#/$defs/regionLabel" } },
            "show_counts_before_people": { "type": "boolean" }
          }
        },
        "signals": {
          "oneOf": [
            { "const": "none" },
            { "type": "array", "minItems": 1, "maxItems": 3, "items": { "type": "string" } }
          ]
        },
        "no_signal_handling": { "enum": ["tier_b_send", "tier_a_first", "angle_only"] },
        "lookalike_seeds": { "type": "array", "maxItems": 5, "items": { "type": "string" } },
        "manual_checks": { "$ref": "#/$defs/stringList" }
      }
    },

    "apollo": {
      "type": "object",
      "additionalProperties": false,
      "required": ["company_search", "people_search", "region_splits", "param_checks", "post_filters"],
      "properties": {
        "company_search": { "$ref": "#/$defs/companySearch" },
        "secondary_searches": { "type": "object", "additionalProperties": { "$ref": "#/$defs/companySearch" } },
        "signal_overlay": { "type": "object" },
        "region_splits": { "type": "object", "additionalProperties": { "$ref": "#/$defs/stringList" } },
        "people_search": { "$ref": "#/$defs/peopleSearch" },
        "param_checks": {
          "type": "object",
          "additionalProperties": {
            "type": "object",
            "properties": { "result": { "enum": ["works", "ignored", "error", "not_run"] }, "date": { "$ref": "#/$defs/date" } }
          }
        },
        "post_filters": {
          "type": "array",
          "items": { "type": "object", "required": ["param", "instruction"], "properties": { "param": { "type": "string" }, "instruction": { "type": "string" } } }
        }
      }
    },

    "companySearch": {
      "type": "object",
      "additionalProperties": false,
      "required": ["q_organization_keyword_tags", "organization_num_employees_ranges", "organization_not_locations"],
      "properties": {
        "q_organization_keyword_tags": { "type": "array", "minItems": 3, "maxItems": 6, "items": { "type": "string" } },
        "q_not_organization_keyword_tags": { "type": "array", "maxItems": 150, "items": { "type": "string" } },
        "organization_num_employees_ranges": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/sizeRange" } },
        "organization_locations": { "$ref": "#/$defs/stringList" },
        "organization_not_locations": { "$ref": "#/$defs/stringList" },
        "currently_using_any_of_technology_uids": { "$ref": "#/$defs/stringList" },
        "organization_naics_codes": { "$ref": "#/$defs/stringList" },
        "not_organization_naics_codes": { "$ref": "#/$defs/stringList" },
        "lookalike_organization_ids": { "type": "array", "maxItems": 5, "items": { "type": "string" } },
        "q_organization_domains_list": { "type": "array", "maxItems": 1000, "items": { "type": "string" } }
      }
    },

    "peopleSearch": {
      "type": "object",
      "additionalProperties": false,
      "required": ["person_titles", "include_similar_titles", "person_seniorities"],
      "properties": {
        "person_titles": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "person_not_titles": { "$ref": "#/$defs/stringList" },
        "include_similar_titles": { "type": "boolean" },
        "person_seniorities": {
          "type": "array",
          "items": { "enum": ["owner", "founder", "c_suite", "partner", "vp", "head", "director", "manager", "senior", "entry", "intern"] }
        },
        "person_locations": { "$ref": "#/$defs/stringList" },
        "person_not_locations": { "$ref": "#/$defs/stringList" },
        "contact_email_status": { "type": "array", "items": { "enum": ["verified", "unverified", "likely to engage", "unavailable"] } },
        "not_organization_websites_list": { "$ref": "#/$defs/stringList" },
        "organization_num_employees_ranges": { "type": "array", "items": { "$ref": "#/$defs/sizeRange" } },
        "organization_ids": { "const": "$from_step_1" },
        "q_organization_keyword_tags": { "$ref": "#/$defs/stringList" }
      }
    },

    "tier": {
      "type": "object",
      "required": ["rank", "label", "titles"],
      "properties": {
        "rank": { "type": "integer", "minimum": 1 },
        "label": { "type": "string" },
        "titles": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "seniorities": { "$ref": "#/$defs/stringList" }
      }
    },

    "people": {
      "type": "object",
      "additionalProperties": false,
      "required": ["ladder", "categories_mode", "priority_order", "max_per_company", "fallback", "never_contact", "email_rules"],
      "properties": {
        "ladder": { "type": "string" },
        "categories_mode": { "enum": ["engine_default", "order_change", "extend", "replace"] },
        "priority_order": { "type": "array", "minItems": 3, "items": { "$ref": "#/$defs/tier" } },
        "max_per_company": { "type": "integer", "minimum": 1, "maximum": 3 },
        "fallback": {
          "oneOf": [
            { "const": "none" },
            {
              "type": "object",
              "required": ["when", "take", "up_to"],
              "properties": {
                "when": { "const": "no_priority_match" },
                "when_company_employees_below": { "type": ["integer", "null"] },
                "take": { "type": "array", "items": { "type": "string" } },
                "up_to": { "type": "integer", "minimum": 1, "maximum": 3 }
              }
            }
          ]
        },
        "never_contact": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "email_rules": {
          "type": "object",
          "required": ["verified_only", "hold_catch_all"],
          "properties": {
            "verified_only": { "const": true },
            "hold_catch_all": { "type": "boolean" },
            "warn_verification_older_than_days": { "type": "integer" }
          }
        }
      }
    },

    "exclusions": {
      "type": "object",
      "additionalProperties": false,
      "required": ["country_tiers", "consent", "companies", "contact_history"],
      "properties": {
        "country_tiers": {
          "type": "object",
          "required": ["data_as_of", "hard", "soft_applied", "soft_lifted"],
          "properties": {
            "data_as_of": { "$ref": "#/$defs/date" },
            "hard": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/tierEntry" } },
            "soft_applied": { "type": "array", "items": { "$ref": "#/$defs/tierEntry" } },
            "soft_lifted": {
              "type": "array",
              "items": {
                "type": "object",
                "required": ["entry_id", "countries", "reason", "date", "scope"],
                "properties": {
                  "entry_id": { "type": "string" },
                  "countries": { "$ref": "#/$defs/stringList" },
                  "reason": { "type": "string", "minLength": 5 },
                  "date": { "$ref": "#/$defs/date" },
                  "scope": { "enum": ["profile", "next_run"] }
                }
              }
            },
            "extra": {
              "type": "array",
              "items": { "type": "object", "required": ["countries", "reason"], "properties": { "countries": { "$ref": "#/$defs/stringList" }, "reason": { "type": "string" } } }
            }
          }
        },
        "consent": {
          "type": "object",
          "required": ["rules", "li_note"],
          "properties": {
            "rules": {
              "type": "object",
              "additionalProperties": {
                "type": "object",
                "required": ["status", "line"],
                "properties": {
                  "status": { "enum": ["soft_excluded", "lifted", "open", "open_limited_companies", "allowed_li_note", "excluded"] },
                  "line": { "type": "string" },
                  "counsel_flag_over_leads": { "type": "integer" }
                }
              }
            },
            "li_note": { "type": "string" }
          }
        },
        "companies": {
          "type": "object",
          "required": ["decision"],
          "properties": {
            "decision": { "enum": ["none", "list"] },
            "categories": { "$ref": "#/$defs/stringList" },
            "domains": { "$ref": "#/$defs/stringList" },
            "names": { "$ref": "#/$defs/stringList" }
          }
        },
        "domain_lists": {
          "type": "array",
          "items": { "type": "object", "required": ["id", "source", "status"], "properties": { "id": { "type": "string" }, "source": { "type": "string" }, "status": { "enum": ["imported", "to_import"] } } }
        },
        "contact_history": {
          "type": "object",
          "required": ["skip", "one_brand_per_company"],
          "properties": {
            "skip": { "type": "array", "items": { "enum": ["bounced", "replied", "unsubscribed"] } },
            "one_brand_per_company": { "const": true },
            "brand_lock_days": { "type": "integer" }
          }
        },
        "screening_note": { "type": "string" }
      }
    },

    "tierEntry": {
      "type": "object",
      "required": ["id", "countries", "status"],
      "properties": {
        "id": { "type": "string" },
        "countries": { "$ref": "#/$defs/stringList" },
        "status": { "enum": ["verified", "to_verify"] },
        "basis": { "type": "string" },
        "review_by": { "$ref": "#/$defs/date" }
      }
    },

    "segments": {
      "type": "object",
      "additionalProperties": false,
      "required": ["basis", "units", "merge"],
      "properties": {
        "basis": { "enum": ["region", "buyer_type", "role"] },
        "units": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "merge": {
          "type": "object",
          "required": ["min_leads", "into"],
          "properties": {
            "min_leads": { "type": "integer" },
            "into": { "enum": ["nearest_timezone", "closest_type", "engine_default"] },
            "tell_rep": { "type": "boolean" }
          }
        },
        "campaign_per_segment": { "type": "boolean" }
      }
    },

    "messaging": {
      "type": "object",
      "additionalProperties": false,
      "required": ["pains", "proof", "promo", "claims_notes", "cta", "sequence", "sign_off", "language"],
      "properties": {
        "pains": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["segment", "text", "source"],
            "properties": { "segment": { "type": "string" }, "text": { "type": "string" }, "source": { "type": "string" }, "precheck": { "enum": ["pass", "needs_review"] } }
          }
        },
        "proof": {
          "type": "object",
          "required": ["policy", "if_none"],
          "properties": {
            "policy": { "enum": ["sourced_only", "named_with_source", "lookalike_source"] },
            "items": {
              "type": "array",
              "items": { "type": "object", "required": ["text", "url"], "properties": { "text": { "type": "string" }, "url": { "type": "string" } } }
            },
            "lookalike_source": {
              "type": "object",
              "properties": { "url": { "type": "string" }, "use": { "type": "string" } }
            },
            "if_none": { "const": "write_without_proof" }
          }
        },
        "promo": {
          "type": "object",
          "required": ["status"],
          "properties": {
            "status": { "enum": ["none", "active", "needs_approved_line"] },
            "text": { "type": "string" },
            "precheck": { "enum": ["pass", "needs_review"] },
            "note": { "type": "string" }
          }
        },
        "claims_notes": { "$ref": "#/$defs/stringList" },
        "cta": {
          "type": "object",
          "required": ["type"],
          "properties": {
            "type": { "enum": ["reply", "call", "demo", "form"] },
            "url": { "type": "string" },
            "in_emails": { "type": "array", "items": { "type": "integer" } },
            "must_be_live": { "type": "boolean" },
            "status_at_save": { "enum": ["live", "not_reachable", "in_development", "n/a"] },
            "email_skill_note": { "type": "string" }
          }
        },
        "sequence": {
          "type": "object",
          "required": ["emails", "delays_days", "angles", "email_plan"],
          "properties": {
            "emails": { "type": "integer", "minimum": 1, "maximum": 4 },
            "delays_days": { "type": "array", "items": { "type": "integer", "minimum": 0 } },
            "angles": { "enum": ["email_skill", "feature_pain_proof", "custom"] },
            "email_plan": {
              "type": "array",
              "items": {
                "type": "object",
                "required": ["n", "angle"],
                "properties": { "n": { "type": "integer" }, "angle": { "type": "string" }, "thread": { "type": "boolean" } }
              }
            }
          }
        },
        "sign_off": { "const": "%signature%" },
        "language": { "type": "string" }
      }
    },

    "run": {
      "type": "object",
      "additionalProperties": false,
      "required": ["list_name", "real_run", "campaign_name_pattern", "credit_cap", "mailboxes", "senders", "per_mailbox_per_day", "timing", "blackouts", "waves", "start", "order"],
      "properties": {
        "list_name": { "type": "string" },
        "real_run": { "type": "boolean" },
        "campaign_name_pattern": { "type": "string" },
        "credit_cap": {
          "type": "object",
          "additionalProperties": false,
          "required": ["total", "above_cap"],
          "properties": {
            "total": { "type": "integer", "minimum": 1 },
            "above_cap": { "enum": ["split_by_region_and_ask_each", "split_by_type_and_ask_each", "stop_and_ask"] }
          }
        },
        "mailboxes": {
          "type": "object",
          "required": ["domain", "source"],
          "properties": {
            "domain": { "type": "string" },
            "only_this_domain": { "type": "boolean" },
            "source": { "enum": ["smartlead_at_step_8", "local_json"] },
            "confirm_in_smartlead": { "type": "boolean" },
            "check_signature_name_title": { "type": "boolean" },
            "shared_across_campaigns": { "type": "boolean" }
          }
        },
        "senders": {
          "oneOf": [
            { "const": "from_mailbox_signatures" },
            {
              "type": "array",
              "items": { "type": "object", "required": ["ref", "title"], "properties": { "ref": { "type": "string" }, "title": { "type": "string" } } }
            }
          ]
        },
        "mailbox_gates": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["ref", "not_before"],
            "properties": { "ref": { "type": "string" }, "not_before": { "$ref": "#/$defs/date" }, "still_needs_ready_check": { "const": true } }
          }
        },
        "per_mailbox_per_day": { "type": "integer", "maximum": 25 },
        "timing": {
          "type": "object",
          "required": ["window", "days", "timezone", "mixed_region_timezone"],
          "properties": {
            "window": { "type": "string", "pattern": "^\\d{2}:\\d{2}-\\d{2}:\\d{2}$" },
            "days": { "type": "array", "items": { "enum": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] } },
            "timezone": { "type": "string" },
            "mixed_region_timezone": { "type": "string" },
            "confirm_timezones_with_rep": { "type": "boolean" }
          }
        },
        "blackouts": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["from", "to", "reason"],
            "properties": { "from": { "$ref": "#/$defs/date" }, "to": { "$ref": "#/$defs/date" }, "reason": { "type": "string" }, "regions": { "$ref": "#/$defs/stringList" } }
          }
        },
        "waves": {
          "type": "object",
          "required": ["enabled"],
          "properties": {
            "enabled": { "type": "boolean" },
            "blackout_index": { "type": "integer" },
            "wave_a": { "type": "object" },
            "wave_b": { "type": "object" },
            "capacity_rule": { "type": "string" },
            "show_count_and_calendar_before_load": { "type": "boolean" }
          }
        },
        "start": {
          "type": "object",
          "additionalProperties": false,
          "required": ["when", "preconditions", "never_start_without_rep"],
          "properties": {
            "when": { "enum": ["asap_after_checks", "date_after_checks", "hold"] },
            "date": { "$ref": "#/$defs/date" },
            "preconditions": {
              "type": "array",
              "items": {
                "type": "object",
                "required": ["check"],
                "properties": {
                  "check": { "enum": ["mailboxes_ready", "url_live", "date_reached"] },
                  "url": { "type": "string" },
                  "needs_working_form": { "type": "boolean" }
                }
              }
            },
            "never_start_without_rep": { "const": true }
          }
        },
        "order": { "type": "string" },
        "test_recipients_ref": { "type": "string" }
      }
    },

    "scoring": {
      "type": "object",
      "properties": {
        "weights": { "type": "object", "additionalProperties": { "type": "integer" } },
        "tier_c_max_share": { "type": "number", "maximum": 0.5 }
      }
    }
  }
}
```

Fixed-rule guards that the schema enforces directly: `people.email_rules.verified_only: const true`,
`messaging.sign_off: const "%signature%"`, `run.start.never_start_without_rep:
const true`, `run.credit_cap` has no pre-approval field and `additionalProperties:
false`, `per_mailbox_per_day ≤ 25`, and `exclusions.contact_history.one_brand_per_company: const true`.
`icp.py validate` adds the checks that a schema cannot express (design §10).

## 3. Full example: RampMatch v3 re-expressed (`examples/rampmatch/profile.json`)

Differences from the v3 brief, all coming from the user's binding decisions: the soft tier
now also excludes Myanmar, the FATF grey list (to verify), Zaporizhzhia and Kherson (to verify) and
Canada (CASL), because D6-D8 make these default exclusions. Pains come
from the payments pack (quick default). Personal names and addresses
move to `local.json` (decision 20). Everything else is v3 word for word.

```json
{
  "$schema": "../../skills/icp-builder/schema/profile.schema.json",
  "meta": {
    "profile_id": "rampmatch",
    "version": 3,
    "status": "approved",
    "mode_last_used": "import",
    "created": "2026-12-10",
    "updated": "2026-12-10",
    "pack": { "id": "payments", "version": 1 },
    "engine_defaults_version": 8,
    "data_versions": { "exclusions": "2026-12-10", "regions": "2026-12-10", "consent": "2026-12-10" },
    "evidence_level": "hypothesis",
    "success_metric": "positive_and_meetings",
    "review_by": "2027-01-22",
    "engine_overrides": [
      { "section": "PEOPLE", "rule": "defaults.md §1 Category 1", "default": "C-suite, finance, payments, partnerships, product heads and managers", "profile": "Partnerships, business development, sales, growth and marketing roles (replaces the categories)", "engine_note": "Titles leads.py does not recognise are moved by hand (find-people.md §3)" },
      { "section": "PEOPLE", "rule": "defaults.md §1 never contacted", "default": "marketing, sales, business development, affiliates, HR, legal, compliance, design, support, junior", "profile": "HR, legal, compliance, design, support, junior" },
      { "section": "PEOPLE", "rule": "defaults.md §2 order", "default": "finance and payments heads first", "profile": "Partnerships, BD, sales, growth, marketing heads, then managers" },
      { "section": "SEGMENTS AND CAMPAIGNS", "rule": "defaults.md §6 one campaign per role segment", "default": "finance, leadership, tech", "profile": "one campaign per region" },
      { "section": "SEGMENTS AND CAMPAIGNS", "rule": "defaults.md §7 TEST in campaign names", "default": "<List> | TEST | <Brand> | <Segment>", "profile": "real run: RampMatch PSP Partners | RampMatch | <Region>" },
      { "section": "EMAILS", "rule": "defaults.md §6 3 emails, day 0, +2, +3", "default": "3 emails", "profile": "2 emails; holiday waves around 2026-12-24 to 2027-01-03" }
    ],
    "open_items": [
      { "id": "hce_brand_unknown", "text": "RampMatch is not one of the brands the highrisk-cold-email skill knows. The pre-run check must confirm it will write for RampMatch.", "owner": "engine_pre_run" },
      { "id": "cta_in_development", "text": "https://rampmatch.com/partners was in development at save time. No start is offered until it is live with a working form.", "owner": "engine_pre_run" },
      { "id": "hce_no_link_email_1", "text": "The email skill keeps links out of email 1; the rep asked for the form in both emails. The email skill decides email 1's wording.", "owner": "engine_pre_run" },
      { "id": "hce_two_contacts", "text": "The email skill's router says at most 2 contacts per company per sequence; this profile keeps 3, as the brief asks.", "owner": "sales_lead" },
      { "id": "fatf_to_verify", "text": "FATF grey list, Myanmar and the other occupied regions of Ukraine are excluded but marked to verify (review by 2027-02-28).", "owner": "data_maintainer" },
      { "id": "local_mailboxes", "text": "Fill in the Partnerships Leads' mailbox addresses in local.json.", "owner": "rep" },
      { "id": "consent_counsel", "text": "EU, MEA, SEA, APAC and LATAM splits over 500 leads need counsel review before sending.", "owner": "counsel" }
    ],
    "completeness": { "v3_bar": "32/32", "extras": "2/2", "label": "v3-ready", "missing": [], "checked": "2026-12-10" },
    "changelog": [
      { "version": 1, "date": "2026-12-10", "mode": "import", "why": "Imported from the reps' RampMatch brief v1.", "changes": [ { "path": "*", "to": "brief v1", "reason": "first profile" } ], "inputs": ["RampMatch brief v1"] },
      { "version": 3, "date": "2026-12-10", "mode": "import", "why": "Imported from the reps' RampMatch brief v3; v2 is not on file. New team defaults applied: soft tier, consent, pack pains.", "changes": [
        { "path": "people.priority_order", "from": "sorted by hierarchy", "to": "6 ranked tiers", "reason": "brief v3" },
        { "path": "targeting.leave_outs", "from": "none", "to": "psp_directories, consultants_brokers, banks, card_schemes", "reason": "brief v3" },
        { "path": "exclusions.country_tiers", "from": "sanctioned countries", "to": "hard + soft tiers named", "reason": "brief v3 + D6-D8" },
        { "path": "segments.basis", "from": "none", "to": "region", "reason": "brief v3" }
      ], "held": [], "inputs": ["RampMatch brief v3"], "review_by": "2027-01-22" }
    ],
    "source_answers": [
      { "q": "q.offer", "choice": "from_brief", "version": 3 },
      { "q": "q.buyers", "choice": "from_brief", "version": 3 },
      { "q": "q.size", "choice": "from_brief", "version": 3 },
      { "q": "q.regions", "choice": "from_brief", "version": 3 },
      { "q": "q.roles", "choice": "from_brief", "version": 3 },
      { "q": "q.emails", "choice": "from_brief", "version": 3 },
      { "q": "q.defaults", "choice": "Use all defaults (Recommended)", "version": 3 }
    ]
  },

  "brand": {
    "name": "RampMatch",
    "slug": "rampmatch",
    "website": "https://rampmatch.com/",
    "what_it_does": "A directory for payment processors that connects merchants to PSPs.",
    "lead_feature": "Create and set up an account for your payment brand and get connected to merchants looking for payment options in ecommerce, marketing, iGaming, nutra and other sectors. RampMatch is for both high-risk and non-high-risk PSPs.",
    "outreach_type": "partner",
    "email_skill_status": "unknown"
  },

  "targeting": {
    "primary": {
      "label": "Payment processors, payment facilitators and payment aggregators, crypto and fiat",
      "segments": ["psp_processor", "payfac_aggregator"],
      "as_one_group": true,
      "do_not_ask_to_pick": true
    },
    "secondary": {
      "status": "proposed",
      "segments": ["payment_gateway", "orchestration", "iso_acquirer", "highrisk_merchant_accounts", "crypto_gateway", "onoff_ramp", "apm_openbanking", "emi_pi_baas"]
    },
    "leave_outs": ["psp_directories", "consultants_brokers", "banks", "card_schemes"],
    "facets": { "rails": "both", "high_risk": "include" },
    "size": { "label": "10 to 1,000 employees", "min": 10, "max": 1000 },
    "regions": { "basis": "hq", "include": ["GLOBAL"], "note": "Apollo has no registration country; tell the rep if a better field is found." },
    "split_rule": { "when_companies_over": 500, "by": "region", "labels": ["LATAM", "NA", "EU", "MEA", "SEA", "APAC_REST"], "show_counts_before_people": true },
    "signals": "none",
    "manual_checks": []
  },

  "apollo": {
    "company_search": {
      "q_organization_keyword_tags": ["payment processing", "payment service provider", "payment facilitator", "payment aggregator", "merchant services", "crypto payment processing"],
      "q_not_organization_keyword_tags": ["payment directory", "psp comparison", "payment provider reviews", "comparison website", "payments consultancy", "payment consultant", "merchant account broker", "commercial bank", "retail bank", "banking group", "card network", "card scheme"],
      "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"],
      "organization_locations": [],
      "organization_not_locations": ["Cuba", "Iran", "North Korea", "Crimea", "Donetsk", "Luhansk", "Russia", "Belarus", "Syria", "Zaporizhzhia", "Kherson", "Myanmar", "Angola", "Bolivia", "Bosnia and Herzegovina", "Cameroon", "Haiti", "Iraq", "Kenya", "Kuwait", "Laos", "Lebanon", "Nepal", "Papua New Guinea", "South Sudan", "Venezuela", "Vietnam", "British Virgin Islands", "Yemen", "Canada"]
    },
    "secondary_searches": {
      "payment_gateway": { "q_organization_keyword_tags": ["payment gateway", "online payments", "payment api"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "orchestration": { "q_organization_keyword_tags": ["payment orchestration", "orchestration platform", "payment routing"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "iso_acquirer": { "q_organization_keyword_tags": ["independent sales organization", "merchant acquiring", "merchant acquirer", "merchant accounts"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "highrisk_merchant_accounts": { "q_organization_keyword_tags": ["high risk merchant account", "high risk payments", "high risk payment processing"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "crypto_gateway": { "q_organization_keyword_tags": ["crypto payment gateway", "crypto payments", "cryptocurrency payments"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "onoff_ramp": { "q_organization_keyword_tags": ["fiat to crypto", "crypto on-ramp", "crypto off-ramp"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "apm_openbanking": { "q_organization_keyword_tags": ["open banking", "account to account payments", "alternative payment methods"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] },
      "emi_pi_baas": { "q_organization_keyword_tags": ["electronic money institution", "payment institution", "banking as a service"], "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"], "organization_not_locations": ["(same as company_search)"] }
    },
    "signal_overlay": {},
    "region_splits": {
      "NA": ["United States", "Bermuda"],
      "LATAM": ["Mexico", "Guatemala", "Belize", "Honduras", "El Salvador", "Nicaragua", "Costa Rica", "Panama", "Dominican Republic", "Jamaica", "Puerto Rico", "Trinidad and Tobago", "Bahamas", "Barbados", "Cayman Islands", "Turks and Caicos Islands", "Anguilla", "Antigua and Barbuda", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Grenada", "Dominica", "Curaçao", "Aruba", "Sint Maarten", "Colombia", "Ecuador", "Peru", "Brazil", "Paraguay", "Uruguay", "Argentina", "Chile", "Guyana", "Suriname"],
      "EU": ["Albania", "Andorra", "Armenia", "Austria", "Azerbaijan", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Georgia", "Germany", "Gibraltar", "Greece", "Guernsey", "Hungary", "Iceland", "Ireland", "Isle of Man", "Italy", "Jersey", "Kosovo", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg", "Malta", "Moldova", "Monaco", "Montenegro", "Netherlands", "North Macedonia", "Norway", "Poland", "Portugal", "Romania", "San Marino", "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland", "Ukraine", "United Kingdom"],
      "MEA": ["United Arab Emirates", "Saudi Arabia", "Qatar", "Bahrain", "Oman", "Israel", "Jordan", "Turkey", "Palestine", "Egypt", "Libya", "Tunisia", "Algeria", "Morocco", "Sudan", "Ethiopia", "Eritrea", "Djibouti", "Somalia", "Uganda", "Tanzania", "Rwanda", "Burundi", "Democratic Republic of the Congo", "Republic of the Congo", "Gabon", "Nigeria", "Ghana", "Côte d'Ivoire", "Senegal", "Mali", "Burkina Faso", "Niger", "Chad", "Central African Republic", "Benin", "Togo", "Guinea", "Guinea-Bissau", "Sierra Leone", "Liberia", "Gambia", "Mauritania", "Cape Verde", "Equatorial Guinea", "São Tomé and Príncipe", "Zambia", "Zimbabwe", "Malawi", "Mozambique", "Botswana", "Namibia", "South Africa", "Lesotho", "Eswatini", "Madagascar", "Mauritius", "Seychelles", "Comoros"],
      "SEA": ["Singapore", "Malaysia", "Indonesia", "Thailand", "Philippines", "Cambodia", "Brunei", "Timor-Leste"],
      "APAC_REST": ["China", "Hong Kong", "Macau", "Taiwan", "Japan", "South Korea", "Mongolia", "India", "Pakistan", "Bangladesh", "Sri Lanka", "Bhutan", "Maldives", "Afghanistan", "Australia", "New Zealand", "Fiji", "Solomon Islands", "Vanuatu", "Samoa", "Tonga", "Kazakhstan", "Uzbekistan", "Kyrgyzstan", "Tajikistan", "Turkmenistan"]
    },
    "people_search": {
      "person_titles": ["Head of Partnerships", "VP Partnerships", "Director of Partnerships", "Partnerships Director", "Head of Business Development", "VP Business Development", "Director of Business Development", "Head of Sales", "VP Sales", "Director of Sales", "Sales Director", "Chief Revenue Officer", "Head of Growth", "VP Growth", "Director of Growth", "Head of Marketing", "VP Marketing", "Director of Marketing", "Marketing Director", "Chief Marketing Officer", "Partnerships Manager", "Business Development Manager", "Marketing Manager", "Founder", "Co-Founder", "CEO"],
      "person_not_titles": ["HR", "Human Resources", "Recruiter", "Talent Acquisition", "Legal", "General Counsel", "Compliance", "Designer", "Customer Support", "Support", "Intern", "Assistant", "Analyst"],
      "include_similar_titles": true,
      "person_seniorities": ["founder", "owner", "c_suite", "vp", "head", "director", "manager"],
      "person_not_locations": ["Cuba", "Iran", "North Korea", "Crimea", "Donetsk", "Luhansk", "Russia", "Belarus", "Syria", "Zaporizhzhia", "Kherson", "Myanmar", "Angola", "Bolivia", "Bosnia and Herzegovina", "Cameroon", "Haiti", "Iraq", "Kenya", "Kuwait", "Laos", "Lebanon", "Nepal", "Papua New Guinea", "South Sudan", "Venezuela", "Vietnam", "British Virgin Islands", "Yemen", "Canada"],
      "contact_email_status": ["verified"],
      "not_organization_websites_list": ["rampmatch.com"],
      "organization_num_employees_ranges": ["10,49", "50,200", "201,500", "501,1000"],
      "organization_ids": "$from_step_1"
    },
    "param_checks": {
      "q_not_organization_keyword_tags": { "result": "not_run" },
      "person_not_titles": { "result": "not_run" },
      "person_seniorities": { "result": "not_run" },
      "person_not_locations": { "result": "not_run" },
      "contact_email_status": { "result": "not_run" },
      "not_organization_websites_list": { "result": "not_run" }
    },
    "post_filters": [
      { "param": "q_not_organization_keyword_tags", "instruction": "Until the self-test passes, also drop companies whose name or description matches a leave-out phrase when you review the step 1 list." },
      { "param": "organization_not_locations", "instruction": "Crimea, Donetsk, Luhansk, Zaporizhzhia and Kherson may not match as Apollo locations: drop Ukrainian companies whose HQ city is in those regions at review." }
    ]
  },

  "people": {
    "ladder": "partner_growth",
    "categories_mode": "replace",
    "priority_order": [
      { "rank": 1, "label": "Head, VP or Director of Partnerships", "titles": ["Head of Partnerships", "VP Partnerships", "Director of Partnerships", "Partnerships Director"], "seniorities": ["head", "vp", "director"] },
      { "rank": 2, "label": "Head, VP or Director of Business Development", "titles": ["Head of Business Development", "VP Business Development", "Director of Business Development"], "seniorities": ["head", "vp", "director"] },
      { "rank": 3, "label": "Head, VP or Director of Sales, or CRO", "titles": ["Head of Sales", "VP Sales", "Director of Sales", "Sales Director", "Chief Revenue Officer"], "seniorities": ["head", "vp", "director", "c_suite"] },
      { "rank": 4, "label": "Head, VP or Director of Growth", "titles": ["Head of Growth", "VP Growth", "Director of Growth"], "seniorities": ["head", "vp", "director"] },
      { "rank": 5, "label": "Head, VP or Director of Marketing, or CMO", "titles": ["Head of Marketing", "VP Marketing", "Director of Marketing", "Marketing Director", "Chief Marketing Officer"], "seniorities": ["head", "vp", "director", "c_suite"] },
      { "rank": 6, "label": "Managers in those areas: partnerships, BD, then marketing", "titles": ["Partnerships Manager", "Business Development Manager", "Marketing Manager"], "seniorities": ["manager"] }
    ],
    "max_per_company": 3,
    "fallback": { "when": "no_priority_match", "when_company_employees_below": 50, "take": ["Founder", "Co-Founder", "CEO"], "up_to": 1 },
    "never_contact": ["HR", "legal", "compliance", "design", "support", "junior roles (analyst, assistant, intern)"],
    "email_rules": { "verified_only": true, "hold_catch_all": true, "warn_verification_older_than_days": 180 }
  },

  "exclusions": {
    "country_tiers": {
      "data_as_of": "2026-12-10",
      "hard": [
        { "id": "ofac_comprehensive", "countries": ["Cuba", "Iran", "North Korea"], "status": "verified", "basis": "OFAC FAQ 10", "review_by": "2027-03-01" },
        { "id": "ukraine_ofac_regions", "countries": ["Crimea", "Donetsk", "Luhansk"], "status": "verified", "basis": "OFAC FAQ 10", "review_by": "2027-03-01" }
      ],
      "soft_applied": [
        { "id": "russia_belarus", "countries": ["Russia", "Belarus"], "status": "verified", "basis": "EU 20th package 2026-04-23; US programmes", "review_by": "2027-03-01" },
        { "id": "syria", "countries": ["Syria"], "status": "verified", "basis": "FATF grey list; residual US designations", "review_by": "2027-02-28" },
        { "id": "ukraine_other_occupied", "countries": ["Zaporizhzhia", "Kherson"], "status": "to_verify", "basis": "EU Regulation 2022/263 (not read)", "review_by": "2027-03-01" },
        { "id": "fatf_call_for_action_myanmar", "countries": ["Myanmar"], "status": "to_verify", "basis": "FATF 2026-10-30 (secondary)", "review_by": "2027-02-28" },
        { "id": "fatf_grey_2026_10", "countries": ["Angola", "Bolivia", "Bosnia and Herzegovina", "Cameroon", "Haiti", "Iraq", "Kenya", "Kuwait", "Laos", "Lebanon", "Nepal", "Papua New Guinea", "South Sudan", "Venezuela", "Vietnam", "British Virgin Islands", "Yemen"], "status": "to_verify", "basis": "FATF 2026-10-30 (secondary only)", "review_by": "2027-02-28" },
        { "id": "consent_canada", "countries": ["Canada"], "status": "verified", "basis": "CASL (D7)", "review_by": "2027-06-01" }
      ],
      "soft_lifted": [],
      "extra": []
    },
    "consent": {
      "rules": {
        "CA": { "status": "soft_excluded", "line": "Canada excluded (CASL) unless lifted with a reason." },
        "US": { "status": "open", "line": "US: brand postal address in the mailbox signature; working opt-out (CAN-SPAM)." },
        "GB": { "status": "open_limited_companies", "line": "UK: limited companies only. Skip sole traders, partnerships and free-mail addresses (PECR)." },
        "EU_EEA": { "status": "allowed_li_note", "line": "EU: legitimate interest logged. Counsel review before sending to more than 500 leads in this region in one run.", "counsel_flag_over_leads": 500 },
        "LATAM": { "status": "allowed_li_note", "line": "LATAM: legitimate interest logged; local rules not researched. Counsel review above 500 leads.", "counsel_flag_over_leads": 500 },
        "MEA": { "status": "allowed_li_note", "line": "MEA: legitimate interest logged; local rules not researched. Counsel review above 500 leads.", "counsel_flag_over_leads": 500 },
        "SEA": { "status": "allowed_li_note", "line": "SEA: legitimate interest logged; local rules not researched. Counsel review above 500 leads.", "counsel_flag_over_leads": 500 },
        "APAC_REST": { "status": "allowed_li_note", "line": "Rest of APAC: legitimate interest logged; local rules not researched. Counsel review above 500 leads.", "counsel_flag_over_leads": 500 }
      },
      "li_note": "Purpose: offer a free listing on a PSP directory to payment processors, payfacs and aggregators. Necessity: the contacts hold partnership, BD, sales, growth or marketing roles that decide on channels like this. Balance: business addresses only, role-relevant message, sender identified, opt-out in every email, objections suppressed at once."
    },
    "companies": { "decision": "none", "domains": ["rampmatch.com"] },
    "domain_lists": [ { "id": "mica_noncompliant", "source": "ESMA interim MiCA register, non-compliant entities CSV", "status": "to_import" } ],
    "contact_history": { "skip": ["bounced", "replied", "unsubscribed"], "one_brand_per_company": true, "brand_lock_days": 90 },
    "screening_note": "Sanctions screening of listed persons and companies is done by the brand's compliance before onboarding; this run does not screen."
  },

  "segments": {
    "basis": "region",
    "units": ["LATAM", "NA", "EU", "MEA", "SEA", "APAC_REST"],
    "merge": { "min_leads": 20, "into": "nearest_timezone", "tell_rep": true },
    "campaign_per_segment": true
  },

  "messaging": {
    "pains": [
      { "segment": "psp_processor", "text": "Each new merchant vertical needs its own sales effort and acquiring set-up.", "source": "pack:payments/psp_processor/p1", "precheck": "pass" },
      { "segment": "payfac_aggregator", "text": "Sub-merchant growth depends on a steady flow of new merchants.", "source": "pack:payments/payfac_aggregator/p1", "precheck": "pass" }
    ],
    "proof": {
      "policy": "lookalike_source",
      "items": [],
      "lookalike_source": { "url": "https://nominal.top/en/catalog/psp", "use": "Lookalikes of companies listed there, plus facts sourced from rampmatch.com. No names in emails." },
      "if_none": "write_without_proof"
    },
    "promo": { "status": "active", "text": "Set up an account and list your payment brand for free.", "precheck": "pass", "note": "No figure or percent sign. The email skill has the final word." },
    "claims_notes": [
      "This is partner outreach to payment companies, not merchant outreach.",
      "The claims rules still apply: no promise of merchant volume, leads or approvals."
    ],
    "cta": {
      "type": "form",
      "url": "https://rampmatch.com/partners",
      "in_emails": [1, 2],
      "must_be_live": true,
      "status_at_save": "in_development",
      "email_skill_note": "highrisk-cold-email keeps links out of email 1; it decides how email 1 points to the form."
    },
    "sequence": {
      "emails": 2,
      "delays_days": [0, 4],
      "angles": "custom",
      "email_plan": [
        { "n": 1, "angle": "Lead with the feature and the free listing" },
        { "n": 2, "angle": "A different angle", "thread": true }
      ]
    },
    "sign_off": "%signature%",
    "language": "English"
  },

  "run": {
    "list_name": "RampMatch PSP Partners",
    "real_run": true,
    "campaign_name_pattern": "{list_name} | {brand} | {segment}",
    "credit_cap": { "total": 500, "above_cap": "split_by_region_and_ask_each" },
    "mailboxes": { "domain": "rampmatch.com", "only_this_domain": true, "source": "local_json", "confirm_in_smartlead": true, "check_signature_name_title": true, "shared_across_campaigns": true },
    "senders": [
      { "ref": "sender_1", "title": "Head of Partnerships" },
      { "ref": "sender_2", "title": "Partnerships Lead" },
      { "ref": "sender_3", "title": "Partnerships Lead" },
      { "ref": "sender_4", "title": "Partnerships Lead" }
    ],
    "mailbox_gates": [ { "ref": "sender_1", "not_before": "2026-12-17", "still_needs_ready_check": true } ],
    "per_mailbox_per_day": 25,
    "timing": { "window": "09:00-21:00", "days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "timezone": "segment_region", "mixed_region_timezone": "UTC+01:00", "confirm_timezones_with_rep": true },
    "blackouts": [ { "from": "2026-12-24", "to": "2027-01-03", "reason": "year-end holidays" } ],
    "waves": {
      "enabled": true,
      "blackout_index": 0,
      "wave_a": { "email_1_before": "2026-12-24", "later_emails_not_before": "2027-01-04", "delay_from_real_start": true },
      "wave_b": { "email_1_from": "2027-01-04", "delays_days": [0, 4], "separate_campaigns": true, "name_suffix": " | Wave B" },
      "capacity_rule": "ready mailboxes x 25 x weekdays before 2026-12-24",
      "show_count_and_calendar_before_load": true
    },
    "start": {
      "when": "asap_after_checks",
      "preconditions": [
        { "check": "mailboxes_ready" },
        { "check": "url_live", "url": "https://rampmatch.com/partners", "needs_working_form": true }
      ],
      "never_start_without_rep": true
    },
    "order": "none",
    "test_recipients_ref": "local.json#/test_recipients"
  }
}
```

Notes on the example:
- `secondary_searches[*].organization_not_locations` is shown as `"(same as company_search)"` here only to save space. `build-apollo` writes the full list into each one.
- `wave_b.name_suffix` is a design decision (v3 says "as separate campaigns" without a name); the brief shows it so the rep can change it.
- `review_by` 2027-01-22 = J2 option A: the last scheduled email (Wave B email 2 on 2027-01-08) + 14 days for replies. One rule everywhere (`icp.py bump` and the defaults screen): **last scheduled email date + 14 days** for option A, today + 30 for monthly, today + 90 for quarterly.

## 4. `local.json` (git-ignored; `schema/local.schema.json`)

```json
{
  "profile_id": "rampmatch",
  "senders": {
    "sender_1": { "name": "<first name>", "mailbox": "<local part>@rampmatch.com" },
    "sender_2": { "name": "<first name>", "mailbox": "[FILL IN]" },
    "sender_3": { "name": "<first name>", "mailbox": "[FILL IN]" },
    "sender_4": { "name": "<first name>", "mailbox": "[FILL IN]" }
  },
  "test_recipients": ["<address>", "<address>"]
}
```

On import, the values from the rep's brief go here, never into `profile.json`.
`icp.py render --local` fills them into `run-prompt.local.md`. Without
`local.json`, `run-prompt.md` shows `[FILL IN: sender_2 mailbox]`, exactly as
v3 did for the three Partnerships Leads. `validate` fails if `profile.json`
contains any string matching an email pattern.

## 5. Required fields by mode

"Required" = must be set before export (ICP step 5). Quick mode reaches all of
them through its 6 answers plus the defaults screen.

| Field | Quick | Advanced | Refine | Set by |
|---|---|---|---|---|
| meta.profile_id, version, status, created, updated, pack, engine_defaults_version, evidence_level, changelog (≥1), source_answers | R | R | R (+1 changelog entry) | skill |
| brand.name, slug, website, what_it_does, lead_feature, outreach_type, email_skill_status | R | R | kept | Q0, research, Q1 / A1-A2 |
| targeting.primary, secondary.status, leave_outs, size, regions, split_rule | R | R | kept unless RF2 | Q2-Q4 + defaults / C1-C4, D1, G2 |
| targeting.signals | R (`none` by default) | R | RF2/RF4 | default / F1 |
| targeting.facets, lookalike_seeds, no_signal_handling, manual_checks | opt | opt (C5, C6, C7, F2) | opt | advanced |
| apollo.company_search (keywords 3-6, size, not_locations), people_search (titles, similar, seniorities), region_splits, param_checks, post_filters | R (derived) | R (derived) | R (rebuilt) | build-apollo |
| apollo.secondary_searches, signal_overlay | opt (derived) | opt (derived) | opt | build-apollo |
| people.ladder, categories_mode, priority_order (≥3), max_per_company, fallback, never_contact, email_rules | R | R | RF3 | Q5 + defaults / E1-E5 |
| exclusions.country_tiers (hard ≥1, soft logged), consent, companies.decision, contact_history | R | R | RF4 | defaults / D3-D5 |
| exclusions.domain_lists, screening_note | opt | opt | opt | data |
| segments.basis, units, merge | R | R | RF2 | defaults / G1 |
| messaging.pains (≥1 per primary segment), proof, promo, claims_notes, cta, sequence, sign_off, language | R | R | RF5 | Q6 + defaults / A3-A4, H1-H5 |
| run.list_name, real_run, campaign_name_pattern, credit_cap, mailboxes, senders, per_mailbox_per_day, timing, blackouts, waves, start, order | R | R | kept | defaults / G3-G4, I1-I4 |
| run.mailbox_gates, test_recipients_ref | opt | opt (I1 C) | opt | advanced / import |
| scoring | opt | opt | opt | data default |

`run.list_name` default: `<Brand> <primary label, shortened to ≤3 words>` (e.g. "RampMatch PSP Partners"), shown on the defaults screen.
