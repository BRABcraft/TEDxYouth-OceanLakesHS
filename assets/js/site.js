// Small enhancements only. Every page reads and links correctly without this file.
const $ = (s, el = document) => el.querySelector(s);

// Mobile menu
const menu = $(".menu"), nav = $("#nav");
const setMenu = open => { nav.classList.toggle("open", open); menu.setAttribute("aria-expanded", open); menu.textContent = open ? "Close" : "Menu"; };
menu.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
nav.addEventListener("click", e => e.target.closest("a") && setMenu(false));
addEventListener("keydown", e => { if (e.key === "Escape" && nav.classList.contains("open")) { setMenu(false); menu.focus(); } });

// Drawings: move across one to see how the letters were built
for (const art of document.querySelectorAll(".art")) {
  const sheet = $(".sheet", art), scrub = $("input", art);
  const rest = () => scrub ? scrub.value : parseFloat(art.style.getPropertyValue("--rest"));
  const cut = x => { art.classList.add("live"); art.style.setProperty("--x", x + "%"); };
  sheet.addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse") return;
    const r = sheet.getBoundingClientRect();
    cut(Math.min(100, Math.max(0, (e.clientX - r.left) / r.width * 100)));
  });
  sheet.addEventListener("pointerleave", () => cut(rest()));
  scrub?.addEventListener("input", () => cut(rest()));
}

// Cross out the wrong answers when they come into view
const talk = $(".talk");
if (talk) new IntersectionObserver(([e], o) => { if (e.isIntersecting) { talk.classList.add("seen"); o.disconnect(); } }, { threshold: .5 }).observe(talk);

// Inquiry forms write an email for the visitor to send. Nothing is stored or sent from here.
for (const form of document.querySelectorAll("form.mail")) {
  const said = $(".said", form);
  const compose = () => {
    const f = [...new FormData(form)];
    const body = f.filter(([k]) => k !== "Message").map(([k, v]) => `${k}: ${v}`).join("\n") + "\n\n" + form.elements.Message.value;
    return { subject: form.dataset.subject + (form.elements.Organization ? `: ${form.elements.Organization.value}` : ""), body };
  };
  form.addEventListener("submit", e => {
    e.preventDefault();
    const m = compose();
    location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent(m.subject)}&body=${encodeURIComponent(m.body)}`;
    said.textContent = "Your email app should now have the draft open. If nothing happened, copy the message instead.";
  });
  $("[data-copy]", form).addEventListener("click", async () => {
    if (!form.reportValidity()) return;
    const m = compose();
    try {
      await navigator.clipboard.writeText(`To: ${form.dataset.to}\nSubject: ${m.subject}\n\n${m.body}`);
      said.textContent = "Copied. Paste it into any email app to send it.";
    } catch {
      said.textContent = `Copying is blocked in this browser. Please write to ${form.dataset.to}.`;
    }
  });
}
