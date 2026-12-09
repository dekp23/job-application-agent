# First-Run Setup & Profile Updates

Run this when no profile exists, or when the user asks to set up or change their profile. Goal: a complete `profile.yaml` (schema: `templates/profile.template.yaml`), a linked tracker, and a verified tool list — so later runs rarely need to stop and ask.

Ask in **grouped rounds**, not one field at a time. Use a multiple-choice/question widget if the runtime has one; otherwise ask in plain text with the fields listed so the user can answer in one message. Prefill anything you can read from the resume and ask the user to confirm instead of retyping.

For an **update**, load the existing profile, show only the section being changed, and write back a merged file. Never drop fields the user didn't mention.

---

## Round 1 — Resumes and documents

Ask the user to attach files or give paths/links for:
- **Master resume(s)** — one per track they apply for (e.g., SWE, Security, General). For each, ask a short label and 3–8 `use_for` keywords (e.g., `software, backend, SWE, developer`).
- Optional: cover letter template or past letter, transcript (unofficial), portfolio/writing sample.

Then:
1. Read each resume and extract contact info, education, experience, skills to prefill Rounds 2–3.
2. Note where each file lives. Browser uploads need a file on the machine running the browser, so if resumes are only in cloud storage, also keep a local copy (in the connected `job-search/resumes/` folder if one exists) and record both locations.
3. Prefer PDF for uploads. If a resume is .docx/Google Doc, export a PDF copy and record it.

## Round 2 — Contact, links, education

Confirm prefilled values; ask for missing ones.
- Legal first/last name, preferred name, pronouns (optional), email used for applications, phone, city/state/country, full mailing address (optional — some ATS require it; ask whether to store it).
- LinkedIn, GitHub, portfolio/website, other links.
- Education per school: school, degree, major/minor, GPA and scale (and whether to disclose it — `gpa_disclose: always | when_required | never`), start and expected graduation month/year, relevant coursework, honors.
- Work history as form-ready `experience` entries (title, company, location, start/end month, current, bullets) taken from the resume — confirm any location or start month the resume doesn't state rather than guessing.

## Round 3 — Targets

- Type: internship, co-op, new-grad full-time, experienced full-time (multi-select).
- Target roles/titles and keywords to include; titles or terms to avoid (e.g., "senior", "sales").
- Locations (ordered), remote/hybrid/on-site OK, willing to relocate (yes/no).
- Start term(s) (e.g., Summer 2027) and availability dates; hours if part-time.
- Minimum compensation (hourly for internships, annual for full-time), currency. Also ask how to answer "desired salary" fields: a number, a range, or "Negotiable/open" — default "Open to discussion based on the full compensation package" where free text is allowed.
- Companies to exclude (e.g., current employer).

## Round 4 — Standard ATS answers

These must come from the user; never infer them.
- Legally authorized to work in each target country? (yes/no per country)
- Will you now or in the future require visa sponsorship? (yes/no; note status such as F-1 CPT/OPT, STEM OPT, H-1B, citizen, permanent resident — stored only if the user chooses)
- Willing to relocate? Willing to travel (%)?
- Age 18+? Able to pass a background check / drug test? (Answer only if the user specifies; otherwise pause when asked.)
- Previously employed by or applied to a given company — answered per company when asked; store a list of past employers.
- Security clearance (none/level).
- Earliest exact start date (forms want a date); reliable transportation to work; credits completed by the start term (some roles require a minimum).
- Ever employed by a government or the military (count a student job at a public university? — the user decides); OK to contact your current employer?; ever employed by a company's clients (usually "none").
- Will you provide references when a form requires them? (If no, those roles are skipped before any form is filled.)
- Numbers-only salary fields: use the low end of the posted range, your minimum, or pause?
- AI resume-screening consents and "keep my data for other roles" consents: opt in or out? (Default out; portals say it doesn't affect the application.)
- How did you hear about us — default "Company website" or "Job board", or as the user prefers.
- Referral names — per run only, never invented.
- **EEO / voluntary self-identification** (gender, race/ethnicity, veteran status, disability, sexual orientation, transgender status): for each, store the user's answer or `decline` (= "I don't wish to answer" / "Decline to self-identify"). Default every item to `decline` unless the user opts in. Explain that these questions are voluntary, that "decline" never counts against them, and that the choice is theirs.

## Round 5 — Behaviour settings

- **Autonomy level:**
  - *Supervised* — fill everything, pause before each final Submit.
  - *Autonomous* — after one go-ahead per run for a listed batch, submit each application unless blocked by a pause condition.
  The chosen mode is the default; the per-run go-ahead in SKILL.md still applies, because a stored setting can't approve a specific submission the user hasn't seen.
- Tailor resume per role? (yes/no). Cover letters: always / when requested / never.
- Apply when borderline fit? (yes/no). Max applications per run (default 10).
- Follow-up interval in days (default 7). Draft follow-ups automatically? (yes/no).
- Answer bank: offer to pre-write 2–3 reusable short answers now (e.g., "Why this field?", "Describe a project you're proud of", "Tell us about a challenge") drafted from the resume and approved by the user.

## Round 6 — Integrations

Run the capability check from `references/capabilities.md` and report the result as a short table (available / fallback). Then:
1. **Storage location:** where to keep `job-search/` (profile, resumes, tailored resumes, cover letters). Prefer a private cloud folder plus a local copy for uploads. Don't put the profile anywhere public or shared.
2. **Tracker:** ask for an existing tracker link/path. If none, create it per `references/tracker.md` in the storage location and record its link.
3. **Email:** confirm the connected mailbox matches `contact.email`. If no email tool, note the fallback (user pastes codes).
4. **Browser:** if available, open one target ATS page to confirm the browser works. Do not log in anywhere during setup.

## Finish

1. Write `profile.yaml` from the template with every collected value; leave unknown optional fields empty rather than guessed.
2. Save it to the storage location as `job-search/profile.yaml` and tell the user where it is. If no writable storage exists, send the file to the user and ask them to attach it at the start of future runs.
3. Show a 5-line summary: name, tracks/resumes, targets, mode, integrations. Ask if they want to start a first run now.

Profile contains personal data. Store it only in the user's own private locations, and never paste it into a job form field beyond what that field asks for.
