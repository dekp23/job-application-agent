# job-application-agent

An [Agent Skill](https://agentskills.io) that runs a job and internship application pipeline for one person:

**setup once → find roles → dedupe → fit check → pick resume → fill the ATS form → pause for a human where needed → log to a tracker → draft follow-ups.**

It's written to be portable: instructions name tools by capability (browser automation, file storage, spreadsheet, email) instead of a vendor's tool IDs, and every capability has a fallback, so it works in Claude, other agent runtimes, and smaller local models.

## What it does

- **First-run setup** collects resumes, contact and education details, targets, standard ATS answers (work authorization, sponsorship, EEO defaults) and an autonomy level, and saves them to a reusable `profile.yaml`.
- **Application Tracker** (Google Sheet or CSV) with `Date, Company, Role, URL, Platform, Resume Used, Status, Follow-up Date, Notes`, checked before every application to avoid duplicates.
- **Fit check** skips roles that fail on sponsorship, term, graduation window, location, pay floor or deadline, and logs why.
- **Form filling** with per-platform notes for Workday, Greenhouse, Lever, Ashby, iCIMS, SmartRecruiters, Oracle/Taleo, SuccessFactors, Jobvite and Handshake.
- **Email** is used to read verification codes and confirmation emails, and to write follow-ups as drafts only.
- **Lean runs:** lists a company's open roles straight from its ATS (Workday, Greenhouse, Lever, Ashby, iCIMS), reads only the eligibility lines of each posting, checks the form for knockouts (e.g. required references) before filling it, and reuses tested browser helpers instead of rediscovering each portal's quirks.
- **Firecrawl (optional):** if the connector is available, searches employer boards, confirms postings are still open and, on supported platforms, reads the form's questions before a browser opens. Free job-board APIs are used first, with a per-run credit cap. Only posting data is sent, never your profile or resume.

## Guardrails

- Answers come only from the profile, the resume, or the user. Nothing invented.
- Passwords, SSNs and other secrets are never typed or stored by the agent.
- CAPTCHAs and SMS/app 2FA are always handed to the human.
- No automation on sites whose terms forbid it (e.g. LinkedIn); those get a prep sheet instead.
- Account creation, terms/attestations and final submission need the user's go-ahead in the session. *Supervised* mode stops at every Submit; *Autonomous* mode takes one go-ahead per listed batch.

## Layout

```
skills/job-application-agent/
├── SKILL.md                      # control loop (lean; read first)
├── references/
│   ├── setup.md                  # first-run onboarding questions
│   ├── capabilities.md           # capability map + fallbacks
│   ├── firecrawl.md              # optional: find, verify and pre-read postings
│   ├── tracker.md                # tracker schema, dedup, confirmation emails
│   ├── ats-playbook.md           # per-platform form notes
│   └── screening-answers.md      # screening, EEO, legal, essay rules
├── templates/
│   ├── profile.template.yaml     # blank profile
│   ├── cover-letter.template.md
│   └── emails.md                 # follow-up / outreach drafts
└── scripts/
    ├── dedupe.py                 # check URLs against a tracker CSV
    ├── workday.js                # browser helpers: search roles, read postings, dropdowns, value checks
    ├── icims.js                  # browser helpers for iCIMS iframes and searchable dropdowns
    └── cover_letter.py           # JSON spec -> one-page cover-letter PDF
tests/
├── test_dedupe.py
└── test_cover_letter.py
```

## Install

- **Claude (claude.ai / desktop):** zip `skills/job-application-agent/` and upload it as a skill, or save it from a `.skill` file.
- **Claude Code:** copy `skills/job-application-agent/` to `~/.claude/skills/` (or a project's `.claude/skills/`).
- **Other runtimes:** point the agent at `skills/job-application-agent/SKILL.md`. It loads the reference files only when a step needs them.

Then say **"set up my job application profile"** to run first-time setup.

## Keep personal data out of this repo

Your `profile.yaml`, tracker exports and resumes hold personal information. Keep them in a private folder (e.g. `job-search/` in your own Drive), not here. The `.gitignore` blocks the common file names as a safety net.

## Tests

```
python3 -m unittest discover -s tests
```

## License

[MIT](LICENSE) © 2026 Declan Perry
