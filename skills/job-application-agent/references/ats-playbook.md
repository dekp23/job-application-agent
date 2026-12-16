# ATS Playbook

Read **only** the section for the platform you are on, plus "Universal form handling" the first time in a run. Portals change their UI often: if what you see differs from this file, trust the page and note the difference for the user.

## Contents
1. Detect the platform
2. Universal form handling
3. Workday
4. Greenhouse
5. Lever
6. Ashby
7. iCIMS
8. SmartRecruiters
9. Oracle (Taleo / Oracle Recruiting Cloud)
10. SAP SuccessFactors
11. Jobvite
12. Handshake
13. LinkedIn, Indeed and other aggregators
14. Company-built career sites
15. Finding roles fast (ATS job-board APIs)

---

## 1. Detect the platform

| Host contains | Platform |
|---|---|
| `myworkdayjobs.com`, `myworkday.com`, `wd1`…`wd12` | Workday |
| `greenhouse.io` (`boards.`, `job-boards.`) or `gh_jid=` in URL | Greenhouse |
| `jobs.lever.co` | Lever |
| `jobs.ashbyhq.com` | Ashby |
| `icims.com` | iCIMS |
| `smartrecruiters.com` | SmartRecruiters |
| `taleo.net`, `oraclecloud.com` (`/hcmUI/CandidateExperience`) | Oracle |
| `successfactors.com`, `sapsf`, `jobs.sap.com`-style career sites with `career?company=` | SuccessFactors |
| `jobvite.com` | Jobvite |
| `joinhandshake.com` | Handshake |
| `linkedin.com/jobs`, `indeed.com`, `glassdoor.com`, `ziprecruiter.com`, `wellfound.com` | Aggregator (see §13) |

Company career pages often embed an ATS in an iframe — check the iframe's source host.

## 2. Universal form handling

- **Read, fill, verify.** After filling each page, read the field values back. Custom dropdowns, typeaheads and date pickers often ignore typed text; open the list, choose the option, then confirm the displayed value.
- **Typeahead fields** (school, location, "how did you hear"): type a short distinctive prefix, wait for options, pick the exact match. If there is no exact match, choose "Other" and fill the free-text box if present.
- **Dates:** match the field's format (`MM/YYYY`, `MM/DD/YYYY`, separate month/year dropdowns). Expected graduation goes in "end date" with "currently attending" checked where offered.
- **Phone:** set country code dropdown first, then the national number without punctuation unless the field shows a mask.
- **Uploads:** look for the hidden file input behind "Upload", "Attach" or drag-and-drop zones. Confirm the file name appears after upload. Use PDF unless the portal asks otherwise. Many browser tools can't attach files: fill everything else on the page first, then ask the user once to attach the resume (and cover letter) by exact file name, and confirm the names appear before continuing. Save generated files to a folder the user can reach from that browser first.
- **Read cheaply.** Check field state with one script that returns `id=value` pairs (the platform helpers do this) instead of screenshots or whole-page text. Take a screenshot only when you need a position to click. When you need page text, extract the part you need (a step, a section) rather than the whole page.
- **New tabs:** open each form in its own new tab. Some browser tools reuse an existing tab when asked to "open" a URL, which wipes a half-filled form.
- **Required-field errors** often appear only at the top or after clicking Next. After each Next/Continue, scan for error text before assuming success.
- **Iframes and shadow DOM:** if fields aren't found, check for an embedded frame and work inside it.
- **Timeouts:** long multi-page portals log out after inactivity. Save drafts ("Save and continue later") where offered before pausing to ask the user.
- **Duplicate-application warnings** from the portal ("You have already applied") → stop, mark `Skipped - Duplicate`, note it.
- **Consent checkboxes** (privacy notice, accuracy attestation, SMS opt-in): tick required ones only if covered by the run approval; leave marketing/SMS opt-ins unticked unless the profile says otherwise.
- **Don't** click "Apply with LinkedIn/Indeed/Google" sign-in shortcuts; they grant third-party access. Use the manual path.

