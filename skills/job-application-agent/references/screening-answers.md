# Screening, EEO, Legal & Essay Questions

Principle: answer exactly what is asked, from the profile or the user's own words, in the format the field allows. If neither the profile nor an approved answer bank entry covers it, pause (batched) rather than guess. A wrong yes/no on authorization or eligibility can disqualify the user or misrepresent them to an employer.

## Decision order for any question

1. **Profile field** that answers it directly (e.g., `work_authorization.us`, `needs_sponsorship`).
2. **Answer bank** entry (`answer_bank`) whose question matches in meaning, not just wording.
3. **Derivable fact** from the resume/profile with no judgment involved (e.g., "Years of Python experience" → count from dated experience; round down; if it depends on interpretation, ask).
4. Otherwise → **pause** with the exact question text, field type, character/word limit, and whether it's required.

## Standard questions

| Question pattern | Answer source / rule |
|---|---|
| Authorized to work in <country>? | `work_authorization.<country>`. Missing country → pause. |
| Require sponsorship now or in future? | `needs_sponsorship`. Answer the "now **or in the future**" wording literally (F-1/OPT students usually answer **Yes** to "future" — but only use what the profile says). |
| Visa/immigration status (free text or dropdown) | `visa_status` if stored and the user allowed disclosure; else pause. |
| Willing to relocate / travel | `targets.relocate`, `targets.travel_pct`. |
| Expected graduation | `education[*].grad_month/grad_year`. |
| GPA | Follow `gpa_disclose`. If `when_required` and field optional → leave blank. Use the scale the field asks for; don't convert unless the profile gives the converted value. |
| Desired salary / compensation expectation | `compensation.answer_style`: number → `min_compensation`; range → profile range; open → free text like "Open — the posted range of $X–$Y/hr works for me" (or "Open to discussion" if no range is posted). Optional and no pay posted → leave blank. **Numbers-only required field** → follow `compensation.numeric_fallback`: `posted_low` = low end of the posted range, converted to the field's unit (hourly × 2080 for annual); `min` = `min_compensation`; empty → pause. Report the number used in the summary. |
| **Current or past salary** | Many US states and cities ban salary-history questions. Answer only if the profile has an explicit `salary_history_answer`; otherwise pause. |
| Start date / availability | `targets.earliest_start` (exact date) for date fields; `targets.availability` for text. If a role has fixed dates that begin before `earliest_start`, ask once whether the user can start then. |
| Reliable transportation to work | `eligibility.reliable_transportation`. |
| Ever employed by government / military | `defaults.government_employment` (`none`, or a one-line description such as a student job at a public university). Empty → pause. |
| May we contact your current employer? | `defaults.contact_current_employer` (yes / no). Empty → pause. |
| Employed by this company **or its clients** | "No" only if `defaults.client_employment: none`; otherwise pause. |
| References (names, phones, emails) | Never invent. `preferences.provide_references: false` makes a *required* references section a knockout (see SKILL.md Step 3). |
| AI-screening consent (e.g. "HiredScore") | `preferences.ai_screening_opt_in` (default false = choose the opt-out wording; portals state this doesn't affect the application). |
| Keep my data for other roles | `preferences.retain_for_other_roles` (default false). |
| How did you hear about us | Where you actually found it: the company's own site → company website/careers option; an aggregator → that site if listed, else "Job Board"/"Other" with its name. Fall back to `defaults.heard_about`. Never claim a referral unless the user named the referrer for this company in this session. |
| Highest level of education (completed) | Highest **completed** credential (a current undergrad picks high school); the in-progress degree goes in the education section with "graduated: No". |
| Referred by employee? | Only from the user, per company. Default "No". |
| Previously employed by this company / applied before | From `experience` employers list and the tracker. |
| Related to an employee / conflict of interest | Pause unless profile has `defaults.relatives_at_company: none`. |
| Age 18+ | `eligibility.over_18`. |
| Background check / drug test consent | `eligibility.background_check_ok`. Missing → pause. |
| Criminal history | **Always pause.** Many jurisdictions restrict these questions; the user decides. |
| Security clearance | `clearance`. |
| Non-compete / restrictive agreements | **Pause** unless profile says `none`. |
| Language proficiency, certifications, licences | Profile only. |
| Accommodation needed for interview | Default "No" unless profile says otherwise; never disclose disability details here. |
| SMS/marketing opt-in | Off unless `defaults.sms_opt_in: true`. |

## EEO / voluntary self-identification

Fields: gender, race/ethnicity (incl. Hispanic/Latino yes/no), veteran status, disability (US CC-305), sexual orientation, transgender status, pronouns.

- Use the profile's `eeo` values. Each is either the user's chosen answer or `decline`.
- `decline` → pick the option meaning "I don't wish to answer" / "Decline to self-identify" / "Prefer not to say". If the form has no such option and the field is required, pause.
- The CC-305 disability form also needs name and date — fill from profile and today's date only if the disability answer itself is set.
- Never infer any of these from name, photo, school, or anything else.

## Open-ended and essay questions

Examples: "Why do you want to work here?", "Describe a project…", "What interests you about this role?", cover-letter-style text boxes.

1. Look for an `answer_bank` entry with the same intent. If found and `answer_bank_mode: auto`, adapt it to the company/role (swap in specifics from the posting — product, team, mission — accurately) and keep within the length limit. If `answer_bank_mode: review`, draft and pause for approval.
2. No entry → **pause.** Offer a draft built only from resume facts and the posting, clearly marked as a draft for the user to approve or edit. After approval, offer to add a generalized version to the answer bank.
3. Writing rules: specific over generic; first person; plain language; no claims not supported by the resume; no buzzword stacking; respect word/character limits (count them); no placeholder text left behind.

## Yes/No questions that look like knockouts

If the truthful answer will likely disqualify the user (e.g., "Do you have 3+ years of professional experience?" → No), answer truthfully anyway and continue unless the profile says to skip such roles (`preferences.skip_on_knockout_question: true`), in which case abandon before submit and log `Skipped - Fit: knockout question "<text>"`.

## Attestations and signatures

"I certify the information is true", typed-name e-signatures, privacy policy acceptance: these are the user agreeing to terms. Tick/sign only within the run approval; anything beyond standard accuracy/privacy attestations (arbitration agreements, background-check authorizations with SSN, assessments with recorded video) → pause.
