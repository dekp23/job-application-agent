// Workday helpers. Paste the whole file into the browser tool's "run JavaScript"
// call on any page of the company's Workday site (https://<tenant>.wdN.myworkdayjobs.com/...).
// It defines window.wd; later calls just use wd.*. Every helper returns short JSON-able
// values so results stay small.
//
// What scripts can and cannot do on Workday (tested Dec 2026):
//   - Dropdown buttons (State, Degree, Yes/No questions): wd.pick() works.
//   - Checkboxes and radios: wd.check() / element.click() works.
//   - Text inputs, textareas and split date boxes IGNORE values set by script (React keeps
//     its own state). Focus the field with wd.focus(id), then type with the browser tool's
//     real keystrokes. Date boxes: focus month, type "05"; focus day, type "24"; focus
//     year, select-all, type "2027". Typing "05242027" into the month box corrupts the year.
//   - Multi-select prompts ("How did you hear", Skills, Field of Study): focus the input,
//     type the search text, press Enter, then click the option with a REAL click
//     (find the option's ref and click it). Script clicks on prompt options don't register.
//     "How did you hear" is often nested (category -> source); open the category first.
(() => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const site = () => {
    // /en-US/<site>/... -> tenant from host, site from path
    const tenant = location.host.split(".")[0];
    const parts = location.pathname.split("/").filter(Boolean);
    const s = /^[a-z]{2}-[A-Z]{2}$/.test(parts[0]) ? parts[1] : parts[0];
    return { tenant, site: s };
  };
  const api = (path) => `/wday/cxs/${site().tenant}/${site().site}${path}`;
  const KEY =
    /(graduat|class of|freshman|sophomore|junior|senior|year in school|credit|gpa|citizen|clearance|sponsor|authoriz|eligib|requir|must|pay|\$|hour|salary|remote|hybrid|on-?site|start|summer|weeks|deadline|reference)/i;

  window.wd = {
    // Search the company's job board. Returns [title, location, posted, path].
    async search(text, limit = 20) {
      const r = await fetch(api("/jobs"), {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ appliedFacets: {}, limit, offset: 0, searchText: text }),
      });
      if (!r.ok) return { status: r.status, hint: "site name wrong? open the careers page first" };
      const j = await r.json();
      return { total: j.total, jobs: (j.jobPostings || []).map((p) => [p.title, p.locationsText, p.postedOn, p.externalPath]) };
    },
    // Read one posting, keeping only sentences that matter for a fit check.
    async job(path, maxChars = 1800) {
      const j = await (await fetch(api(path), { headers: { Accept: "application/json" } })).json();
      const d = j.jobPostingInfo || {};
      const text = new DOMParser().parseFromString(d.jobDescription || "", "text/html").body.innerText;
      const keep = text.split(/(?<=[.!?])\s+|\n+/).filter((s) => KEY.test(s)).join(" ").slice(0, maxChars);
      return { title: d.title, location: d.location, posted: d.startDate, timeType: d.timeType, reqId: d.jobReqId, key: keep };
    },
    // Visible form fields -> "id=value" (passwords are never read).
    values(re = /./) {
      return [...document.querySelectorAll("main input, main textarea, main button[aria-haspopup]")]
        .filter((e) => e.offsetParent && e.type !== "password" && re.test(e.id || ""))
        .map((e) => `${e.id}=${e.type === "checkbox" || e.type === "radio" ? e.checked : (e.value || e.innerText || "").slice(0, 60)}`);
    },
    // Current step name and any error text.
    status() {
      const m = (document.querySelector("main") || document.body).innerText;
      const i = m.indexOf("current step");
      return { step: i < 0 ? null : m.slice(i, i + 50).replace(/\n/g, " "), errors: (m.match(/Error[^\n]*\n[^\n]*/g) || []).slice(0, 8) };
    },
    focus(id) {
      const e = document.getElementById(id);
      e.scrollIntoView({ block: "center" });
      e.focus();
      return document.activeElement === e;
    },
    // Choose an option in a dropdown button. match: exact text, or RegExp.
    async pick(id, match) {
      document.body.click();
      await sleep(300);
      document.getElementById(id).click();
      await sleep(900);
      const norm = (o) => o.innerText.replace(/\s+/g, " ").trim();
      const ok = (o) => (typeof match?.test === "function" ? match.test(norm(o)) : norm(o) === match);
      const opts = [...document.querySelectorAll("[role=option]")].filter(ok);
      const o = opts[opts.length - 1]; // the open list is rendered last
      if (!o) return "NOMATCH: " + [...document.querySelectorAll("[role=option]")].map(norm).slice(-12).join(" / ");
      o.click();
      await sleep(600);
      return document.getElementById(id).innerText.trim();
    },
    // Fill several dropdowns: {id: match, ...}
    async pickAll(map) {
      const out = {};
      for (const [id, m] of Object.entries(map)) out[id.slice(-12)] = await wd.pick(id, m);
      return out;
    },
    // Tick checkboxes/radios by id (only ones you are allowed to tick).
    check(...ids) {
      return ids.map((id) => {
        const e = document.getElementById(id);
        if (e && !e.checked) e.click();
        return `${id}=${e && e.checked}`;
      });
    },
    // Remove an uploaded file by (part of) its name, e.g. last role's cover letter.
    removeUpload(namePart) {
      const b = [...document.querySelectorAll("button")].find((x) => (x.getAttribute("aria-label") || "").startsWith("Delete") && (x.getAttribute("aria-label") || "").includes(namePart));
      if (b) b.click();
      return !!b;
    },
    uploads() {
      const m = (document.querySelector("main") || document.body).innerText;
      return (m.match(/[^\n]+\.(pdf|docx?)\n[^\n]*KB/gi) || []).map((s) => s.split("\n")[0]);
    },
  };
  return "wd ready: " + JSON.stringify(site());
})();
