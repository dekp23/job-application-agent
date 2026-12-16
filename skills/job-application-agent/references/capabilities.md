# Capability Map & Fallbacks

The skill names tools by capability so any runtime (Claude, OpenAI, Gemini, local models; MCP servers or native tools) can map them. At the start of each run, check which are available and pick the fallback for each missing one. Do not stop a run because one capability is missing unless it is marked **required**.

| Capability | Used for | Typical tools (any one) | If missing |
|---|---|---|---|
| **Browser automation** | Open postings, fill multi-page forms, upload files | Browser-control tool or extension, cloud browser, Playwright/Puppeteer MCP, desktop computer-use as last resort | **Prep-only mode:** produce a filled answer sheet (field → value) per application plus a submission checklist; the user submits. Still log rows as `Ready to submit`. |
| **Web read/search** | Read postings, discover roles from criteria | Web search + fetch tools, or the browser | Ask the user to paste the job description text. |
| **Job data (optional)** | Find roles, check they are open, read form questions before opening a browser | Firecrawl connector (`references/firecrawl.md`) | Use the ATS job-board APIs in `ats-playbook.md` section 15, or the browser. |
| **File storage** | Profile, resumes, tailored files | Google Drive / OneDrive / Dropbox connector, connected local folder, workspace files | Ask the user to attach resumes each run; send the profile file back to them to keep. |
| **Spreadsheet** | Application Tracker | Google Sheets / Drive connector, Excel/OneDrive connector, Notion/Airtable DB, local `.xlsx`/`.csv` | Keep `job-search/tracker.csv` locally (same columns); send it to the user at the end of each run. |
| **Email (read)** | Verification codes, magic links, confirmations | Gmail / Outlook connector, IMAP MCP | Ask the user to paste the code or link when the portal sends one; ask them to forward/paste confirmation emails, or mark rows `Submitted` and skip auto-confirm. |
| **Email (draft)** | Follow-up / outreach drafts | Same connector's create-draft | Put the draft text in the reply or a file for the user to paste. |
| **Document generation** | Tailored resume PDF, cover letter PDF | PDF/DOCX skills or libraries, Docs export | Use the closest master resume unchanged; give cover-letter text for the user to paste. |
| **Secure credential entry** | Passwords on portals | Password-manager integration, secure form-request tool | Hand control to the user to type the password themselves, then continue. |

Partial browser support is common: a browser tool that can fill forms but **can't attach files** is still worth using — the user attaches the resume/cover letter when asked (save the files where that browser's machine can reach them first). Likewise, if the browser can run JavaScript, use the platform helpers in `scripts/`; if not, fill fields one by one.

## Choosing among tools

- For websites, prefer a **browser tool** over desktop screen-control: it is faster, reads page structure, and is less error-prone.
- If the user's own signed-in browser is available, prefer it for portals where they already have accounts; a fresh cloud browser starts signed out.
- If both a dedicated spreadsheet tool and a generic file tool exist, use the spreadsheet tool so formulas/filters keep working.
- If a connector call fails, retry once. On a second failure, switch to the fallback for that capability and say so in the summary.

## Smaller / local models

- Read only the playbook section for the current platform, not the whole file.
- Process one application at a time end to end, and write the tracker row before moving on.
- Use `scripts/dedupe.py` instead of comparing URLs in context when the batch is more than ~10.
- If the model cannot reliably drive a browser, use prep-only mode by default.
