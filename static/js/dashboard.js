// Dashboard: save without leaving the page, live preview, layout reordering.
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const body = document.body;
  const frame = $("#pv-frame"), stage = $("#pv-stage");
  let previewWidth = innerWidth < 820 ? 390 : innerWidth < 1180 ? 820 : 1280;
  document.querySelectorAll(".seg button").forEach(x => x.classList.toggle("on", +x.dataset.w === previewWidth));

  // ---------- preview ----------
  function fitPreview() {
    if (!frame) return;
    const w = stage.clientWidth, h = stage.clientHeight;
    const scale = Math.min(1, w / previewWidth);
    frame.style.width = previewWidth + "px";
    frame.style.height = h / scale + "px";
    frame.style.transform = `scale(${scale})`;
    frame.style.left = Math.max(0, (w - previewWidth * scale) / 2) + "px";
  }
  function reloadPreview() {
    if (!frame) return;
    try { frame.contentWindow.location.reload(); } catch (e) { frame.src = frame.src; }
  }
  document.querySelectorAll(".seg button").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll(".seg button").forEach(x => x.classList.toggle("on", x === b));
    previewWidth = +b.dataset.w; fitPreview();
  }));
  $("#pv-refresh")?.addEventListener("click", reloadPreview);
  $("#prev-open")?.addEventListener("click", () => { body.classList.add("show-preview"); fitPreview(); });
  $("#prev-close")?.addEventListener("click", () => body.classList.remove("show-preview"));
  $("#menu-btn")?.addEventListener("click", () => body.classList.toggle("show-menu"));
  document.addEventListener("click", e => {
    if (body.classList.contains("show-menu") && !e.target.closest("#side, #menu-btn")) body.classList.remove("show-menu");
  });
  addEventListener("resize", fitPreview);
  fitPreview();

  // ---------- layout tab: move sections up/down, keep the hidden order numbers in sync ----------
  function initOrder() {
    const list = $("#order-list");
    if (!list) return;
    const renumber = () => [...list.children].forEach((li, n) => {
      li.querySelector('input[name$="-order"]').value = (n + 1) * 10;
      li.querySelector(".up").disabled = n === 0;
      li.querySelector(".down").disabled = n === list.children.length - 1;
    });
    list.addEventListener("click", e => {
      const b = e.target.closest("button.up, button.down"); if (!b) return;
      const li = b.closest("li");
      if (b.classList.contains("up") && li.previousElementSibling) li.previousElementSibling.before(li);
      if (b.classList.contains("down") && li.nextElementSibling) li.nextElementSibling.after(li);
      renumber(); markDirty();
      (b.disabled ? li.querySelector("button:not(:disabled)") : b).focus();
    });
    renumber();
  }

  // ---------- unsaved-changes dot ----------
  function markDirty(on = true) { const d = $("#dirty"); if (d) d.hidden = !on; }
  function initForm() {
    const form = $("#main-form");
    if (!form) return;
    form.addEventListener("input", () => markDirty());
    form.addEventListener("change", () => markDirty());
    form.addEventListener("submit", onSubmit);
    initOrder();
  }

  // ---------- save in the background, then refresh the preview ----------
  async function onSubmit(e) {
    const form = e.currentTarget, btn = e.submitter;
    if (btn && btn.hasAttribute("formaction")) return;           // duplicate / delete / add: normal page load
    e.preventDefault();
    const save = $("#save-btn"), label = save.innerHTML;
    save.disabled = true; save.textContent = "Saving…";
    const openBefore = [...document.querySelectorAll("#ed-body details")].map(d => d.open);
    const top = $("#editor").scrollTop;
    try {
      const res = await fetch(form.action || location.href, { method: "POST", body: new FormData(form, btn), credentials: "same-origin" });
      if (!res.ok && res.status !== 200) throw new Error(res.status);
      const doc = new DOMParser().parseFromString(await res.text(), "text/html");
      const fresh = doc.querySelector("#ed-body");
      if (!fresh) { location.reload(); return; }                 // e.g. signed out: show the login page
      fresh.querySelectorAll("details").forEach((d, i) => { if (i < openBefore.length) d.open = openBefore[i]; });
      $("#ed-body").replaceWith(fresh);
      const ok = fresh.querySelector(".msg.success");
      if (res.redirected && new URL(res.url).pathname !== location.pathname) history.replaceState(null, "", res.url);
      initForm();
      $("#editor").scrollTop = top;
      if (ok) reloadPreview();
    } catch (err) {
      save.disabled = false; save.innerHTML = label;
      alert("Could not save. Check your connection and try again.");
    }
  }

  // Ctrl/Cmd+S saves
  addEventListener("keydown", e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); $("#save-btn")?.click(); }
  });
  initForm();
})();