## 3. Workday

**Load `scripts/workday.js` first** (paste it into one run-JavaScript call on the company's Workday page). It gives `wd.search`, `wd.job`, `wd.values`, `wd.status`, `wd.pick`, `wd.pickAll`, `wd.check`, `wd.focus`, `wd.removeUpload`, `wd.uploads`, and its header lists which fields take script input and which need real keystrokes.

- **Tenant per company:** `<tenant>.wd<N>.myworkdayjobs.com/<locale>/<site>`. The careers link on the company's site gives the exact host (it may not be `<company>.wd1`; e.g. `nordsonhcm.wd501`). An account is per tenant.
- **Find and read roles without the UI:** `await wd.search("intern")` lists every matching posting with its path; `await wd.job(path)` returns only the eligibility/pay/location/date sentences. Use these for the fit check instead of reading whole pages.
- **Open the form directly:** `<job URL>/apply/applyManually` (or `/apply/useMyLastApplication` for a second role at the same company, which carries over My Information and My Experience; then swap the cover letter with `wd.removeUpload("Cover Letter")` and have the new one attached). Decline the cookie banner (privacy-preserving choice).
- **Flow:** Create Account / Sign In → My Information → My Experience → Application Questions (1–2 pages) → Voluntary Disclosures → (Self Identify CC-305 on some tenants) → Review → Submit. The step list at the top shows every step up front: read it before filling to spot knockouts early.
- **Account creation:** email = profile email; the user types both password boxes and clicks Create Account. Some tenants then require email verification before sign-in works: fetch the link (guardrail 8), open it, then the user signs in. If sign-in keeps failing, don't trigger resets; tell the user and move on.
- **Text inputs, textareas and dates ignore script-set values.** `wd.focus(id)` then type with real keystrokes. Split dates: month, then day, then select-all in the year box and type the year. Re-check with `wd.values()`.
- **Prompt (multi-select) fields** — How did you hear, Skills, Field of Study: focus, type the search text, press Enter, then real-click the option found by text. Nested lists (category → source) need the category clicked first; the visible list can shift, so click by element reference, not by screen position. Field of Study may not offer "Computer Science"; use the closest option (often "Computer and Information Science").
- **Dropdown buttons** (State, Degree, Yes/No questions): `wd.pickAll({id: "exact text" or /regex/})`. Option text often carries extra words ("Yes, I can legally work in the US."); use a regex when an exact match fails.
- **Application questions seen so far:** desired start date (date boxes), authorization, sponsorship, 18+, non-compete, salary expectation (sometimes **numbers only**), work-arrangement checkboxes, AI-screening consent ("HiredScore") and data-retention consent. Answer from `screening-answers.md`.
- **Voluntary Disclosures:** veteran, gender, ethnicity (often without a decline option; leave optional ones blank) and a required terms checkbox (covered by run approval).
- **Review page:** read it with one text extraction before Submit. Confirmation: URL ends `/jobTasks/completed/application` with "Application Submitted"; email from `<tenant>@myworkday.com`.

## 4. Greenhouse

- URLs: `boards.greenhouse.io/<co>/jobs/<id>` or `job-boards.greenhouse.io/<co>/jobs/<id>`, or embedded via `gh_jid=<id>` on the company site.
- **No account.** Single page: name, email, phone, location (typeahead), resume (upload or paste), cover letter, LinkedIn/website, custom questions, then a voluntary EEO section.
- Some boards send a **security code to email** before submit ("enter the code we sent"). Fetch it per guardrail 8.
- Custom questions often include yes/no sponsorship and authorization — answer from profile exactly.
- Education section (if present): school/degree/discipline typeaheads (react-select); pick exact matches. "Computer Science" may be missing from the discipline list; use "Computer and Information Science".
- List a company's open roles without the UI: `https://boards-api.greenhouse.io/v1/boards/<co>/jobs` (add `?content=true` only when you need descriptions).
- Confirmation: "Thank you for applying" page; email from `greenhouse.io` / `greenhouse-mail.io` or the company.

## 5. Lever

- URL: `jobs.lever.co/<co>/<uuid>`; the form is at `/apply`. Open roles: `https://api.lever.co/v0/postings/<co>?mode=json`.
- **No account.** Single page: resume upload (autofills name/email/phone), full name, email, phone, current company, links (LinkedIn, GitHub, Portfolio, Other), custom cards, "Additional information" textarea, EEO survey.
- "Current company" — use current employer, or school name if a student without a job, per profile preference.
- "Additional information": leave blank unless the profile has a short default note or a cover letter is wanted; never filler.
- An hCaptcha may appear at submit → pause (guardrail 4).

## 6. Ashby

- URL: `jobs.ashbyhq.com/<co>/<uuid>`; click the **Application** tab.
- **No account.** Optional "Autofill from resume" — use it, then verify every field.
- Questions are rendered as custom components (yes/no toggles, multi-selects); confirm the selected state visibly changed.
- Text fields accept values set through the native value setter plus an `input` event.
- Search-as-you-type fields (school, location) highlight the first match automatically: type, then press **Enter** (ArrowDown skips to the second option), then Escape. Re-read the field: a stray date typed into the wrong box is a common slip.
- Some boards run a spam check that may block automated submission; if submission is refused with a vague error, pause and let the user submit.
- Open roles: `https://api.ashbyhq.com/posting-api/job-board/<co>`. Some companies cap applications per candidate (e.g. 3 per 30 days); note it.

## 7. iCIMS

**Load `scripts/icims.js` first.** It works inside the `icims_content_iframe` and gives `ic.values`, `ic.set`, `ic.setAll`, `ic.isAjax`, `ic.open`, `ic.pick`, `ic.deleteEntry`, `ic.innerForms`, `ic.status`.

- URL: `<tenant>.icims.com/jobs/<id>/<slug>/job`; start at `.../login`. Search a tenant's openings at `.../jobs/search?ss=1&searchKeyword=intern`.
- **Login step:** enter the email and press Next (hCaptcha may appear → user). A new email goes straight to the Candidate Profile, where the account is created: the user types Password and Password (Re-enter).
- **Order on the profile page:** have the user upload the resume **first** (it re-parses and overwrites fields, including email and work history), then fill and verify everything with `ic.values()`. The parser invents work-history entries with wrong dates: delete extras with `ic.deleteEntry(n)` (the first entry has no delete link, so reuse it) rather than leave guessed dates.
- **Native fields** (`ic.set`): names, phone, address lines, phone/address type, "How did you hear" (+ "Please specify" text), date month/day selects.
- **Searchable dropdowns** (`ic.isAjax(id)` true: country, state, school, degree, major, "May we contact your employer?", highest education): `ic.open(id)` → type with real keys → `ic.pick(id, text)`. If NOMATCH and the list looks unfiltered, select-all in the search box, type again, pick.
- **Steps:** Candidate Profile → Candidate Forms (employment application with yes/no questions and an e-signature checkbox) → Candidate Questions → EEO → Portal Specific Forms (veteran, then CC-305 disability). Forms in steps 2 and 5 are on another domain: `ic.innerForms()` → navigate the tab to that URL, fill with plain scripts (radios, checkboxes, native selects), click its Submit; iCIMS moves you to the next step.
- The **last** Submit (end of Portal Specific Forms) sends the application: in Supervised mode, stop before it. Confirmation: "Your application was submitted successfully" and an email from `<tenant>@talent.icims.com`.
- Phone numbers here opt the candidate into recruiting texts on some tenants; mention it in the summary.

## 8. SmartRecruiters

- URL: `jobs.smartrecruiters.com/<co>/<id>`. Click "I'm interested".
- Usually **no account**; may offer resume parsing and "Apply with LinkedIn" (don't use it).
- Single long page plus screening questions; may send an email confirmation.

## 9. Oracle (Taleo / Oracle Recruiting Cloud)

- **Oracle Recruiting Cloud** (`*.fa.*.oraclecloud.com/hcmUI/CandidateExperience/...`): passwordless — enter email, then a **one-time PIN sent by email**. Fetch it per guardrail 8. Multi-section form; e-signature at the end.
- **Legacy Taleo** (`*.taleo.net`): account with password (user enters it), many pages, frequent timeouts — save often.

## 10. SAP SuccessFactors

- Account required on most tenants (user enters password). Email verification is common.
- Open the application from the job page's **Apply** link; pasting the apply URL directly can bounce to the home page.
- Long single profile form ("Candidate Profile") plus job-specific questions. Upload resume in "Resume/CV" section; parsing is weak — fill fields manually from the profile.
- **Scan the whole page for required sections before filling.** Some tenants (e.g. MIT Lincoln Laboratory) require references (name, relationship, employer, phone, email, years known), race with no decline option, clearance questions and a typed signature. If the profile says `provide_references: false`, skip the role before filling anything.
- Dropdowns are `input[role=combobox]` with an `aria-controls` listbox of `[role=option]`: click, type the option text, wait, click the option, verify. Use the page's Save button to keep a draft before pausing.

## 11. Jobvite

- URL: `jobs.jobvite.com/<co>/job/<id>`. Usually **no account**. One to three pages; resume upload with optional parse; EEO page.

## 12. Handshake

- Students sign in through their **school's SSO**, often with Duo/2FA → the user signs in; you continue after.
- Apply buttons vary: "Apply" (in-Handshake, uses documents stored in the Handshake profile) or "Apply externally" (follow to the employer ATS and use that section).
- In-Handshake applications may require selecting a resume/transcript already uploaded to Handshake documents; if missing, pause and ask the user to upload (or upload it if the user approves).
- Some postings show "Not qualified" based on school-year/major filters — treat as a knockout.

## 13. LinkedIn, Indeed and other aggregators

- **LinkedIn:** its User Agreement prohibits bots and automated activity; accounts can be restricted. Do **not** automate clicks, Easy Apply, messaging or connection requests there. Allowed: reading a posting the user sent and following "Apply on company website" to the employer ATS. For Easy Apply-only roles, produce a prep sheet (answers + resume choice) and let the user submit; log as `Ready to submit`, Platform `LinkedIn`.
- **Indeed, Glassdoor, ZipRecruiter, Wellfound, others:** check the site's terms if unsure; by default treat like LinkedIn — use them to find the employer's own posting and apply there. The employer's ATS is also where the application is most likely to be read.

## 14. Company-built career sites

- No standard layout. Apply universal handling. Look for an embedded ATS first (§1).
- If the site requires an account, follow the same rules: user enters passwords; email verification per guardrail 8; record in `Accounts` sheet.

## 15. Finding roles fast

Aggregators (Simplify, Built In, InternDock, WayUp, Handshake previews) are good for discovering company names but are often stale: in real runs, many of their "open" listings had been removed or were past deadline. For each company you shortlist, confirm on its own ATS before spending more on it:

| ATS | List open roles |
|---|---|
| Workday | `wd.search("intern")` on the company's Workday page (`scripts/workday.js`) |
| Greenhouse | `boards-api.greenhouse.io/v1/boards/<co>/jobs` |
| Lever | `api.lever.co/v0/postings/<co>?mode=json` |
| Ashby | `api.ashbyhq.com/posting-api/job-board/<co>` |
| iCIMS | `<tenant>.icims.com/jobs/search?ss=1&searchKeyword=intern` |

If Firecrawl is connected, it covers these and more without a browser, at a small credit cost: see `references/firecrawl.md`. Prefer the free APIs above when they are reachable.

One query per company returns every current role with its posting date, which beats several web searches. Fetch these through the browser tool or web fetch; the shell is often blocked from job sites.
