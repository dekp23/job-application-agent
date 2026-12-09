// iCIMS helpers. Paste the whole file into the browser tool's "run JavaScript" call on the
// careers page (https://<tenant>.icims.com/jobs/...). It defines window.ic; later calls use ic.*.
//
// How iCIMS behaves (tested Dec 2026):
//   - The application lives in an iframe (#icims_content_iframe). These helpers work inside it.
//   - Plain inputs and native <select>s accept values set by script: ic.set(id, value).
//   - "Searchable" dropdowns (country, state, school, degree, major, many yes/no fields) are
//     AJAX widgets: the real <select> is hidden and an <a id="<id>_icimsDropdown"> opens a list.
//     Use ic.open(id), then type the search text with REAL keystrokes, then ic.pick(id, text).
//     The list often ignores the first burst of typing: if ic.pick says NOMATCH and the list
//     is unfiltered, select-all in the search box and type the text again, then pick.
//   - Uploading a resume re-parses it and can overwrite fields you already filled (email,
//     work history). Upload first, then fill and verify.
//   - Steps 2+ ("Candidate Forms", "Portal Specific Forms") are a SECOND iframe on another
//     domain (<company>.icims.com/forms?...). Scripts can't reach into it. Use ic.innerForms()
//     to get its URL, navigate the tab there, fill it as a normal page, then submit; iCIMS
//     returns you to the main flow.
//   - The last form's Submit sends the application ("Your application was submitted successfully").
(() => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const doc = () => {
    const f = document.querySelector("iframe#icims_content_iframe");
    return f ? f.contentDocument : document;
  };
  const win = () => doc().defaultView;
  const short = (id) => id.replace(/^-?\d+_/, "").replace("PersonProfileFields.", "P.").replace("CandProfileFields.", "C.");

  window.ic = {
    doc,
    // Step header and the visible text around it.
    status() {
      const t = doc().body.innerText.replace(/\n+/g, "\n");
      const i = t.indexOf("Step");
      return { step: (t.match(/[^\n]*\(Current Step\)/) || [null])[0], head: t.slice(i, i + 300) };
    },
    // All fields -> "id=value". Selects show their chosen text. Passwords show only set/empty.
    values(re = /./) {
      return [...doc().querySelectorAll("input,select,textarea")]
        .filter((e) => e.type !== "hidden" && e.type !== "file" && e.id && !e.id.startsWith("h-captcha") && re.test(e.id))
        .map((e) => {
          let v;
          if (e.type === "password") v = e.value ? "(set)" : "(empty)";
          else if (e.tagName === "SELECT") v = e.options[e.selectedIndex]?.text || "";
          else if (e.type === "checkbox" || e.type === "radio") v = e.checked;
          else v = e.value;
          return `${short(e.id)}=${String(v).slice(0, 60)}`;
        });
    },
    // Set a plain input, textarea or native select (by value or visible text).
    set(id, value) {
      const e = doc().getElementById(id);
      if (!e) return `${id}: not found`;
      if (e.tagName === "SELECT") {
        const o = [...e.options].find((x) => x.value === value || x.text.trim() === value);
        if (!o) return `${id}: no option ${value}; have ${[...e.options].map((x) => x.text).join("/")}`;
        e.value = o.value;
      } else e.value = value;
      e.dispatchEvent(new Event("input", { bubbles: true }));
      e.dispatchEvent(new Event("change", { bubbles: true }));
      return e.tagName === "SELECT" ? e.options[e.selectedIndex].text : e.value;
    },
    setAll(map) {
      return Object.entries(map).map(([id, v]) => ic.set(id, v));
    },
    // Is this a searchable AJAX dropdown (needs open/type/pick)?
    isAjax(id) {
      return !!doc().getElementById(id + "_icimsDropdown");
    },
    // Open a searchable dropdown and focus its search box (then type with real keys).
    async open(id) {
      const d = doc(), w = win();
      d.body.click();
      await sleep(200);
      const a = d.getElementById(id + "_icimsDropdown");
      if (!a) return "not an AJAX dropdown";
      a.scrollIntoView({ block: "center" });
      ["mousedown", "mouseup", "click"].forEach((t) => a.dispatchEvent(new MouseEvent(t, { bubbles: true, view: w })));
      await sleep(700);
      const box = [...d.querySelectorAll("input.dropdown-search")].find((e) => e.offsetParent);
      if (box) box.focus();
      return box ? "focused search box: type now" : "opened (no search box)";
    },
    // Pick an option from the open list by exact text (falls back to startsWith).
    async pick(id, text) {
      const d = doc(), w = win();
      await sleep(1200);
      const lis = [...d.querySelectorAll("li.dropdown-result")].filter((l) => l.offsetParent);
      const li = lis.find((l) => l.innerText.trim() === text) || lis.find((l) => l.innerText.trim().startsWith(text));
      if (!li) return "NOMATCH: " + lis.slice(0, 12).map((l) => l.innerText.trim()).join(" | ");
      ["mouseover", "mousedown", "mouseup", "click"].forEach((t) => li.dispatchEvent(new MouseEvent(t, { bubbles: true, view: w })));
      await sleep(800);
      const s = d.getElementById(id);
      return s.options[s.selectedIndex]?.text;
    },
    // Delete parsed work-history blocks you don't want (by entry number shown on the page).
    deleteEntry(n) {
      const a = [...doc().querySelectorAll("a")].find((x) => (x.getAttribute("aria-label") || "") === `Delete Professional Experience (${n})`);
      if (a) a.click();
      return !!a;
    },
    // URL of a cross-domain form iframe (steps 2+). Navigate the tab to it.
    innerForms() {
      return [...doc().querySelectorAll("iframe")].map((i) => i.src).filter(Boolean);
    },
    submitButton() {
      return [...doc().querySelectorAll("input[type=submit],button[type=submit]")].map((b) => `${b.id || b.name}=${b.value || b.innerText}`);
    },
  };
  return "ic ready";
})();
