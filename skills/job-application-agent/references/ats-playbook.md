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
- **Uploads:** look for the hidden file input behind "Upload", "Attach" or drag-and-drop zones. Confirm the file name appears after upload. Use PDF unless the portal asks otherwise.
- **Required-field errors** often appear only at the top or after clicking Next. After each Next/Continue, scan for error text before assuming success.
- **Iframes and shadow DOM:** if fields aren't found, check for an embedded frame and work inside it.
- **Timeouts:** long multi-page portals log out after inactivity. Save drafts ("Save and continue later") where offered before pausing to ask the user.
- **Duplicate-application warnings** from the portal ("You have already applied") → stop, mark `Skipped - Duplicate`, note it.
- **Consent checkboxes** (privacy notice, accuracy attestation, SMS opt-in): tick required ones only if covered by the run approval; leave marketing/SMS opt-ins unticked unless the profile says otherwise.
- **Don't** click "Apply with LinkedIn/Indeed/Google" sign-in shortcuts; they grant third-party access. Use the manual path.

## 3. Workday

- **Tenant per company:** `<company>.wd<N>.myworkdayjobs.com/<site>`. An account is per tenant — check the tracker's `Accounts` sheet before creating one.
- **Flow:** Apply → "Autofill with Resume" or "Apply Manually" (prefer Autofill, then correct everything) → Create Account / Sign In → My Information → My Experience → Application Questions → Voluntary Disclosures → Self Identify (disability form CC-305 for US federal contractors) → Review → Submit.
- **Account creation:** email = profile application email. The user enters the password (and confirmation) themselves. Many tenants send a verification email — fetch the link per guardrail 8 and open it in the same browser.
- **Existing account / forgot password:** hand the sign-in to the user. Don't trigger password resets yourself.
- **My Information:** "How did you hear about us" is a nested prompt list (category → source). "Previously worked here?" radio is required.
- **My Experience:** resume parsing creates work/education entries — delete duplicates and fix titles/dates. Skills is a typeahead that adds one chip per selection. Websites: add LinkedIn/GitHub via "Add".
- **Dropdowns** are custom buttons: click, then select by option text, then verify. Date fields are split month/year text boxes.
- **Voluntary Disclosures:** gender, ethnicity, veteran status, plus a "terms and conditions" checkbox (covered by run approval).
- **Review page:** read it fully before Submit. In Supervised mode, show it to the user.
- Confirmation: "Application Submitted" page and email from `myworkday.com`.

## 4. Greenhouse

- URLs: `boards.greenhouse.io/<co>/jobs/<id>` or `job-boards.greenhouse.io/<co>/jobs/<id>`, or embedded via `gh_jid=<id>` on the company site.
- **No account.** Single page: name, email, phone, location (typeahead), resume (upload or paste), cover letter, LinkedIn/website, custom questions, then a voluntary EEO section.
- Some boards send a **security code to email** before submit ("enter the code we sent"). Fetch it per guardrail 8.
- Custom questions often include yes/no sponsorship and authorization — answer from profile exactly.
- Education section (if present): school/degree/discipline typeaheads; pick exact matches.
- Confirmation: "Thank you for applying" page; email from `greenhouse.io` / `greenhouse-mail.io` or the company.

## 5. Lever

- URL: `jobs.lever.co/<co>/<uuid>`; the form is at `/apply`.
- **No account.** Single page: resume upload (autofills name/email/phone), full name, email, phone, current company, links (LinkedIn, GitHub, Portfolio, Other), custom cards, "Additional information" textarea, EEO survey.
- "Current company" — use current employer, or school name if a student without a job, per profile preference.
- "Additional information": leave blank unless the profile has a short default note or a cover letter is wanted; never filler.
- An hCaptcha may appear at submit → pause (guardrail 4).

## 6. Ashby

- URL: `jobs.ashbyhq.com/<co>/<uuid>`; click the **Application** tab.
- **No account.** Optional "Autofill from resume" — use it, then verify every field.
- Questions are rendered as custom components (yes/no toggles, multi-selects); confirm the selected state visibly changed.
- Some boards run a spam check that may block automated submission; if submission is refused with a vague error, pause and let the user submit.

## 7. iCIMS

- URL: `careers-<co>.icims.com/jobs/<id>/...`. The form is usually inside an **iframe** (`icims_content_iframe`).
- **Account required** (email + password, user enters password). Some tenants verify by email.
- Multi-step: login → resume parse → profile → questions → EEO → e-signature (typed full name = attestation; covered by run approval) → submit.
- After parsing, rebuild work history carefully; iCIMS often merges jobs.

## 8. SmartRecruiters

- URL: `jobs.smartrecruiters.com/<co>/<id>`. Click "I'm interested".
- Usually **no account**; may offer resume parsing and "Apply with LinkedIn" (don't use it).
- Single long page plus screening questions; may send an email confirmation.

## 9. Oracle (Taleo / Oracle Recruiting Cloud)

- **Oracle Recruiting Cloud** (`*.fa.*.oraclecloud.com/hcmUI/CandidateExperience/...`): passwordless — enter email, then a **one-time PIN sent by email**. Fetch it per guardrail 8. Multi-section form; e-signature at the end.
- **Legacy Taleo** (`*.taleo.net`): account with password (user enters it), many pages, frequent timeouts — save often.

## 10. SAP SuccessFactors

- Account required on most tenants (user enters password). Email verification is common.
- Long single profile form ("Candidate Profile") plus job-specific questions. Upload resume in "Resume/CV" section; parsing is weak — fill fields manually from the profile.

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
