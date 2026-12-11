#!/usr/bin/env python3
"""ICP Builder helper. Standard library only, Python 3.9 or newer.

Run it as:  python3 -I SKILL_DIR/scripts/icp.py <command> ...

Commands
  validate <profile> [--mode quick|advanced] [--local local.json]
  build-apollo <profile> [--print|--check]
  expand-regions LABEL... [--minus-exclusions profile]
  diff-defaults <profile> [--print]
  score <profile> [--json] [--write]
  refresh <profile>              build-apollo + diff-defaults + score --write
  render <profile> [--local local.json] [--out DIR] [--check]
  check-options <file.json | - | --all>
  claims-precheck "<text>"
  tier <companies.csv> --profile <profile>
  bump <profile> --mode M --why TEXT --change "path|from|to|reason" ...
  init <brand> --website URL [--pack payments|generic] [--out DIR]
  ladder <pack> <ladder> [--function F]   print a role ladder's tiers as JSON
  selftest                       claims, bands, TODO scan, RampMatch and a generic B2B SaaS brand
  waves <profile>                set run.blackouts and run.waves when the run overlaps a blackout

Exit codes: 0 ok, 1 errors, 2 warnings only (validate). See SKILL.md.
"""
from __future__ import annotations

import argparse
import copy
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SKILL_DIR / "data"
PACK_DIR = SKILL_DIR / "packs"
QUESTION_DIR = SKILL_DIR / "questions"
TEMPLATE_DIR = SKILL_DIR / "templates"
SCHEMA_DIR = SKILL_DIR / "schema"

_cache = {}


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def today():
    import os
    v = os.environ.get("ICP_TODAY")
    if v:
        return dt.date.fromisoformat(v)
    return dt.date.today()


