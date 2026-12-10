---
tags: [icp-builder]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebFetch, WebSearch, AskUserQuestion]
---

save this as the people rules for rampmatch's icp:

PEOPLE (rules for this run only)
- Contact partnerships, business development, sales, growth and marketing roles. This replaces the default categories and the default "never contacted" list for this run. Still skip HR, legal, compliance, design, support and junior roles (analyst, assistant, intern).
- At most 3 per company. When there are more, keep them in this order:
  1. Head, VP or Director of Partnerships
  2. Head, VP or Director of Business Development
  3. Head, VP or Director of Sales, or CRO
  4. Head, VP or Director of Growth
  5. Head, VP or Director of Marketing, or CMO
  6. Managers in those areas: partnerships, BD, then marketing
- At a company under 50 people with none of these, take the founder or CEO.