def read_json(path):
    with open(str(path), encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    with open(str(path), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def data(name):
    if name not in _cache:
        _cache[name] = read_json(DATA_DIR / name)
    return _cache[name]


def load_pack(pack_id):
    key = "pack:" + str(pack_id)
    if key not in _cache:
        p = PACK_DIR / (str(pack_id) + ".json")
        _cache[key] = read_json(p) if p.exists() else None
    return _cache[key]


def get(obj, path, default=None):
    cur = obj
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return default
    return cur


def uniq(seq):
    seen = set()
    out = []
    for x in seq:
        k = json.dumps(x, sort_keys=True) if not isinstance(x, str) else x
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out


def join_and(items):
    items = [str(i) for i in items if str(i)]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def join_or(items):
    items = [str(i) for i in items if str(i)]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " or " + items[-1]


def domain_of(url):
    m = re.match(r"^(?:https?://)?(?:www\.)?([^/:?#]+)", url or "")
    return m.group(1).lower() if m else ""


def fail(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


# --------------------------------------------------------------------------
# a small JSON Schema checker (the subset the profile schema uses)
# --------------------------------------------------------------------------
def _type_ok(val, t):
    if t == "string":
        return isinstance(val, str)
    if t == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "object":
        return isinstance(val, dict)
    if t == "array":
        return isinstance(val, list)
    if t == "null":
        return val is None
    return True


def schema_check(inst, schema, root, path="$"):
    errs = []
    if "$ref" in schema:
        ref = schema["$ref"]
        node = root
        for part in ref.lstrip("#/").split("/"):
            node = node[part]
        return schema_check(inst, node, root, path)
    if "oneOf" in schema:
        matches = 0
        sub = []
        for s in schema["oneOf"]:
            e = schema_check(inst, s, root, path)
            if not e:
                matches += 1
            else:
                sub.append(e)
        if matches != 1:
            errs.append("%s: does not match exactly one allowed form (%s)" % (path, "; ".join(x[0] for x in sub if x)[:200]))
        return errs
    if "const" in schema and inst != schema["const"]:
        errs.append("%s: must be %s" % (path, json.dumps(schema["const"])))
        return errs
    if "enum" in schema and inst not in schema["enum"]:
        errs.append("%s: %s is not one of %s" % (path, json.dumps(inst), json.dumps(schema["enum"])))
        return errs
    t = schema.get("type")
    if t is not None:
        ts = t if isinstance(t, list) else [t]
        if not any(_type_ok(inst, x) for x in ts):
            errs.append("%s: expected %s, got %s" % (path, "/".join(ts), type(inst).__name__))
            return errs
    if isinstance(inst, str):
        if "pattern" in schema and not re.search(schema["pattern"], inst):
            errs.append("%s: %r does not match %s" % (path, inst, schema["pattern"]))
        if "minLength" in schema and len(inst) < schema["minLength"]:
            errs.append("%s: shorter than %d characters" % (path, schema["minLength"]))
        if "maxLength" in schema and len(inst) > schema["maxLength"]:
            errs.append("%s: longer than %d characters (%d)" % (path, schema["maxLength"], len(inst)))
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in schema and inst < schema["minimum"]:
            errs.append("%s: %s is below %s" % (path, inst, schema["minimum"]))
        if "maximum" in schema and inst > schema["maximum"]:
            errs.append("%s: %s is above %s" % (path, inst, schema["maximum"]))
    if isinstance(inst, list):
        if "minItems" in schema and len(inst) < schema["minItems"]:
            errs.append("%s: needs at least %d items" % (path, schema["minItems"]))
        if "maxItems" in schema and len(inst) > schema["maxItems"]:
            errs.append("%s: at most %d items allowed, found %d" % (path, schema["maxItems"], len(inst)))
        if "items" in schema:
            for i, it in enumerate(inst):
                errs.extend(schema_check(it, schema["items"], root, "%s[%d]" % (path, i)))
    if isinstance(inst, dict):
        for r in schema.get("required", []):
            if r not in inst:
                errs.append("%s: missing required field '%s'" % (path, r))
        props = schema.get("properties", {})
        for k, v in inst.items():
            if k in props:
                errs.extend(schema_check(v, props[k], root, path + "." + k))
            else:
                ap = schema.get("additionalProperties", True)
                if ap is False:
                    errs.append("%s: unknown field '%s'" % (path, k))
                elif isinstance(ap, dict):
                    errs.extend(schema_check(v, ap, root, path + "." + k))
    return errs


# --------------------------------------------------------------------------
# claims pre-check
# --------------------------------------------------------------------------
def claims_hits(text):
    text = (text or "").replace("%signature%", "")
    hits = []
    for p in data("claims-precheck.json")["patterns"]:
        if re.search(p["regex"], text, re.I):
            hits.append(p)
    return hits


def cmd_claims_precheck(args):
    hits = claims_hits(args.text)
    if not hits:
        print("pass")
        return 0
    print("needs_review")
    for h in hits:
        print("- %s: %s Rewrite: %s" % (h["id"], h["why"], h["rewrite"]))
    return 1


# --------------------------------------------------------------------------
# regions, exclusions, Apollo build
# --------------------------------------------------------------------------
def excluded_countries(profile):
    ct = get(profile, "exclusions.country_tiers", {}) or {}
    lifted = set()
    for l in ct.get("soft_lifted", []) or []:
        for c in l.get("countries", []):
            lifted.add(c)
    hard = []
    for e in ct.get("hard", []) or []:
        hard.extend(e.get("countries", []))
    soft = []
    for e in ct.get("soft_applied", []) or []:
        soft.extend([c for c in e.get("countries", []) if c not in lifted])
    for e in ct.get("extra", []) or []:
        soft.extend([c for c in e.get("countries", []) if c not in lifted])
    return uniq(hard + soft), uniq(hard)


def expand_region(label, minus=None):
    regions = data("regions.json")["regions"]
    if label == "GLOBAL":
        out = []
        for l in data("regions.json")["labels_order"]:
            out.extend(regions[l]["countries"])
    else:
        out = list(regions[label]["countries"])
    if minus:
        ms = set(minus)
        out = [c for c in out if c not in ms]
    return out


def band_tuple(b):
    lo, hi = b.split(",")
    return int(lo), (int(hi) if hi else None)


def band_ranges(size):
    """Apollo employee ranges for the rep's exact min and max. End bands are cut to them; nothing is capped."""
    bands = [band_tuple(b) for b in data("engine-defaults.json")["size_bands"]]
    lo = size.get("min") or 1
    hi = size.get("max")
    out = []
    for bl, bh in bands:
        if bh is not None and bh < lo:
            continue
        if hi is not None and bl > hi:
            continue
        a = max(lo, bl)
        b = bh if hi is None else (hi if bh is None else min(hi, bh))
        out.append([a, b])
    if len(out) >= 2 and out[0][1] == 10 and out[1][0] == 11:
        out[0:2] = [[out[0][0], out[1][1]]]
    return ["%d,%s" % (a, "" if b is None else b) for a, b in out]


def pack_segment(pack, sid):
    if not pack:
        return None
    for s in pack.get("segments", []):
        if s["id"] == sid:
            return s
    return None


def primary_keywords(profile, pack):
    t = profile.get("targeting", {})
    explicit = get(t, "primary.keywords")
    facets = t.get("facets", {}) or {}
    add, add_not, drop, replace = [], [], set(), None
    if pack:
        for f in pack.get("facets", []):
            val = facets.get(f["id"])
            eff = f.get("effects", {}).get(val) if val else None
            if not eff:
                continue
            add += eff.get("add_keywords", [])
            add_not += eff.get("add_not_keywords", [])
            drop.update(eff.get("drop_segments", []))
            if eff.get("replace_keywords_from_segments"):
                replace = eff["replace_keywords_from_segments"]
    if explicit:
        return uniq(explicit + add)[:6], add_not
    ids = [s for s in get(t, "primary.segments", []) if s not in drop]
    if replace:
        ids = replace
    segs = [pack_segment(pack, s) for s in ids]
    segs = [s for s in segs if s]
    if not segs:
        return add, add_not
    if len(segs) == 1:
        base = list(segs[0]["keywords"])
    else:
        lists = [s.get("primary_keywords") or s["keywords"][:3] for s in segs]
        base = []
        for i in range(max(len(l) for l in lists)):
            for l in lists:
                if i < len(l):
                    base.append(l[i])
    base = uniq(base)[: max(3, 6 - len(add))]
    return uniq(base + add)[:6], add_not


def leave_out_phrases(profile, pack):
    lo = get(profile, "targeting.leave_outs", [])
    if lo == "none" or not lo:
        return [], []
    phrases, unknown = [], []
    known = {}
    for p in [pack, load_pack("generic")]:
        if p:
            for l in p.get("leave_outs", []):
                known.setdefault(l["id"], l)
    for x in lo:
        if x in known:
            phrases += known[x]["not_keywords"]
        else:
            unknown.append(x)
    return phrases, unknown


def never_contact_terms(never):
    terms_map = data("engine-defaults.json")["never_contact_search_terms"]
    keys = sorted(terms_map, key=len, reverse=True)
    out = []
    for n in never:
        base = re.sub(r"\(.*?\)", "", n).strip().lower()
        hit = None
        for k in keys:
            if base == k or base.startswith(k + " ") or base.startswith(k):
                hit = k
                break
        if hit:
            out.extend(terms_map[hit])
        else:
            out.append(re.sub(r"\s*roles?$", "", n.strip()).strip().title() or n)
    return uniq(out)


def post_filter_instructions(profile, param_checks):
    out = []
    ap = {p["param"]: p for p in data("apollo-params.json")["params"]}
    for param, res in param_checks.items():
        r = res.get("result")
        if r == "works":
            continue
        fb = ap.get(param, {}).get("fallback", "note it and carry on without it")
        if r == "not_run":
            out.append({"param": param, "instruction": "Not tested yet. If Apollo rejects or ignores it, leave it out and %s." % fb})
        else:
            out.append({"param": param, "instruction": "Apollo %s this filter. Leave it out and %s." % ("ignored" if r == "ignored" else "rejected", fb)})
    # regions Apollo may not match
    ct = get(profile, "exclusions.country_tiers", {}) or {}
    groups = {}
    entries = {e["id"]: e for e in data("exclusions.json")["entries"]}
    for tier in ("hard", "soft_applied"):
        for e in ct.get(tier, []) or []:
            meta = entries.get(e["id"], {})
            g = meta.get("post_filter_group")
            if g:
                groups.setdefault(g, []).extend(e.get("countries", []))
    for g, cs in groups.items():
        note = data("exclusions.json")["post_filter_groups"][g].replace("{countries}", join_and(uniq(cs)))
        out.append({"param": "organization_not_locations", "instruction": note})
    return out


def build_apollo(profile):
    pack = load_pack(get(profile, "meta.pack.id", "generic"))
    t = profile.get("targeting", {})
    old = profile.get("apollo", {}) or {}
    excl, hard = excluded_countries(profile)
    kws, extra_not = primary_keywords(profile, pack)
    phrases, _unknown = leave_out_phrases(profile, pack)
    not_kws = uniq(phrases + extra_not)
    size = t.get("size", {"min": 11, "max": 1000})
    ranges = band_ranges(size)
    include = get(t, "regions.include", ["GLOBAL"])
    if "GLOBAL" in include:
        locations = []
    else:
        locations = []
        for l in include:
            locations += expand_region(l, excl)
        locations = uniq(locations)
    cs = {}
    cs["q_organization_keyword_tags"] = kws
    if not_kws:
        cs["q_not_organization_keyword_tags"] = not_kws
    cs["organization_num_employees_ranges"] = ranges
    cs["organization_locations"] = locations
    cs["organization_not_locations"] = excl
    for k in ("currently_using_any_of_technology_uids", "organization_naics_codes", "not_organization_naics_codes", "lookalike_organization_ids", "q_organization_domains_list"):
        if k in (old.get("company_search") or {}):
            cs[k] = old["company_search"][k]
    apollo = {"company_search": cs}
    # secondaries
    sec = {}
    st = get(t, "secondary.status", "none")
    if st in ("proposed", "accepted"):
        kw_by = get(t, "secondary.keywords", {}) or {}
        for sid in get(t, "secondary.segments", []) or []:
            seg = pack_segment(pack, sid)
            k = kw_by.get(sid) or (seg["keywords"][:4] if seg else None)
            if not k:
                continue
            d = {"q_organization_keyword_tags": k}
            if not_kws:
                d["q_not_organization_keyword_tags"] = not_kws
            d["organization_num_employees_ranges"] = ranges
            d["organization_not_locations"] = excl
            sec[sid] = d
    apollo["secondary_searches"] = sec
    # signals
    overlay = {}
    sigs = t.get("signals", "none")
    if sigs != "none" and pack:
        td = today()
        for sid in sigs:
            for s in pack.get("signals", []):
                if s["id"] == sid and s.get("detect") == "apollo":
                    for k, v in s["apollo"].items():
                        vv = copy.deepcopy(v)
                        vv = _subst_dates(vv, td)
                        if isinstance(vv, str) and vv.startswith("$tier_1_titles"):
                            vv = [x.lower() for x in get(profile, "people.priority_order.0.titles", [])]
                        overlay[k] = vv
    apollo["signal_overlay"] = overlay
    # region splits
    sr = t.get("split_rule", {}) or {}
    labels = sr.get("labels") or ([l for l in include if l != "GLOBAL"] or data("regions.json")["labels_order"])
    apollo["region_splits"] = {l: expand_region(l, excl) for l in labels if l in data("regions.json")["regions"]}
    # people
    p = profile.get("people", {})
    titles = []
    senior = []
    for tier in p.get("priority_order", []):
        titles += tier.get("titles", [])
        senior += tier.get("seniorities", [])
    fb = p.get("fallback")
    if isinstance(fb, dict):
        titles += fb.get("take", [])
        senior += ["founder", "owner", "c_suite"]
    order = data("engine-defaults.json")["seniority_order"]
    senior = [s for s in order if s in set(senior)]
    ps = {
        "person_titles": uniq(titles),
        "person_not_titles": never_contact_terms(p.get("never_contact", [])),
        "include_similar_titles": bool(p.get("include_similar_titles", False)),
        "person_seniorities": senior,
        "person_not_locations": excl,
        "contact_email_status": ["verified"] if get(p, "email_rules.verified_only", True) else [],
    }
    doms = list(get(profile, "exclusions.companies.domains", []) or [])
    bd = domain_of(get(profile, "brand.website", ""))
    if bd:
        doms.append(bd)
    ps["not_organization_websites_list"] = uniq(doms)
    ps["organization_num_employees_ranges"] = ranges
    ps["organization_ids"] = "$from_step_1"
    apollo["people_search"] = ps
    # param checks
    pc = {}
    used = set(cs) | set(ps) | set(overlay)
    for it in data("apollo-params.json")["params"]:
        name = it["param"]
        if it["free_lookup"] == "to_verify" and name in used:
            prev = (old.get("param_checks") or {}).get(name)
            pc[name] = prev if prev else {"result": "not_run"}
    apollo["param_checks"] = pc
    apollo["post_filters"] = post_filter_instructions(profile, pc)
    return apollo


def _subst_dates(v, td):
    if isinstance(v, dict):
        return {k: _subst_dates(x, td) for k, x in v.items()}
    if isinstance(v, str):
        m = re.fullmatch(r"\{today-(\d+)d\}", v)
        if m:
            return (td - dt.timedelta(days=int(m.group(1)))).isoformat()
    return v


def cmd_build_apollo(args):
    profile = read_json(args.profile)
    new = build_apollo(profile)
    if args.check:
        same = json.dumps(new, sort_keys=True) == json.dumps(profile.get("apollo"), sort_keys=True)
        print("apollo block is up to date" if same else "apollo block is stale: run build-apollo")
        return 0 if same else 1
    if args.print:
        print(json.dumps(new, indent=2, ensure_ascii=False))
        return 0
    profile["apollo"] = new
    write_json(args.profile, profile)
    cs = new["company_search"]
    print("apollo built: %d keywords, %d not-keywords, %d excluded countries, %d region splits, %d secondary searches, %d post filters" % (
        len(cs["q_organization_keyword_tags"]), len(cs.get("q_not_organization_keyword_tags", [])), len(cs["organization_not_locations"]),
        len(new["region_splits"]), len(new["secondary_searches"]), len(new["post_filters"])))
    return 0


def cmd_expand_regions(args):
    minus = []
    if args.minus_exclusions:
        minus, _ = excluded_countries(read_json(args.minus_exclusions))
    valid = list(data("regions.json")["regions"]) + ["GLOBAL"]
    for l in args.labels:
        if l not in valid:
            fail("Unknown region label %s. Valid: %s" % (l, ", ".join(valid)))
        cs = expand_region(l, minus)
        print("%s (%d countries): %s" % (l, len(cs), ", ".join(cs)))
    return 0


# --------------------------------------------------------------------------
# diff against engine defaults, open items
# --------------------------------------------------------------------------
def _norm_list(xs):
    return sorted(re.sub(r"\s*\(.*?\)", "", x).strip().lower() for x in xs)


def derive_overrides(profile):
    ed = data("engine-defaults.json")
    people = profile.get("people", {})
    out = []
    mode = people.get("categories_mode", "engine_default")
    pack = load_pack(get(profile, "meta.pack.id", "generic"))
    ladder = None
    if pack:
        for l in pack.get("role_ladders", []):
            if l["id"] == people.get("ladder"):
                ladder = l
    tier_labels = [t["label"] for t in people.get("priority_order", [])]
    if mode in ("replace", "extend", "order_change"):
        what = (ladder["label"] if ladder else ", ".join(tier_labels[:3]))
        if mode == "replace":
            prof = "%s (replaces the categories)" % what
        elif mode == "extend":
            prof = "%s (added to the categories)" % what
        else:
            prof = "%s (same categories, new order)" % what
        out.append({"section": "PEOPLE", "rule": "defaults.md section 1, category 1", "default": "C-suite, finance, payments, partnerships, product heads and managers", "profile": prof,
                    "engine_note": "Titles leads.py does not recognise are moved by hand (the zepapay-gtm plugin's find-people.md, section 3)"})
    if _norm_list(people.get("never_contact", [])) != _norm_list(ed["never_contact"]):
        out.append({"section": "PEOPLE", "rule": "defaults.md section 1, never contacted", "default": ", ".join(ed["never_contact"]), "profile": ", ".join(people.get("never_contact", []))})
    if mode != "engine_default":
        out.append({"section": "PEOPLE", "rule": "defaults.md section 2, order", "default": "finance and payments heads first", "profile": ("%s, in that order" % ladder["label"]) if ladder else ", then ".join(tier_labels[:3]) + (", ..." if len(tier_labels) > 3 else "")})
    mx = people.get("max_per_company", 3)
    if mx != ed["max_per_company"]:
        out.append({"section": "PEOPLE", "rule": "defaults.md section 2, people per company", "default": "%d per company" % ed["max_per_company"], "profile": "%d per company" % mx, "engine_note": "leads.py pick --max-per-company %d" % mx})
    seg = profile.get("segments", {})
    run = profile.get("run", {})
    if seg.get("basis") != ed["segment_basis"]:
        out.append({"section": "SEGMENTS AND CAMPAIGNS", "rule": "defaults.md section 6, one campaign per role segment", "default": "finance, leadership, tech", "profile": "one campaign per %s" % {"region": "region", "buyer_type": "buyer type"}.get(seg.get("basis"), seg.get("basis"))})
    pat = run.get("campaign_name_pattern", "")
    seg_word = {"region": "<Region>", "buyer_type": "<Buyer type>", "role": "<Segment>"}.get(seg.get("basis"), "<Segment>")
    shown = pat.replace("{list_name}", run.get("list_name", "<List>")).replace("{brand}", get(profile, "brand.name", "<Brand>")).replace("{segment}", seg_word)
    if run.get("real_run"):
        out.append({"section": "SEGMENTS AND CAMPAIGNS", "rule": "defaults.md section 7, TEST in campaign names", "default": ed["campaign_name_pattern"], "profile": "real run: %s" % shown})
    elif pat and pat != "{list_name} | TEST | {brand} | {segment}":
        out.append({"section": "SEGMENTS AND CAMPAIGNS", "rule": "defaults.md section 7, campaign name pattern", "default": ed["campaign_name_pattern"], "profile": shown})
    sq = get(profile, "messaging.sequence", {})
    if sq.get("emails") != ed["emails_per_campaign"] or sq.get("delays_days") != ed["delays_days"]:
        w = run.get("waves", {}) or {}
        txt = "%s emails" % sq.get("emails")
        if w.get("enabled") and run.get("blackouts"):
            b = run["blackouts"][get(w, "blackout_index", 0) or 0]
            txt += "; holiday waves around %s to %s" % (b["from"], b["to"])
        out.append({"section": "EMAILS", "rule": "defaults.md section 6, 3 emails, day 0, +2, +3", "default": "3 emails", "profile": txt})
    return out


def derive_open_items(profile):
    items = []
    b = profile.get("brand", {})
    name = b.get("name", "The brand")
    st = b.get("email_skill_status")
    if st == "unknown":
        items.append({"id": "hce_brand_unknown", "text": "%s is not one of the brands the highrisk-cold-email skill knows. The pre-run check must confirm it will write for %s." % (name, name), "owner": "engine_pre_run"})
    elif st == "not_cold_email":
        items.append({"id": "hce_brand_not_cold_email", "text": "The highrisk-cold-email skill lists %s as not sold by cold email. The run waits for the sales lead's go-ahead and the pre-run check." % name, "owner": "sales_lead"})
    cta = get(profile, "messaging.cta", {}) or {}
    if cta.get("url") and cta.get("must_be_live") and cta.get("status_at_save") != "live":
        word = {"in_development": "in development", "not_reachable": "not reachable"}.get(cta.get("status_at_save"), "not confirmed live")
        items.append({"id": "cta_not_live", "text": "%s was %s at save time. No start is offered until it is live with a working form." % (cta["url"], word), "owner": "engine_pre_run"})
    if cta.get("url") and 1 in (cta.get("in_emails") or []):
        items.append({"id": "hce_no_link_email_1", "text": "The email skill keeps links out of email 1; this profile asks for the link in email 1. The email skill decides email 1's wording.", "owner": "engine_pre_run"})
    mx = get(profile, "people.max_per_company", 3)
    if mx > 2:
        items.append({"id": "hce_two_contacts", "text": "The email skill's router says at most 2 contacts per company per sequence; this profile keeps %d (the team default). The sales lead settles which rule wins." % mx, "owner": "sales_lead"})
    else:
        items.append({"id": "hce_two_contacts", "text": "This profile uses %d per company, which fits the email skill's router (at most 2). The engine's default is 3; the sales lead settles which rule wins." % mx, "owner": "sales_lead"})
    promo = get(profile, "messaging.promo", {}) or {}
    if promo.get("status") == "needs_approved_line":
        items.append({"id": "promo_needs_approved_line", "text": "The promo '%s' has a figure or percent sign. The emails leave it out until the sales lead approves the exact line in the email skill's approved lines." % promo.get("text", ""), "owner": "sales_lead"})
    ct = get(profile, "exclusions.country_tiers", {}) or {}
    entries = {e["id"]: e for e in data("exclusions.json")["entries"]}
    tv = []
    dates = []
    for tier in ("hard", "soft_applied"):
        for e in ct.get(tier, []) or []:
            if e.get("status") == "to_verify":
                tv.append(e["id"])
                if e.get("review_by"):
                    dates.append(e["review_by"])
    if tv:
        shorts = [entries.get(i, {}).get("short", i) for i in tv]
        items.append({"id": "to_verify_exclusions", "text": "%s %s excluded but marked to verify (review by %s)." % ((lambda t: t[:1].upper() + t[1:])(join_and(shorts)), "are" if len(shorts) > 1 else "is", min(dates) if dates else "n/a"), "owner": "data_maintainer"})
    for dl in get(profile, "exclusions.domain_lists", []) or []:
        if dl.get("status") == "to_import":
            items.append({"id": "import_" + dl["id"], "text": "Import %s into the exclusions before the run." % dl.get("source", dl["id"]), "owner": "data_maintainer"})
    if isinstance(get(profile, "run.senders"), list):
        items.append({"id": "local_mailboxes", "text": "Fill in the sender names and mailbox addresses in local.json (git ignores it; copy local.example.json).", "owner": "rep"})
    inc = get(profile, "targeting.regions.include", [])
    cons = [l for l in (data("regions.json")["labels_order"] if "GLOBAL" in inc else inc) if l in ("EU", "MEA", "SEA", "APAC_REST", "LATAM")]
    if cons:
        items.append({"id": "consent_counsel", "text": "%s splits over 500 leads need counsel review before sending." % ", ".join(cons), "owner": "counsel"})
    for p in get(profile, "messaging.pains", []) or []:
        if p.get("precheck") == "needs_review" or claims_hits(p.get("text", "")):
            items.append({"id": "pain_claims_review", "text": "A pain line hits the claims pre-check. Reword it before the emails are written.", "owner": "rep"})
            break
    return items


def cmd_diff_defaults(args):
    profile = read_json(args.profile)
    ov = derive_overrides(profile)
    oi = derive_open_items(profile)
    if args.print:
        print(json.dumps({"engine_overrides": ov, "open_items": oi}, indent=2, ensure_ascii=False))
        return 0
    profile.setdefault("meta", {})["engine_overrides"] = ov
    profile["meta"]["open_items"] = oi
    write_json(args.profile, profile)
    print("engine overrides: %d (run-only rules); open items: %d" % (len(ov), len(oi)))
    for o in ov:
        print("- %s: %s -> %s" % (o["section"], o["rule"], o["profile"]))
    return 0


# --------------------------------------------------------------------------
# completeness score
# --------------------------------------------------------------------------
def overlap_with_blackouts(profile):
    bl = data("blackouts.json")
    start = today()
    sd = get(profile, "run.start.date")
    if sd:
        start = dt.date.fromisoformat(sd)
    delays = get(profile, "messaging.sequence.delays_days", [0]) or [0]
    end = start + dt.timedelta(days=sum(delays) + 1 + bl["lookahead_days"])
    wins = []
    for y in (start.year, start.year + 1):
        for w in bl["windows"]:
            f = dt.date(y, int(w["from_md"][:2]), int(w["from_md"][3:]))
            t = dt.date(y, int(w["to_md"][:2]), int(w["to_md"][3:]))
            if t < f:
                t = dt.date(y + 1, t.month, t.day)
            wins.append((w["id"], f, t))
    for b in get(profile, "run.blackouts", []) or []:
        wins.append(("profile", dt.date.fromisoformat(b["from"]), dt.date.fromisoformat(b["to"])))
    return [(i, f, t) for (i, f, t) in wins if start <= t and end >= f]


def _present(v):
    return v not in (None, "", [], {})


def run_checks(profile):
    res = {}
    g = lambda p, d=None: get(profile, p, d)  # noqa: E731
    pack = load_pack(g("meta.pack.id", "generic"))
    cs = g("apollo.company_search", {}) or {}
    ov_stored = g("meta.engine_overrides", []) or []
    ov_now = derive_overrides(profile)
    oi = derive_open_items(profile)
    oi_ids = set(i["id"] for i in oi) | set(i.get("id") for i in (g("meta.open_items", []) or []))

    def r(cid, ok, note=""):
        res[cid] = (bool(ok), note)

    r("C01", all(_present(g("brand." + k)) for k in ("name", "website", "what_it_does")), "brand.name, website, what_it_does")
    r("C02", _present(g("brand.lead_feature")), "brand.lead_feature")
    pr = g("messaging.proof", {}) or {}
    items_ok = all(i.get("url") for i in pr.get("items", []) or [])
    if pr.get("policy") == "lookalike_source" and not get(pr, "lookalike_source.url"):
        items_ok = False
    r("C03", pr.get("policy") and items_ok, "proof policy needs a source URL for every item")
    pm = g("messaging.promo", {}) or {}
    ok = pm.get("status") == "none" or (pm.get("status") == "active" and pm.get("text") and not claims_hits(pm["text"])) or (pm.get("status") == "needs_approved_line" and "promo_needs_approved_line" in oi_ids)
    r("C04", ok, "promo: none, or text that passes the pre-check, or needs_approved_line")
    st = g("brand.email_skill_status")
    r("C05", st == "active" or (st in ("unknown", "not_cold_email") and ("hce_brand_unknown" in oi_ids or "hce_brand_not_cold_email" in oi_ids)), "email skill status")
    kw = cs.get("q_organization_keyword_tags", [])
    r("C06", _present(g("targeting.primary.label")) and 3 <= len(kw) <= 6, "primary label and 3-6 keywords")
    r("C07", g("targeting.secondary.status") in ("proposed", "accepted", "none"), "secondary status")
    lo = g("targeting.leave_outs")
    r("C08", lo == "none" or (isinstance(lo, list) and len(lo) >= 1), "leave-outs or explicit none")
    r("C09", len(cs.get("organization_num_employees_ranges", [])) >= 1, "size ranges")
    r("C10", g("targeting.regions.basis") == "hq" and bool(g("targeting.regions.include")), "regions by HQ")
    r("C11", any(e.get("countries") for e in g("exclusions.country_tiers.hard", []) or []), "hard-tier countries named")
    soft_ids = set(e["id"] for e in g("exclusions.country_tiers.soft_applied", []) or [])
    lifted = dict((l["entry_id"], l) for l in g("exclusions.country_tiers.soft_lifted", []) or [])
    missing_soft = [e["id"] for e in data("exclusions.json")["entries"] if e["tier"] == "soft" and e["id"] not in soft_ids and not (e["id"] in lifted and lifted[e["id"]].get("reason"))]
    r("C12", not missing_soft, "soft entries not applied or lifted: %s" % ", ".join(missing_soft))
    inc = g("targeting.regions.include", [])
    labels = data("regions.json")["labels_order"] if "GLOBAL" in inc else inc
    keymap = data("consent.json")["region_keys"]
    need = []
    for l in labels:
        need += keymap.get(l, [l])
    rules = g("exclusions.consent.rules", {}) or {}
    r("C13", all(k in rules for k in need) and _present(g("exclusions.consent.li_note")), "consent rules for every included region")
    co = g("exclusions.companies", {}) or {}
    r("C14", co.get("decision") == "none" or (co.get("decision") == "list" and any(co.get(k) for k in ("domains", "names", "categories"))), "company exclusions")
    po = g("people.priority_order", []) or []
    r("C15", len(po) >= 3 and all(t.get("titles") for t in po), "at least 3 ranked tiers with titles")
    mx = g("people.max_per_company")
    r("C16", isinstance(mx, int) and 1 <= mx <= 3, "1 to 3 per company")
    fb = g("people.fallback")
    r("C17", fb == "none" or isinstance(fb, dict), "fallback set or none")
    r("C18", bool(g("people.never_contact")), "never-contact list")
    stored = set((o["section"], o["rule"]) for o in ov_stored)
    miss = [o["rule"] for o in ov_now if (o["section"], o["rule"]) not in stored]
    r("C19", not miss, "overrides not listed: %s (run diff-defaults)" % "; ".join(miss))
    er = g("people.email_rules", {}) or {}
    r("C20", er.get("verified_only") is True and er.get("hold_catch_all") is True, "verified only, catch-all held")
    cc = g("run.credit_cap", {}) or {}
    r("C21", bool(cc.get("total")) and bool(cc.get("above_cap")), "credit cap total and above-cap rule")
    r("C22", bool(g("segments.basis")) and bool(g("segments.merge.min_leads")) and bool(g("segments.merge.into")), "segment basis and merge")
    sr = g("targeting.split_rule", {}) or {}
    r("C23", bool(sr.get("when_companies_over")) and bool(sr.get("by")), "split rule")
    ch = g("exclusions.contact_history", {}) or {}
    r("C24", set(ch.get("skip", [])) >= {"bounced", "replied", "unsubscribed"} and ch.get("one_brand_per_company") is True, "contact history and one brand")
    r("C25", bool(g("run.campaign_name_pattern")) and isinstance(g("run.real_run"), bool), "naming and run type")
    sq = g("messaging.sequence", {}) or {}
    r("C26", bool(sq.get("emails")) and len(sq.get("delays_days", [])) == sq.get("emails") and bool(sq.get("angles")) and len(sq.get("email_plan", [])) == sq.get("emails"), "emails, delays, angle rule, plan")
    cta = g("messaging.cta", {}) or {}
    r("C27", bool(cta.get("type")) and (not cta.get("url") or "must_be_live" in cta), "CTA type; URL needs must_be_live")
    r("C28", _present(g("messaging.language")), "language")
    sn = g("run.senders")
    r("C29", _present(g("run.mailboxes.domain")) and (sn == "from_mailbox_signatures" or (isinstance(sn, list) and all(s.get("ref") for s in sn))), "mailbox domain and senders")
    tm = g("run.timing", {}) or {}
    r("C30", all(tm.get(k) for k in ("window", "days", "timezone", "mixed_region_timezone")), "timing")
    ovl = overlap_with_blackouts(profile)
    r("C31", not ovl or bool(g("run.waves.enabled")), "blackout overlap %s needs waves" % ", ".join(o[0] for o in ovl))
    stt = g("run.start", {}) or {}
    r("C32", bool(stt.get("preconditions")) and stt.get("never_start_without_rep") is True, "start preconditions and never_start_without_rep")
    # extras
    prim = g("targeting.primary.segments", []) or []
    pains = g("messaging.pains", []) or []
    r("X1", bool(prim) and all(any(p.get("segment") == s for p in pains) for s in prim), "a pain for every primary segment")
    sg = g("targeting.signals")
    r("X2", sg == "none" or (isinstance(sg, list) and 1 <= len(sg) <= 3), "signals 1-3 or none")
    return res


def score(profile):
    spec = data("completeness.json")
    res = run_checks(profile)
    v3 = [c for c in spec["checks"] if c["kind"] == "v3_bar"]
    ex = [c for c in spec["checks"] if c["kind"] == "extra"]
    passed = sum(1 for c in v3 if res[c["id"]][0])
    ex_passed = sum(1 for c in ex if res[c["id"]][0])
    blockers_failed = [c["id"] for c in v3 if c["blocker"] and not res[c["id"]][0]]
    missing = [c["id"] for c in v3 if not res[c["id"]][0]]
    xmiss = [c["id"] for c in ex if not res[c["id"]][0]]
    if not blockers_failed and passed >= 30:
        label = "v3-ready"
    elif not blockers_failed and passed >= 24:
        label = "usable"
    else:
        label = "draft"
    return {"v3_bar": "%d/32" % passed, "extras": "%d/2" % ex_passed, "label": label, "missing": missing, "extras_missing": xmiss,
            "blockers_failed": blockers_failed, "checked": today().isoformat(),
            "details": {c["id"]: {"check": c["check"], "pass": res[c["id"]][0], "blocker": c["blocker"], "note": ("" if res[c["id"]][0] else res[c["id"]][1])} for c in spec["checks"]}}


def score_line(s):
    names = {c["id"]: c["check"] for c in data("completeness.json")["checks"]}
    words = {"v3-ready": "ready to run", "usable": "usable, gaps listed", "draft": "draft"}
    n = int(s["v3_bar"].split("/")[0])
    line = "Completeness: %d of 32 checks pass (%s); extras %s of 2." % (n, words[s["label"]], s["extras"].split("/")[0])
    if s["missing"]:
        line += " Missing: " + ", ".join(names[m].lower() for m in s["missing"]) + "."
    if s["extras_missing"]:
        line += " Extras missing: " + ", ".join(names[m].lower() for m in s["extras_missing"]) + "."
    if s["blockers_failed"]:
        line += " Must fix before the run prompt can be used: " + ", ".join(names[m].lower() for m in s["blockers_failed"]) + "."
    return line


def cmd_score(args):
    profile = read_json(args.profile)
    s = score(profile)
    if args.write:
        profile.setdefault("meta", {})["completeness"] = {"v3_bar": s["v3_bar"], "extras": s["extras"], "label": s["label"], "missing": s["missing"], "checked": s["checked"]}
        write_json(args.profile, profile)
    if args.json:
        print(json.dumps(s, indent=2, ensure_ascii=False))
    else:
        print(score_line(s))
        for cid, d in s["details"].items():
            if not d["pass"]:
                print("  - %s%s %s: %s" % (cid, " [blocker]" if d["blocker"] else "", d["check"], d["note"]))
    return 1 if s["blockers_failed"] else 0


def cmd_refresh(args):
    rc = cmd_build_apollo(argparse.Namespace(profile=args.profile, print=False, check=False))
    cmd_diff_defaults(argparse.Namespace(profile=args.profile, print=False))
    rc2 = cmd_score(argparse.Namespace(profile=args.profile, json=False, write=True))
    return rc or rc2


# --------------------------------------------------------------------------
# validate
# --------------------------------------------------------------------------
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+")
ALLOWED_AT = ("brand.website", "messaging.cta.url", "run.mailboxes.domain")
FORBIDDEN_KEYS = {"auto", "auto_start", "autostart", "preapproved", "pre_approved", "attach", "attach_mailboxes", "attach_mailbox", "schedule", "start_campaigns", "send"}


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            for x in walk(v, path + ("." if path else "") + k):
                yield x
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            for x in walk(v, "%s[%d]" % (path, i)):
                yield x
    else:
        yield path, obj


def validate(profile, mode="quick", local=None):
    errors, warnings = [], []
    for path, val in walk(profile):
        if isinstance(val, str) and val.startswith("TODO"):
            errors.append("%s: still a TODO placeholder" % path)
    schema = read_json(SCHEMA_DIR / "profile.schema.json")
    errors.extend(schema_check(profile, schema, schema))
    if errors:
        return errors, warnings
    g = lambda p, d=None: get(profile, p, d)  # noqa: E731
    # no personal data
    for path, val in walk(profile):
        if isinstance(val, str) and "@" in val:
            base = re.sub(r"\[\d+\]", "", path)
            if base in ALLOWED_AT and not EMAIL_RE.search(val):
                continue
            if base == "apollo.people_search.organization_ids":
                continue
            errors.append("%s: contains '@' (no email addresses in profiles; use local.json)" % path)
    # fixed rules
    for path, val in walk(profile.get("run", {}), "run"):
        leaf = path.split(".")[-1]
        leaf = re.sub(r"\[\d+\]", "", leaf)
        if leaf in FORBIDDEN_KEYS and val not in (False, None, "", 0):
            errors.append("%s: breaks a Fixed rule (the profile may not start, schedule, attach mailboxes or pre-approve credits)" % path)
    for path, val in walk(profile.get("run", {}), "run"):
        if isinstance(val, str) and re.search(r"\b(attach (the )?mailbox|start (the )?campaign|schedule (the )?campaign|auto-?start)", val, re.I):
            errors.append("%s: reads as an instruction the engine's Fixed rules forbid" % path)
    # apollo params whitelist
    allowed = set(p["param"] for p in data("apollo-params.json")["params"]) | {"q_organization_keyword_tags"}
    for blk in ("company_search", "people_search", "signal_overlay"):
        for k in (g("apollo." + blk, {}) or {}):
            if k not in allowed:
                errors.append("apollo.%s.%s: not an allowed Apollo parameter (see data/apollo-params.json)" % (blk, k))
    for sid, d in (g("apollo.secondary_searches", {}) or {}).items():
        for k in d:
            if k not in allowed:
                errors.append("apollo.secondary_searches.%s.%s: not an allowed Apollo parameter" % (sid, k))
    ps = g("apollo.people_search", {}) or {}
    n_titles = len(ps.get("person_titles", [])) + len(ps.get("person_not_titles", []))
    if n_titles >= 100:
        errors.append("apollo.people_search: person_titles + person_not_titles = %d; Apollo rejects 100 or more" % n_titles)
    # hard tier
    excl, hard = excluded_countries(profile)
    data_hard = []
    for e in data("exclusions.json")["entries"]:
        if e["tier"] == "hard":
            data_hard += e["countries"]
    for c in data_hard:
        if c not in hard:
            errors.append("exclusions.country_tiers.hard: '%s' is missing; hard-tier countries cannot be removed" % c)
        if c not in (g("apollo.company_search.organization_not_locations", []) or []):
            errors.append("apollo.company_search.organization_not_locations: hard-tier country '%s' is missing (run build-apollo)" % c)
    for l in g("exclusions.country_tiers.soft_lifted", []) or []:
        bad = [c for c in l.get("countries", []) if c in data_hard]
        if bad:
            errors.append("exclusions.country_tiers.soft_lifted: %s is hard-tier and cannot be lifted" % ", ".join(bad))
    # never-contact vs priority order
    for n in g("people.never_contact", []) or []:
        base = re.sub(r"\(.*?\)", "", n).strip().lower()
        if not base:
            continue
        for t in g("people.priority_order", []) or []:
            for title in t.get("titles", []):
                if re.search(r"\b%s\b" % re.escape(base.rstrip("s") if base.endswith("roles") else base), title.lower()):
                    errors.append("people: never_contact '%s' also appears in priority_order title '%s'" % (n, title))
    # claims
    pm = g("messaging.promo", {}) or {}
    if pm.get("text") and pm.get("status") != "needs_approved_line":
        for h in claims_hits(pm["text"]):
            errors.append("messaging.promo.text: hits claims pre-check '%s' (%s). Reword it or set status needs_approved_line" % (h["id"], h["why"]))
    claim_fields = [("brand.what_it_does", g("brand.what_it_does")), ("brand.lead_feature", g("brand.lead_feature")), ("messaging.cta.email_skill_note", g("messaging.cta.email_skill_note"))]
    for i, ep in enumerate(g("messaging.sequence.email_plan", []) or []):
        claim_fields.append(("messaging.sequence.email_plan[%d].angle" % i, ep.get("angle")))
    for fld, txt in claim_fields:
        for h in claims_hits(txt or ""):
            errors.append("%s: hits claims pre-check '%s' (%s) Reword it." % (fld, h["id"], h["why"]))
    for i, p in enumerate(g("messaging.pains", []) or []):
        for h in claims_hits(p.get("text", "")):
            warnings.append("messaging.pains[%d]: hits claims pre-check '%s'" % (i, h["id"]))
    for i, it in enumerate(g("messaging.proof.items", []) or []):
        for h in claims_hits(it.get("text", "")):
            warnings.append("messaging.proof.items[%d]: hits claims pre-check '%s'" % (i, h["id"]))
    if g("messaging.proof.policy") and mode == "advanced" and not g("messaging.proof.items") and g("messaging.proof.policy") == "named_with_source":
        errors.append("messaging.proof: policy named_with_source needs items with URLs")
    # waves
    sq = g("messaging.sequence", {}) or {}
    if len(sq.get("delays_days", [])) != sq.get("emails"):
        errors.append("messaging.sequence: delays_days needs one value per email")
    # consent
    inc = g("targeting.regions.include", [])
    labels = data("regions.json")["labels_order"] if "GLOBAL" in inc else inc
    rules = g("exclusions.consent.rules", {}) or {}
    for l in labels:
        for k in data("consent.json")["region_keys"].get(l, [l]):
            if k not in rules:
                warnings.append("exclusions.consent.rules: no rule for %s (region %s)" % (k, l))
    # soft entries
    soft_ids = set(e["id"] for e in g("exclusions.country_tiers.soft_applied", []) or [])
    lifted = set(l["entry_id"] for l in g("exclusions.country_tiers.soft_lifted", []) or [])
    for e in data("exclusions.json")["entries"]:
        if e["tier"] == "soft" and e["id"] not in soft_ids and e["id"] not in lifted:
            warnings.append("exclusions.country_tiers: soft entry '%s' is neither applied nor lifted with a reason" % e["id"])
    # leave-outs unknown to the pack
    _p, unknown = leave_out_phrases(profile, load_pack(g("meta.pack.id", "generic")))
    for u in unknown:
        warnings.append("targeting.leave_outs: '%s' has no Apollo phrases; add it to targeting.manual_checks" % u)
    # derived blocks fresh?
    try:
        if json.dumps(build_apollo(profile), sort_keys=True) != json.dumps(profile.get("apollo"), sort_keys=True):
            warnings.append("apollo: differs from what build-apollo produces; run build-apollo if the targeting changed")
    except Exception as exc:  # pragma: no cover
        warnings.append("apollo: could not be rebuilt for comparison (%s)" % exc)
    # staleness
    td = today().isoformat()
    if g("meta.review_by") and g("meta.review_by") < td:
        warnings.append("meta.review_by %s has passed; time to refine" % g("meta.review_by"))
    for tier in ("hard", "soft_applied"):
        for e in g("exclusions.country_tiers." + tier, []) or []:
            if e.get("review_by") and e["review_by"] < td:
                warnings.append("Exclusion data past its review date: %s (review_by %s)" % (e["id"], e["review_by"]))
    if g("meta.engine_defaults_version") != data("engine-defaults.json")["defaults_version"]:
        warnings.append("meta.engine_defaults_version is %s; the snapshot is %s" % (g("meta.engine_defaults_version"), data("engine-defaults.json")["defaults_version"]))
    # mode requirements
    if mode == "advanced":
        for f in ("meta.success_metric", "meta.review_by"):
            if not g(f):
                errors.append("%s: required in advanced mode" % f)
        if g("targeting.signals") not in (None, "none") and not g("targeting.no_signal_handling"):
            errors.append("targeting.no_signal_handling: required when signals are set")
    # local.json
    if local is not None:
        lschema = read_json(SCHEMA_DIR / "local.schema.json")
        for e in schema_check(local, lschema, lschema, "local"):
            errors.append(e)
        refs = set(s.get("ref") for s in (g("run.senders") if isinstance(g("run.senders"), list) else []))
        for r in refs:
            if r not in (local.get("senders") or {}):
                warnings.append("local.json has no sender '%s'" % r)
    return errors, warnings


def cmd_validate(args):
    profile = read_json(args.profile)
    local = read_json(args.local) if args.local else None
    errors, warnings = validate(profile, args.mode, local)
    for e in errors:
        print("ERROR  " + e)
    for w in warnings:
        print("WARN   " + w)
    if errors:
        print("INVALID: %d errors, %d warnings" % (len(errors), len(warnings)))
        return 1
    if warnings:
        print("VALID with %d warnings" % len(warnings))
        return 2
    print("VALID")
    return 0


# --------------------------------------------------------------------------
# check-options
# --------------------------------------------------------------------------
MARK = " (Recommended)"


def _label_words(label):
    base = label[: -len(MARK)] if label.endswith(MARK) else label
    return len(base.split())


def check_group(gid, header, question, options, multi, strict_count=True, errs=None):
    out = errs if errs is not None else []
    n = len(options)
    if strict_count and not (2 <= n <= 4):
        out.append("%s: %d options (need 2 to 4)" % (gid, n))
    if header is not None and not header.startswith("(") and len(header) > 12:
        out.append("%s: header '%s' is %d characters (max 12)" % (gid, header, len(header)))
    if question is not None and not question.startswith("(") and not question.rstrip().endswith("?"):
        out.append("%s: question must end with '?'" % gid)
    rec_idx = [i for i, o in enumerate(options) if (o.get("label") or "").endswith(MARK)]
    if rec_idx and rec_idx[0] != 0:
        out.append("%s: the Recommended option must be first" % gid)
    if len(rec_idx) > 1 and not multi:
        out.append("%s: more than one Recommended option" % gid)
    for i, o in enumerate(options):
        oid = "%s[%s]" % (gid, o.get("opt") or o.get("label") or i)
        lab = o.get("label", "")
        if lab.strip().lower() == "other":
            out.append("%s: do not write an 'Other' option; the question tool adds it" % oid)
        if _label_words(lab) > 5:
            out.append("%s: label '%s' has %d words (max 5, not counting the Recommended marker)" % (oid, lab, _label_words(lab)))
        if o.get("runtime") and not o.get("description"):
            continue
        d = o.get("description", "")
        if not (200 <= len(d) <= 300):
            out.append("%s: description is %d characters (need 200 to 300)" % (oid, len(d)))
    return out


def options_in_file(path):
    obj = read_json(path)
    errs, count = [], 0
    name = Path(path).name
    if "questions" in obj and isinstance(obj["questions"], list):
        for q in obj["questions"]:
            gid = "%s:%s" % (name, q.get("id") or q.get("header") or "?")
            opts = q.get("options", [])
            multi = q.get("multi_select", q.get("multiSelect", False))
            if not opts and (q.get("options_in_pack") or q.get("shared_with")):
                continue
            strict = not q.get("options_in_pack")
            check_group(gid, q.get("header"), q.get("question"), opts, multi, strict, errs)
            count += len(opts)
    if "quick_fallback" in obj or "facets" in obj:
        for key, lst in (obj.get("quick_fallback") or {}).items():
            check_group("%s:quick_fallback.%s" % (name, key), None, None, lst, False, True, errs)
            count += len(lst)
        for f in obj.get("facets", []):
            check_group("%s:facet.%s" % (name, f["id"]), f.get("header"), f.get("question"), f["options"], False, True, errs)
            count += len(f["options"])
        for s in obj.get("signals", []):
            if "description" in s:
                count += 1
                d = s["description"]
                if not (200 <= len(d) <= 300):
                    errs.append("%s:signal.%s: description is %d characters (need 200 to 300)" % (name, s["id"], len(d)))
                if _label_words(s.get("label", "")) > 5:
                    errs.append("%s:signal.%s: label has more than 5 words" % (name, s["id"]))
        if obj.get("leave_out_fallback_options"):
            check_group("%s:leave_out_fallback" % name, None, None, obj["leave_out_fallback_options"], True, True, errs)
            count += len(obj["leave_out_fallback_options"])
    return errs, count


def cmd_check_options(args):
    errs, count = [], 0
    if args.all:
        files = sorted(QUESTION_DIR.glob("*.json")) + sorted(PACK_DIR.glob("*.json"))
        for f in files:
            e, c = options_in_file(f)
            errs += e
            count += c
        what = "%d files" % len(files)
    else:
        src = args.file or "-"
        if src == "-":
            obj = json.load(sys.stdin)
        else:
            obj = read_json(src)
            if "questions" not in obj and not isinstance(obj, list) and ("quick_fallback" in obj or "facets" in obj):
                e, c = options_in_file(src)
                errs += e
                count += c
                obj = None
        if obj is not None:
            qs = obj if isinstance(obj, list) else obj.get("questions", [])
            for i, q in enumerate(qs):
                gid = "q%d(%s)" % (i + 1, q.get("header", "?"))
                opts = q.get("options", [])
                check_group(gid, q.get("header"), q.get("question"), opts, q.get("multiSelect", q.get("multi_select", False)), True, errs)
                count += len(opts)
        what = src
    if errs:
        for e in errs:
            print("FAIL " + e)
        print("check-options: %d problems in %s" % (len(errs), what))
        return 1
    print("check-options OK: %d option descriptions checked in %s, all 200-300 characters, labels 5 words or fewer, 2-4 options per question" % (count, what))
    return 0


# --------------------------------------------------------------------------
# template engine
# --------------------------------------------------------------------------
TAG = re.compile(r"\{\{\s*(.*?)\s*\}\}")
STANDALONE = re.compile(r"^[ \t]*(\{\{\s*(?:#if|#each|else|/if|/each)[^}]*\}\})[ \t]*\n", re.M)


def parse_template(text):
    text = STANDALONE.sub(lambda m: m.group(1), text)
    pos = 0
    root = []
    stack = [(root, None)]
    for m in TAG.finditer(text):
        if m.start() > pos:
            stack[-1][0].append(("text", text[pos:m.start()]))
        pos = m.end()
        tag = m.group(1)
        if tag.startswith("#if "):
            node = ["if", tag[4:].strip(), [], []]
            stack[-1][0].append(node)
            stack.append((node[2], node))
        elif tag == "else":
            node = stack[-1][1]
            stack[-1] = (node[3], node)
        elif tag == "/if" or tag == "/each":
            stack.pop()
        elif tag.startswith("#each "):
            node = ["each", tag[6:].strip(), []]
            stack[-1][0].append(node)
            stack.append((node[2], node))
        elif tag.startswith("json "):
            stack[-1][0].append(("json", tag[5:].strip()))
        else:
            stack[-1][0].append(("var", tag))
    if pos < len(text):
        stack[-1][0].append(("text", text[pos:]))
    return root


def lookup(scopes, expr):
    expr = expr.strip()
    if expr == ".":
        return scopes[-1].get(".") if isinstance(scopes[-1], dict) else scopes[-1]
    first = expr.split(".")[0]
    if first.startswith("render_"):
        return scopes[0].get("v", {}).get(expr)
    for sc in reversed(scopes):
        if isinstance(sc, dict) and first in sc:
            return get(sc, expr)
    return None


def truthy(v):
    return v not in (None, False, "", [], {}, 0)


def eval_cond(scopes, cond):
    m = re.match(r"^(.+?)\s*(==|!=)\s*(.+)$", cond)
    if m:
        lhs = lookup(scopes, m.group(1))
        rhs = m.group(3).strip().strip("'\"")
        eq = (str(lhs) if lhs is not None else "") == rhs
        return eq if m.group(2) == "==" else not eq
    if cond.startswith("not "):
        return not truthy(lookup(scopes, cond[4:]))
    return truthy(lookup(scopes, cond))


def pretty_json(v):
    if isinstance(v, dict) and v:
        lines = []
        for k, x in v.items():
            lines.append("  %s: %s" % (json.dumps(k), json.dumps(x, ensure_ascii=False)))
        return "{\n" + ",\n".join(lines) + "\n}"
    return json.dumps(v, ensure_ascii=False)


def render_nodes(nodes, scopes):
    out = []
    for n in nodes:
        k = n[0]
        if k == "text":
            out.append(n[1])
        elif k == "var":
            v = lookup(scopes, n[1])
            out.append("" if v is None else (", ".join(str(x) for x in v) if isinstance(v, list) else str(v)))
        elif k == "json":
            out.append(pretty_json(lookup(scopes, n[1])))
        elif k == "if":
            out.append(render_nodes(n[2] if eval_cond(scopes, n[1]) else n[3], scopes))
        elif k == "each":
            items = lookup(scopes, n[1]) or []
            for it in items:
                sc = dict(it) if isinstance(it, dict) else {}
                sc["."] = it
                out.append(render_nodes(n[2], scopes + [sc]))
    return "".join(out)


def render_template(text, ctx):
    return render_nodes(parse_template(text), [ctx])


# --------------------------------------------------------------------------
# view model for the brief and run prompt
# --------------------------------------------------------------------------
REGION_DISPLAY = {"GLOBAL": "Global", "NA": "North America", "LATAM": "LATAM", "EU": "Europe", "MEA": "MEA", "SEA": "Southeast Asia", "APAC_REST": "Rest of APAC"}


def load_local(path):
    if not path:
        return None
    return read_json(path)


def build_view(profile, local):
    g = lambda p, d=None: get(profile, p, d)  # noqa: E731
    pack = load_pack(g("meta.pack.id", "generic"))
    v = {}
    ov = derive_overrides(profile)
    sections = set(o["section"] for o in ov)
    v["new_brand"] = g("meta.version") == 1 and g("meta.status") == "draft"
    v["people_overridden"] = "PEOPLE" in sections
    v["segments_overridden"] = "SEGMENTS AND CAMPAIGNS" in sections
    v["emails_overridden"] = "EMAILS" in sections
    # proof
    pr = g("messaging.proof", {}) or {}
    items = ["%s (%s)" % (i["text"], i["url"]) for i in pr.get("items", []) or []]
    if pr.get("policy") == "lookalike_source":
        ls = pr.get("lookalike_source", {})
        v["render_proof"] = "Lookalike source: %s. %s" % (ls.get("url", ""), ls.get("use") or "Point to lookalikes only; no company names in the emails.") + (" Facts: " + "; ".join(items) + "." if items else "")
    elif items:
        v["render_proof"] = "; ".join(items) + ". Use only these."
    else:
        v["render_proof"] = "None on file. Write without proof rather than inventing it."
    pm = g("messaging.promo", {}) or {}
    if pm.get("status") == "active":
        v["render_promo"] = "%s (pre-check: %s; the email skill has the final word)" % (pm.get("text"), pm.get("precheck", "pass"))
    elif pm.get("status") == "needs_approved_line":
        v["render_promo"] = "Held back. '%s' needs an approved line from the sales lead; leave it out of the emails until then." % pm.get("text", "")
    else:
        v["render_promo"] = "None"
    # targeting
    custom = g("targeting.segment_labels", {}) or {}
    seg_labels = lambda ids: [custom.get(s) or (pack_segment(pack, s) or {"label": s})["label"] for s in ids]  # noqa: E731
    v["secondary_labels"] = "; ".join(seg_labels(g("targeting.secondary.segments", []) or []))
    lo = g("targeting.leave_outs", [])
    known = {}
    for p in [pack, load_pack("generic")]:
        if p:
            for l in p.get("leave_outs", []):
                known.setdefault(l["id"], l["label"])
    v["leave_out_labels"] = "none" if lo == "none" or not lo else "; ".join(known.get(x, x) for x in lo)
    inc = g("targeting.regions.include", [])
    v["regions_label"] = ", ".join(REGION_DISPLAY.get(x, x) for x in inc)
    excl, hard = excluded_countries(profile)
    v["excluded_countries"] = ", ".join(excl)
    ct = g("exclusions.country_tiers", {}) or {}
    entries = {e["id"]: e for e in data("exclusions.json")["entries"]}
    tv = [entries.get(e["id"], {}).get("short", e["id"]) for tier in ("hard", "soft_applied") for e in ct.get(tier, []) or [] if e.get("status") == "to_verify"]
    v["to_verify_names"] = join_and(tv)
    v["soft_lifted_lines"] = "; ".join("%s (%s, %s)" % (", ".join(l["countries"]), l["reason"], l["date"] if l["scope"] == "profile" else "this run only") for l in ct.get("soft_lifted", []) or [])
    rules = g("exclusions.consent.rules", {}) or {}
    v["consent_lines"] = "\n".join("  - " + r["line"] for r in rules.values())
    co = g("exclusions.companies", {}) or {}
    names = (co.get("domains") or []) + (co.get("names") or []) + (co.get("categories") or [])
    v["companies_or_none"] = ", ".join(names) if names else "none"
    sr = g("targeting.split_rule", {}) or {}
    v["split_axis"] = {"region": "region", "buyer_type": "buyer type", "tighten": "tightened filters"}.get(sr.get("by"), sr.get("by", ""))
    v["split_labels"] = ", ".join(sr.get("labels", []) or [])
    v["split_over"] = sr.get("when_companies_over", "")
    # people
    pe = g("people", {})
    mode = pe.get("categories_mode")
    ladder = None
    if pack:
        for l in pack.get("role_ladders", []):
            if l["id"] == pe.get("ladder"):
                ladder = l
    lab = ladder["label"] if ladder else ", ".join(t["label"] for t in pe.get("priority_order", [])[:3])
    nc = ", ".join(pe.get("never_contact", []))
    if mode == "replace":
        v["render_categories"] = "Contact: %s. This replaces the default categories and the default 'never contacted' list for this run. Still skip: %s." % (lab, nc)
    elif mode == "extend":
        v["render_categories"] = "Contact the default categories and also: %s. Still skip: %s." % (lab, nc)
    elif mode == "order_change":
        v["render_categories"] = "Contact the default categories, in the order below. This changes the engine's order for this run. Still skip: %s." % nc
    else:
        v["render_categories"] = "Contact the default categories (defaults.md section 1). Still skip: %s." % nc
    fb = pe.get("fallback")
    if isinstance(fb, dict):
        below = fb.get("when_company_employees_below")
        upto = fb.get("up_to", 1)
        who = ("one person: %s" % join_or(fb.get("take", []))) if upto == 1 else ("up to %d people: %s" % (upto, join_or(fb.get("take", []))))
        v["fallback_text"] = "%s with none of these, take %s." % ("At a company under %d people" % below if below else "At any company", who)
    else:
        v["fallback_text"] = ""
    mx = pe.get("max_per_company", 3)
    v["router_note"] = ("The email skill's router says at most 2 contacts per company per sequence; this profile says %d. Show me that conflict in the pre-run checks and keep %d unless I say otherwise." % (mx, mx)) if mx > 2 else ""
    # segments
    sg = g("segments", {})
    run = g("run", {})
    units = sg.get("units", [])
    v["segment_units"] = ", ".join(REGION_DISPLAY.get(u, u) if sg.get("basis") == "region" else u for u in units)
    v["merge_target_text"] = {"nearest_timezone": "the nearest timezone", "closest_type": "the closest type", "engine_default": "the engine's default merge"}.get(get(sg, "merge.into"), "the nearest segment")
    pat = run.get("campaign_name_pattern", "")
    first_unit = units[0] if units else "<Segment>"
    v["campaign_name_example"] = pat.replace("{list_name}", run.get("list_name", "<List>")).replace("{brand}", g("brand.name", "<Brand>")).replace("{segment}", {"region": "<Region>", "buyer_type": "<Buyer type>"}.get(sg.get("basis"), first_unit))
    # messaging
    pains = g("messaging.pains", []) or []
    v["pains_lines"] = "; ".join("%s: %s" % (seg_labels([p["segment"]])[0], p["text"].rstrip(".")) for p in pains) + ("." if pains else "")
    cta = g("messaging.cta", {}) or {}
    t = cta.get("type")
    if t == "reply" or not cta.get("url"):
        v["render_cta"] = "ask for a short reply, no link"
    else:
        what = {"form": "fill in the form", "call": "book a call", "demo": "book a demo"}.get(t, t)
        v["render_cta"] = "%s at %s, in email %s. %s" % (what, cta["url"], join_and([str(i) for i in cta.get("in_emails", [])]) or "all", cta.get("email_skill_note", ""))
        if cta.get("must_be_live"):
            v["render_cta"] += " The page must be live before any start is offered."
    w = run.get("waves", {}) or {}
    if w.get("enabled"):
        bl = (run.get("blackouts") or [{}])[w.get("blackout_index", 0) or 0]
        wa, wb = w.get("wave_a", {}), w.get("wave_b", {})
        v["render_waves"] = ("No email from %s to %s. Wave A: email 1 before %s, later emails not before %s. Wave B: separate campaigns%s from %s, delays %s. "
                             "Show me the wave A count (%s) and a day-by-day calendar before loading.") % (
            bl.get("from"), bl.get("to"), wa.get("email_1_before", bl.get("from")), wa.get("later_emails_not_before", ""), wb.get("name_suffix", "") and ' named with "%s"' % wb["name_suffix"], wb.get("email_1_from", ""), wb.get("delays_days", ""), w.get("capacity_rule", ""))
    else:
        v["render_waves"] = ""
    # sending
    cc = run.get("credit_cap", {})
    v["render_above_cap"] = {
        "split_by_region_and_ask_each": "If the list needs more, split it by region and ask me for an allowance for each part, with the number.",
        "split_by_type_and_ask_each": "If the list needs more, split it by buyer type and ask me for an allowance for each part, with the number.",
        "stop_and_ask": "If the list needs more, stop and ask me.",
    }.get(cc.get("above_cap"), "") + " Every spend still needs my named yes."
    senders = run.get("senders")
    lsend = (local or {}).get("senders", {}) if local else {}
    if senders == "from_mailbox_signatures":
        v["render_senders"] = "the signature of each attached mailbox"
        v["render_mailboxes"] = "each mailbox on the brand domain, as found in Smartlead"
        v["gates"] = []
    else:
        parts, boxes = [], []
        for s in senders or []:
            ref = s["ref"]
            ls = lsend.get(ref)
            if ls and not str(ls.get("mailbox", "")).startswith("[FILL"):
                parts.append("%s, %s (%s)" % (ls.get("name", ref), s["title"], ls["mailbox"]))
                boxes.append(ls["mailbox"])
            else:
                parts.append("%s, %s [FILL IN: %s name and mailbox in local.json]" % (ref, s["title"], ref))
                boxes.append("[FILL IN: %s mailbox]" % ref)
        v["render_senders"] = "; ".join(parts)
        v["render_mailboxes"] = ", ".join(boxes)
        gates = []
        for gt in run.get("mailbox_gates", []) or []:
            ls = lsend.get(gt["ref"], {})
            box = ls.get("mailbox") if ls and not str(ls.get("mailbox", "")).startswith("[FILL") else "%s's mailbox [FILL IN: %s mailbox]" % (gt["ref"], gt["ref"])
            gates.append({"mailbox": box, "not_before": gt["not_before"]})
        v["gates"] = gates
    tm = run.get("timing", {})
    days = tm.get("days", [])
    v["days_label"] = "Monday to Friday" if days == ["Mon", "Tue", "Wed", "Thu", "Fri"] else ", ".join(days)
    tr = (local or {}).get("test_recipients") if local else None
    if tr:
        v["test_recipients"] = ", ".join(tr)
    elif run.get("test_recipients_ref"):
        v["test_recipients"] = "[FILL IN: test recipients from local.json]"
    else:
        v["test_recipients"] = ""
    pcs = []
    for pc in get(run, "start.preconditions", []) or []:
        if pc["check"] == "mailboxes_ready":
            pcs.append("every attached mailbox passes the ready check (warmup on, reputation 95 or more, 14 days or more, connects)")
        elif pc["check"] == "url_live":
            pcs.append("%s loads%s" % (pc.get("url", "the CTA page"), " and its form works" if pc.get("needs_working_form") else ""))
        elif pc["check"] == "date_reached":
            pcs.append("the start date has been reached")
    v["render_preconditions"] = "; ".join(pcs)
    st = get(run, "start.when")
    v["render_start"] = {"asap_after_checks": "as soon as the checks pass (tell me when they do)", "date_after_checks": "not before %s, and only once the checks pass" % get(run, "start.date", ""), "hold": "not yet; hold until I say"}.get(st, "")
    v["region_split_summary"] = "; ".join("%s: %d countries" % (k, len(x)) for k, x in (g("apollo.region_splits", {}) or {}).items())
    v["post_filter_lines"] = "\n".join("- %s: %s" % (p["param"], p["instruction"]) for p in g("apollo.post_filters", []) or [])
    sec = g("targeting.secondary.status")
    v["has_secondary"] = sec == "proposed" and bool(g("targeting.secondary.segments"))
    soft_only = [c for c in excl if c not in hard]
    v["render_hard_countries"] = ", ".join(hard)
    v["render_soft_countries"] = ", ".join(soft_only) if soft_only else "none"
    v["render_segment_units"] = v["segment_units"]
    v["render_merge_target"] = v["merge_target_text"]
    v["render_campaign_name"] = v["campaign_name_example"]
    v["render_pains"] = v["pains_lines"]
    v["render_region_split_summary"] = v["region_split_summary"]
    v["render_post_filters"] = v["post_filter_lines"]
    return v


def build_ctx(profile, local=None):
    ctx = copy.deepcopy(profile)
    ctx["meta"]["engine_overrides"] = derive_overrides(profile)
    ctx["meta"]["open_items"] = derive_open_items(profile)
    s = score(profile)
    ctx["meta"]["completeness"] = {"v3_bar": s["v3_bar"], "extras": s["extras"], "label": s["label"], "missing": s["missing"], "checked": s["checked"]}
    ctx["score_line"] = score_line(s)
    ctx["v"] = build_view(profile, local)
    ctx["v"].update({k: x for k, x in ctx["v"].items()})
    for k in ("new_brand", "people_overridden", "segments_overridden", "emails_overridden", "has_secondary"):
        ctx[k] = ctx["v"][k]
    for k in ("secondary_labels", "leave_out_labels", "regions_label", "test_recipients", "router_note"):
        ctx[k] = ctx["v"][k]
    ctx["today"] = today().isoformat()
    ctx["pack_name"] = (load_pack(get(profile, "meta.pack.id", "generic")) or {}).get("name", "")
    ctx["engine_default_version"] = data("engine-defaults.json")["defaults_version"]
    # brief extras
    ctx["apollo_table"] = apollo_table(profile)
    ctx["defaults_rows"] = defaults_rows(profile)
    ctx["sources_lines"] = sources_lines(profile)
    ov = []
    for o in ctx["meta"]["engine_overrides"]:
        ov.append(dict(o, engine_note_text=(" Note: %s." % o["engine_note"]) if o.get("engine_note") else ""))
    ctx["overrides_view"] = ov
    return ctx


def apollo_table(profile):
    rows = []
    cs = get(profile, "apollo.company_search", {}) or {}
    ps = get(profile, "apollo.people_search", {}) or {}
    for k, val in cs.items():
        if k == "organization_not_locations":
            val = "%d countries (see profile.json)" % len(val)
        rows.append(("company: " + k, val))
    for k, val in ps.items():
        if k == "person_not_locations":
            val = "%d countries (same as company)" % len(val)
        if k in ("person_titles",):
            val = "%d titles (see profile.json)" % len(val)
        rows.append(("people: " + k, val))
    out = ["| Parameter | Value |", "|---|---|"]
    for k, val in rows:
        s = ", ".join(str(x) for x in val) if isinstance(val, list) else str(val)
        if val == []:
            s = "(empty: every country except the excluded ones)"
        if len(s) > 160:
            s = s[:157] + "..."
        out.append("| `%s` | %s |" % (k, s.replace("|", "/")))
    return "\n".join(out)


def defaults_rows(profile):
    m = get(profile, "meta.mode_last_used")
    if m not in ("quick", "import"):
        return ""
    p = QUESTION_DIR / "defaults-screen.json"
    if not p.exists():
        return ""
    rows = read_json(p)["rows"]
    out = ["| Field | Default | From |", "|---|---|---|"]
    for r in rows:
        out.append("| %s | %s | %s |" % (r["field"], r["default"].replace("|", "/"), r["from"]))
    return "\n".join(out)


def sources_lines(profile):
    out = []
    for i in get(profile, "messaging.proof.items", []) or []:
        out.append("- %s: %s" % (i["text"], i["url"]))
    ls = get(profile, "messaging.proof.lookalike_source.url")
    if ls:
        out.append("- Lookalike source: %s" % ls)
    if get(profile, "messaging.cta.url"):
        out.append("- CTA page: %s (%s at save)" % (get(profile, "messaging.cta.url"), get(profile, "messaging.cta.status_at_save", "n/a")))
    for k, d in (get(profile, "meta.data_versions", {}) or {}).items():
        out.append("- Data %s as of %s" % (k, d))
    out.append("- Exclusion data as of %s (data/exclusions.json); regions as of %s" % (get(profile, "exclusions.country_tiers.data_as_of"), data("regions.json")["as_of"]))
    return "\n".join(out)


def render_changelog(profile):
    tmpl = (TEMPLATE_DIR / "changelog-entry.md.tmpl").read_text(encoding="utf-8")
    parts = ["# %s ICP changelog\n" % get(profile, "brand.name", "Brand")]
    for e in sorted(get(profile, "meta.changelog", []), key=lambda x: -x["version"]):
        ctx = copy.deepcopy(e)
        ctx["held_text"] = "; ".join(e.get("held", []) or []) or "none"
        ctx["inputs_text"] = "; ".join(e.get("inputs", []) or []) or "none recorded"
        ctx["review_by_text"] = e.get("review_by", "not set")
        ch = []
        for c in e.get("changes", []):
            ch.append({"path": c.get("path"), "from": json.dumps(c["from"], ensure_ascii=False) if isinstance(c.get("from"), (dict, list)) else c.get("from", "(new)"),
                       "to": json.dumps(c["to"], ensure_ascii=False) if isinstance(c.get("to"), (dict, list)) else c.get("to"), "reason": c.get("reason")})
        ctx["changes"] = ch
        parts.append(render_template(tmpl, ctx))
    return "\n".join(parts)


def cmd_render(args):
    profile = read_json(args.profile)
    s = score(profile)
    out_dir = Path(args.out) if args.out else Path(args.profile).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)
    local = load_local(args.local)
    if local is not None:
        lschema = read_json(SCHEMA_DIR / "local.schema.json")
        le = schema_check(local, lschema, lschema, "local")
        if le:
            fail("local.json is not valid:\n" + "\n".join(le))
    files = {}
    brief_t = (TEMPLATE_DIR / "brief.md.tmpl").read_text(encoding="utf-8")
    run_t = (TEMPLATE_DIR / "run-prompt.md.tmpl").read_text(encoding="utf-8")
    ctx = build_ctx(profile, None)
    files["brief.md"] = render_template(brief_t, ctx)
    files["run-prompt.md"] = render_template(run_t, ctx)
    files["CHANGELOG.md"] = render_changelog(profile)
    if local is not None:
        files["run-prompt.local.md"] = render_template(run_t, build_ctx(profile, local))
    names = {c["id"]: c["check"] for c in data("completeness.json")["checks"]}
    banner = ""
    if s["blockers_failed"]:
        banner = "> DRAFT: do not run; these checks fail: %s\n\n" % ", ".join(names[m].lower() for m in s["blockers_failed"])
    elif get(profile, "meta.status") == "draft":
        banner = "> DRAFT: do not run; this profile is a draft until the rep approves it.\n\n"
    if banner:
        for k in ("run-prompt.md", "run-prompt.local.md"):
            if k in files:
                files[k] = banner + files[k]
    stale = []
    for name, text in files.items():
        p = out_dir / name
        if args.check:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                stale.append(name)
        else:
            p.write_text(text, encoding="utf-8")
            print("wrote %s" % p)
    if args.check:
        if stale:
            print("stale: " + ", ".join(stale))
            return 1
        print("rendered files are up to date")
        return 0
    print(score_line(s))
    return 1 if s["blockers_failed"] else 0


# --------------------------------------------------------------------------
# tier a company CSV
# --------------------------------------------------------------------------
def _range_of(s):
    m = re.match(r"^\s*(\d+)\s*[,\-]\s*(\d*)\s*$", (s or "").replace(" to ", ","))
    if not m:
        return None
    return int(m.group(1)), (int(m.group(2)) if m.group(2) else 10 ** 9)


def cmd_tier(args):
    profile = read_json(args.profile)
    sc = data("scoring.json")
    w = sc["weights"]
    pack = load_pack(get(profile, "meta.pack.id", "generic"))
    excl, _hard = excluded_countries(profile)
    excl_l = set(c.lower() for c in excl)
    inc = get(profile, "targeting.regions.include", [])
    labels = data("regions.json")["labels_order"] if "GLOBAL" in inc else inc
    in_region = set()
    for l in labels:
        in_region |= set(c.lower() for c in expand_region(l))
    primary_kw = [k.lower() for k in get(profile, "apollo.company_search.q_organization_keyword_tags", [])]
    lo_phr, _ = leave_out_phrases(profile, pack)
    lo_phr = [p.lower() for p in lo_phr]
    my_doms = set(d.lower() for d in (get(profile, "exclusions.companies.domains", []) or []) + [domain_of(get(profile, "brand.website", ""))])
    BIG = 10 ** 9
    tup = lambda b: (band_tuple(b)[0], BIG if band_tuple(b)[1] is None else band_tuple(b)[1])  # noqa: E731
    ranges = [tup(r) for r in get(profile, "apollo.company_search.organization_num_employees_ranges", [])]
    bands = [tup(b) for b in data("engine-defaults.json")["size_bands"]]
    signals = get(profile, "targeting.signals", "none")
    sec_ids = set(get(profile, "targeting.secondary.segments", []) or [])
    sec_on = get(profile, "targeting.secondary.status") in ("proposed", "accepted")
    td = today()
    path = Path(args.csv)
    out_path = Path(str(path) + ".tiered.csv")
    with open(str(path), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    counts = {"A": 0, "B": 0, "C": 0, "out": 0, "X": 0}
    out_rows = []
    for r in rows:
        low = lambda k: (r.get(k) or "").lower()  # noqa: E731
        reason = []
        # disqualifiers
        country = low("country")
        text = " ".join([low("name"), low("keywords"), low("industry")])
        x = None
        if country and country in excl_l:
            x = "country excluded: %s" % r.get("country")
        elif any(p in text for p in lo_phr):
            x = "leave-out phrase match"
        elif domain_of(low("domain")) in my_doms and low("domain"):
            x = "company or domain exclusion"
        elif low("other_brand_contacted") in ("1", "true", "yes"):
            x = "another brand has contacted it"
        if x:
            counts["X"] += 1
            r.update({"fit": "", "timing": "", "tier": "X", "reason": x})
            out_rows.append(r)
            continue
        ms = low("matched_search")
        kwhits = sum(1 for k in primary_kw if k in low("keywords"))
        if ms == "primary" or kwhits >= 2:
            buyer = w["buyer_primary"]
            reason.append("primary buyer")
        elif ms.startswith("secondary:") and sec_on and (ms.split(":", 1)[1] in sec_ids):
            buyer = w["buyer_secondary"]
            reason.append("secondary buyer")
        else:
            buyer = 0
        rg = _range_of(r.get("size_range", ""))
        size = 0
        if rg:
            inside = any(rg[0] >= a and rg[1] <= b for a, b in ranges) or any(a <= rg[0] <= b for a, b in ranges)
            if inside:
                size = w["size_inside"]
            else:
                def bi(rr):
                    for i, b in enumerate(bands):
                        if rr[0] >= b[0] and rr[0] <= b[1]:
                            return i
                    return None
                a = bi(rg)
                ins = [i for i in (bi(x) for x in ranges) if i is not None]
                if a is not None and ins and min(abs(a - i) for i in ins) == 1:
                    size = w["size_adjacent"]
        if country:
            region = w["region"] if country in in_region else 0
        else:
            region = w["region"]
        timing = 0
        live = []
        if signals != "none" and pack:
            for sid in signals:
                spec = next((s for s in pack.get("signals", []) if s["id"] == sid), None)
                if not spec:
                    continue
                if sid == "recent_funding" and r.get("latest_funding_date"):
                    try:
                        d = dt.date.fromisoformat(r["latest_funding_date"][:10])
                        if (td - d).days <= (spec.get("recency_days") or 365):
                            live.append(sid)
                    except ValueError:
                        pass
                elif sid.startswith("hiring") and r.get("job_titles"):
                    terms = [t.lower() for t in spec["apollo"].get("q_organization_job_titles", [])] if isinstance(spec["apollo"].get("q_organization_job_titles"), list) else []
                    if any(t in low("job_titles") for t in terms):
                        live.append(sid)
                elif sid == "crypto_checkout_tech" and ("bitpay" in low("keywords") or "coinbase" in low("keywords")):
                    live.append(sid)
        if live:
            timing = w["timing_first"] + (w["timing_second"] if len(live) > 1 else 0)
            reason.append("signal: " + "+".join(live))
        fit = buyer + size + region
        if fit >= sc["tiers"]["A"]["fit_min"] and timing >= sc["tiers"]["A"]["timing_min"]:
            tier = "A"
        elif fit >= sc["tiers"]["B"]["fit_min"]:
            tier = "B"
        elif fit >= sc["tiers"]["C"]["fit_min"]:
            tier = "C"
        else:
            tier = "out"
            reason.append("fit below %d" % sc["tiers"]["C"]["fit_min"])
        counts[tier] += 1
        r.update({"fit": fit, "timing": timing, "tier": tier, "reason": "; ".join(reason)})
        out_rows.append(r)
    fields = list(rows[0].keys()) if rows else []
    for extra in ("fit", "timing", "tier", "reason"):
        if extra not in fields:
            fields.append(extra)
    with open(str(out_path), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=fields)
        wr.writeheader()
        wr.writerows(out_rows)
    total = len(out_rows)
    print("Tiered %d companies -> %s (keep it in gtm-runs, never in git)" % (total, out_path))
    print("A %d | B %d | C %d | out %d | X (disqualified) %d" % (counts["A"], counts["B"], counts["C"], counts["out"], counts["X"]))
    if signals == "none":
        print(sc["no_timing_note"])
    elif counts["A"] == 0:
        print("No live signals found in the CSV: " + sc["no_timing_note"])
    keep = counts["A"] + counts["B"] + counts["C"]
    if keep and counts["C"] / float(keep) > sc["tiers"]["C"]["max_share_of_run"]:
        print("Tier C is %.0f%% of the sendable list; keep it to 20%% at most, in its own campaign labelled test." % (100.0 * counts["C"] / keep))
    return 0


# --------------------------------------------------------------------------
# bump
# --------------------------------------------------------------------------
def cmd_bump(args):
    profile = read_json(args.profile)
    meta = profile["meta"]
    v = meta["version"] + 1
    td = today()
    changes = []
    for c in args.change or []:
        parts = c.split("|", 3)
        if len(parts) != 4:
            fail("--change must be path|from|to|reason (separator is a vertical bar), got %r" % c)
        changes.append({"path": parts[0], "from": parts[1], "to": parts[2], "reason": parts[3]})
    if args.review_by:
        rb = args.review_by
    else:
        if args.review == "monthly":
            rb = (td + dt.timedelta(days=30)).isoformat()
        elif args.review == "quarterly":
            rb = (td + dt.timedelta(days=90)).isoformat()
        else:
            last = args.last_email
            if last:
                d = dt.date.fromisoformat(last)
            else:
                span = sum(get(profile, "messaging.sequence.delays_days", [0]) or [0])
                w = get(profile, "run.waves", {}) or {}
                if w.get("enabled") and get(w, "wave_b.email_1_from"):
                    d = dt.date.fromisoformat(w["wave_b"]["email_1_from"]) + dt.timedelta(days=span)
                else:
                    d = td + dt.timedelta(days=span)
            rb = (d + dt.timedelta(days=14)).isoformat()
    entry = {"version": v, "date": td.isoformat(), "mode": args.mode, "why": args.why, "changes": changes, "held": args.held or [], "inputs": args.inputs or [], "review_by": rb}
    meta["version"] = v
    meta["updated"] = td.isoformat()
    meta["review_by"] = rb
    meta["mode_last_used"] = args.mode
    if args.status:
        meta["status"] = args.status
    meta.setdefault("changelog", []).append(entry)
    write_json(args.profile, profile)
    print("bumped to v%d (review by %s). Run refresh, then render." % (v, rb))
    return 0


# --------------------------------------------------------------------------
# init: a new profile with every default filled in
# --------------------------------------------------------------------------
def default_profile(name, website, pack_id):
    ed = data("engine-defaults.json")
    ex = data("exclusions.json")
    cons = data("consent.json")
    td = today().isoformat()
    slug = re.sub(r"[^a-z0-9]", "", name.lower())
    dom = domain_of(website)
    pack = load_pack(pack_id) or load_pack("generic")
    hard, soft = [], []
    for e in ex["entries"]:
        if not e["countries"]:
            continue
        te = {"id": e["id"], "countries": e["countries"], "status": e["status"], "basis": e["basis"], "review_by": e["review_by"]}
        (hard if e["tier"] == "hard" else soft).append(te)
    for e in soft:
        if e["status"] not in ("verified", "to_verify"):
            e["status"] = "to_verify"
    span = sum(ed["delays_days"])
    review = (today() + dt.timedelta(days=span + 14)).isoformat()
    prof = {
        "$schema": "../../skills/icp-builder/schema/profile.schema.json",
        "meta": {
            "profile_id": slug, "version": 1, "status": "draft", "mode_last_used": "quick", "created": td, "updated": td,
            "pack": {"id": pack["id"], "version": pack["version"]}, "engine_defaults_version": ed["defaults_version"],
            "data_versions": {"exclusions": ex["as_of"], "regions": data("regions.json")["as_of"], "consent": cons["as_of"]},
            "evidence_level": "hypothesis", "success_metric": "positive_and_meetings", "review_by": review,
            "engine_overrides": [], "open_items": [],
            "changelog": [{"version": 1, "date": td, "mode": "quick", "why": "First profile, from the defaults screen.", "changes": [{"path": "*", "to": "quick setup", "reason": "first profile"}], "inputs": [], "review_by": review}],
            "source_answers": [],
        },
        "brand": {"name": name, "slug": slug, "website": website, "what_it_does": "TODO: what the brand does (from the site)", "lead_feature": "TODO: feature to lead with", "outreach_type": "other", "email_skill_status": "unknown"},
        "targeting": {
            "primary": {"label": "TODO: primary buyer group", "segments": ["TODO"], "as_one_group": True},
            "secondary": {"status": "proposed", "segments": []},
            "leave_outs": "none",
            "size": {"label": "11 to 200 employees", "min": 11, "max": 200},
            "regions": {"basis": "hq", "include": ["GLOBAL"], "note": "Apollo has no registration country; tell the rep if a better field is found."},
            "split_rule": {"when_companies_over": 500, "by": "region", "labels": data("regions.json")["labels_order"], "show_counts_before_people": True},
            "signals": "none", "manual_checks": [],
        },
        "apollo": {"company_search": {"q_organization_keyword_tags": ["a", "b", "c"], "organization_num_employees_ranges": ["11,49"], "organization_not_locations": []}, "people_search": {"person_titles": ["TODO"], "include_similar_titles": False, "person_seniorities": []}, "region_splits": {}, "param_checks": {}, "post_filters": []},
        "people": {
            "ladder": "TODO", "categories_mode": "engine_default", "priority_order": [{"rank": 1, "label": "TODO", "titles": ["TODO"]}],
            "max_per_company": ed["max_per_company"], "include_similar_titles": False,
            "fallback": {"when": "no_priority_match", "when_company_employees_below": 50, "take": ["Founder", "Co-Founder", "CEO"], "up_to": 1},
            "never_contact": list(ed["never_contact"]), "email_rules": dict(ed["email_rules"]),
        },
        "exclusions": {
            "country_tiers": {"data_as_of": ex["as_of"], "hard": hard, "soft_applied": soft, "soft_lifted": [], "extra": []},
            "consent": {"rules": {k: {kk: vv for kk, vv in r.items() if kk in ("status", "line", "counsel_flag_over_leads")} for k, r in cons["rules"].items()},
                        "li_note": "TODO: legitimate interest note (purpose, necessity, balance)"},
            "companies": {"decision": "none", "domains": [dom] if dom else []},
            "contact_history": {"skip": list(ed["skip_contacted"]), "one_brand_per_company": True},
            "screening_note": [e for e in ex["entries"] if e["id"] == "sdn_screening"][0]["brief_line"],
        },
        "segments": {"basis": ed["segment_basis"], "units": ["finance", "leadership", "tech"], "merge": {"min_leads": ed["segment_merge_below"], "into": "engine_default", "tell_rep": True}, "campaign_per_segment": True},
        "messaging": {
            "pains": [], "proof": {"policy": "sourced_only", "items": [], "if_none": "write_without_proof"}, "promo": {"status": "none"},
            "claims_notes": list(pack.get("claims_notes", [])), "cta": {"type": "reply", "in_emails": [], "must_be_live": False},
            "sequence": {"emails": ed["emails_per_campaign"], "delays_days": list(ed["delays_days"]), "angles": "email_skill",
                         "email_plan": [{"n": 1, "angle": "Lead with the feature"}, {"n": 2, "angle": "A different angle, from the email skill's rotation", "thread": True}, {"n": 3, "angle": "A third angle, from the email skill's rotation", "thread": True}]},
            "sign_off": "%signature%", "language": "English",
        },
        "run": {
            "list_name": "TODO: list name", "real_run": False, "campaign_name_pattern": "{list_name} | TEST | {brand} | {segment}",
            "credit_cap": {"total": 500, "above_cap": "split_by_region_and_ask_each"},
            "mailboxes": {"domain": dom, "only_this_domain": True, "source": "smartlead_at_step_8", "confirm_in_smartlead": True, "check_signature_name_title": True, "shared_across_campaigns": True},
            "senders": "from_mailbox_signatures", "mailbox_gates": [], "per_mailbox_per_day": ed["per_mailbox_per_day"],
            "timing": {"window": "09:00-18:00", "days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "timezone": "segment_region", "mixed_region_timezone": "UTC+01:00", "confirm_timezones_with_rep": True},
            "blackouts": [], "waves": {"enabled": False},
            "start": {"when": "asap_after_checks", "preconditions": [{"check": "mailboxes_ready"}], "never_start_without_rep": True},
            "order": "primary first, then secondaries if accepted",
        },
    }
    return prof


def first_weekday_after(d):
    d = d + dt.timedelta(days=1)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def apply_default_waves(profile):
    """If the run overlaps a blackout window, set run.blackouts and run.waves (waves rule, data/blackouts.json). Returns a note."""
    ovl = [o for o in overlap_with_blackouts(profile) if o[0] != "profile"]
    run = profile["run"]
    if not ovl:
        return "no blackout overlap"
    if run.get("waves", {}).get("enabled"):
        return "waves already set"
    wid, f, t = ovl[0]
    after = first_weekday_after(t)
    run["blackouts"] = [b for b in run.get("blackouts", []) if b.get("from") != f.isoformat()] + [{"from": f.isoformat(), "to": t.isoformat(), "reason": "year-end holidays" if wid == "year_end" else wid}]
    idx = len(run["blackouts"]) - 1
    delays = get(profile, "messaging.sequence.delays_days", [0])
    run["waves"] = {
        "enabled": True, "blackout_index": idx,
        "wave_a": {"email_1_before": f.isoformat(), "later_emails_not_before": after.isoformat(), "delay_from_real_start": True},
        "wave_b": {"email_1_from": after.isoformat(), "delays_days": list(delays), "separate_campaigns": True, "name_suffix": " | Wave B"},
        "capacity_rule": "ready mailboxes x 25 x weekdays before %s" % f.isoformat(),
        "show_count_and_calendar_before_load": True,
    }
    return "waves set around %s to %s" % (f, t)


def cmd_waves(args):
    profile = read_json(args.profile)
    note = apply_default_waves(profile)
    write_json(args.profile, profile)
    print(note)
    return 0


def cmd_init(args):
    slug = re.sub(r"[^a-z0-9]", "", args.brand.lower())
    out = Path(args.out) if args.out else Path("icp-profiles") / slug
    target = out / "profile.json"
    if target.exists() and not args.force:
        fail("%s already exists. Use refine to change it, or --force to overwrite." % target)
    out.mkdir(parents=True, exist_ok=True)
    prof = default_profile(args.brand, args.website, args.pack)
    note = apply_default_waves(prof)
    write_json(target, prof)
    print("holidays: " + note)
    print("wrote %s with every default filled in. Replace each TODO with the rep's answers, then run refresh and validate." % target)
    return 0


# --------------------------------------------------------------------------
# ladder and selftest
# --------------------------------------------------------------------------
def cmd_ladder(args):
    pack = load_pack(args.pack)
    if not pack:
        fail("No pack %s" % args.pack)
    for l in pack["role_ladders"]:
        if l["id"] != args.ladder:
            continue
        tiers = l.get("tiers")
        if tiers is None:
            if not args.function:
                fail("Ladder %s needs --function (the team the product serves, e.g. Finance)" % args.ladder)
            tiers = json.loads(json.dumps(l["tiers_template"]).replace("<function>", args.function))
        print(json.dumps({"ladder": l["id"], "categories_mode": l["categories_mode"], "never_contact_delta": l["never_contact_delta"], "priority_order": tiers}, indent=2, ensure_ascii=False))
        return 0
    fail("No ladder %s in pack %s" % (args.ladder, args.pack))


def cmd_selftest(args):
    import tempfile
    n = 0
    bad = []

    def check(name, ok, note=""):
        nonlocal n
        n += 1
        if not ok:
            bad.append("%s %s" % (name, note))

    ct = data("claims-precheck.json")["tests"]
    for t in ct["must_hit"]:
        check("claims must hit: " + t, bool(claims_hits(t)))
    for t in ct["must_pass"]:
        check("claims must pass: " + t, not claims_hits(t), str([h["id"] for h in claims_hits(t)]))
    for size, want in (({"min": 10, "max": 1000}, ["10,49", "50,200", "201,500", "501,1000"]), ({"min": 11, "max": 200}, ["11,49", "50,200"]),
                       ({"min": 10, "max": 150}, ["10,49", "50,150"]), ({"min": 1, "max": 10}, ["1,10"]), ({"min": 50, "max": 1000}, ["50,200", "201,500", "501,1000"]),
                       ({"min": 11, "max": 5000}, ["11,49", "50,200", "201,500", "501,1000", "1001,5000"]), ({"min": 1001, "max": None}, ["1001,5000", "5001,10000", "10001,"]),
                       ({"min": 100, "max": 7000}, ["100,200", "201,500", "501,1000", "1001,5000", "5001,7000"])):
        check("band_ranges %s" % size, band_ranges(size) == want, str(band_ranges(size)))
    # TODO scan runs even when the schema fails
    e, _w = validate({"brand": {"name": "TODO: x"}})
    check("TODO reported with schema errors", any("TODO" in x for x in e))
    # RampMatch example
    ex = SKILL_DIR / "examples" / "rampmatch" / "profile.json"
    prof = read_json(ex)
    e, w = validate(prof)
    check("rampmatch validates", not e, "; ".join(e))
    sc = score(prof)
    check("rampmatch scores 32 with no blockers", sc["v3_bar"] == "32/32" and not sc["blockers_failed"], sc["v3_bar"])
    check("rampmatch apollo is fresh", json.dumps(build_apollo(prof), sort_keys=True) == json.dumps(prof["apollo"], sort_keys=True))
    # claims in brand text are errors
    bad_prof = copy.deepcopy(prof)
    bad_prof["brand"]["lead_feature"] = "We bring you 100 merchants a month"
    bad_prof["messaging"]["sequence"]["email_plan"][0]["angle"] = "Fast approval for high-risk merchants"
    e, _w = validate(bad_prof)
    check("claims in lead_feature and email plan are errors", sum(1 for x in e if "lead_feature" in x or "email_plan" in x) >= 2, str(e))
    # a generic-industry brand (B2B SaaS), end to end
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "acmebooks"
        cmd_init(argparse.Namespace(brand="Acme Books", website="https://acmebooks.example/", pack="generic", out=str(out), force=False))
        pf = out / "profile.json"
        g = read_json(pf)
        g["brand"].update(what_it_does="Accounting software for small accountancy firms.", lead_feature="Close the month faster with one shared ledger for your clients.", outreach_type="merchant")
        g["targeting"]["primary"] = {"label": "Small accountancy and bookkeeping firms", "segments": ["accountancy_firms"], "as_one_group": True,
                                     "keywords": ["accounting software", "bookkeeping software", "accountancy practice", "small business accounting"]}
        g["targeting"]["secondary"] = {"status": "proposed", "segments": ["bookkeepers"], "keywords": {"bookkeepers": ["bookkeeping services", "bookkeeper", "payroll bureau"]}}
        g["targeting"]["segment_labels"] = {"accountancy_firms": "Accountancy firms", "bookkeepers": "Bookkeepers"}
        g["targeting"]["leave_outs"] = ["agencies_consultancies", "media_events", "directories"]
        g["targeting"]["size"] = {"label": "11 to 200 employees", "min": 11, "max": 200}
        lad = {"ladder": "functional_head"}
        gp = load_pack("generic")
        fh = [l for l in gp["role_ladders"] if l["id"] == "functional_head"][0]
        tiers = json.loads(json.dumps(fh["tiers_template"]).replace("<function>", "Finance"))
        g["people"].update(ladder="functional_head", categories_mode="extend", priority_order=tiers)
        g["exclusions"]["consent"]["li_note"] = "Purpose: offer accounting software to small accountancy firms. Necessity: the contacts decide on it. Balance: business addresses only, opt-out in every email."
        g["messaging"]["pains"] = [{"segment": "accountancy_firms", "text": "Month-end close takes too many manual steps across client ledgers.", "source": "rep"}]
        g["run"]["list_name"] = "Acme Books Accountancies"
        write_json(pf, g)
        cmd_refresh(argparse.Namespace(profile=str(pf)))
        g = read_json(pf)
        e, w = validate(g)
        check("generic B2B SaaS validates", not e, "; ".join(e))
        sc = score(g)
        check("generic B2B SaaS has no blockers and 30+ checks", not sc["blockers_failed"] and int(sc["v3_bar"].split("/")[0]) >= 30, score_line(sc))
        check("generic primary keywords used", g["apollo"]["company_search"]["q_organization_keyword_tags"][:2] == ["accounting software", "bookkeeping software"])
        check("generic secondary keywords used", "bookkeepers" in g["apollo"]["secondary_searches"] and g["apollo"]["secondary_searches"]["bookkeepers"]["q_organization_keyword_tags"][0] == "bookkeeping services")
        check("similar titles default false", g["apollo"]["people_search"]["include_similar_titles"] is False)
        rc = cmd_render(argparse.Namespace(profile=str(pf), local=None, out=None, check=False))
        check("generic B2B SaaS renders", (out / "run-prompt.md").exists() and "Accountancy firms" in (out / "run-prompt.md").read_text(encoding="utf-8"))
        rp = (out / "run-prompt.md").read_text(encoding="utf-8")
        check("run prompt: nothing pre-approves the start", "Nothing in this profile pre-approves them" in rp and "then choose Start on the list you show me" in rp and "by hand in Smartlead" not in rp)
    for b in bad:
        print("FAIL " + b)
    if bad:
        print("selftest: %d of %d checks failed" % (len(bad), n))
        return 1
    print("selftest OK: %d checks passed" % n)
    return 0


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(prog="icp.py", description="ICP Builder helper (stdlib only)")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("validate"); p.add_argument("profile"); p.add_argument("--mode", choices=["quick", "advanced"], default="quick"); p.add_argument("--local")
    p = sub.add_parser("build-apollo"); p.add_argument("profile"); p.add_argument("--print", action="store_true"); p.add_argument("--check", action="store_true")
    p = sub.add_parser("expand-regions"); p.add_argument("labels", nargs="+"); p.add_argument("--minus-exclusions")
    p = sub.add_parser("diff-defaults"); p.add_argument("profile"); p.add_argument("--print", action="store_true")
    p = sub.add_parser("score"); p.add_argument("profile"); p.add_argument("--json", action="store_true"); p.add_argument("--write", action="store_true")
    p = sub.add_parser("refresh"); p.add_argument("profile")
    p = sub.add_parser("render"); p.add_argument("profile"); p.add_argument("--local"); p.add_argument("--out"); p.add_argument("--check", action="store_true")
    p = sub.add_parser("check-options"); p.add_argument("file", nargs="?"); p.add_argument("--all", action="store_true")
    p = sub.add_parser("claims-precheck"); p.add_argument("text")
    p = sub.add_parser("waves"); p.add_argument("profile")
    p = sub.add_parser("ladder"); p.add_argument("pack"); p.add_argument("ladder"); p.add_argument("--function")
    p = sub.add_parser("selftest")
    p = sub.add_parser("init"); p.add_argument("brand"); p.add_argument("--website", required=True); p.add_argument("--pack", default="generic"); p.add_argument("--out"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("tier"); p.add_argument("csv"); p.add_argument("--profile", required=True)
    p = sub.add_parser("bump"); p.add_argument("profile"); p.add_argument("--mode", required=True, choices=["quick", "advanced", "refine", "import", "edit"]); p.add_argument("--why", required=True)
    p.add_argument("--change", action="append"); p.add_argument("--held", action="append"); p.add_argument("--inputs", action="append")
    p.add_argument("--review", choices=["first_campaign", "monthly", "quarterly"], default="first_campaign"); p.add_argument("--review-by"); p.add_argument("--last-email"); p.add_argument("--status", choices=["draft", "approved"])
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 1
    fn = {"validate": cmd_validate, "build-apollo": cmd_build_apollo, "expand-regions": cmd_expand_regions, "diff-defaults": cmd_diff_defaults,
          "score": cmd_score, "refresh": cmd_refresh, "render": cmd_render, "check-options": cmd_check_options, "claims-precheck": cmd_claims_precheck,
          "tier": cmd_tier, "bump": cmd_bump, "init": cmd_init, "waves": cmd_waves, "ladder": cmd_ladder, "selftest": cmd_selftest}[args.cmd]
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
