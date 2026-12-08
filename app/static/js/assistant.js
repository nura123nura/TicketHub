(function () {
  const toggle = document.getElementById("chat-toggle");
  const chat = document.getElementById("chat");
  const form = document.getElementById("chat-form");
  const log = document.getElementById("chat-log");
  if (!toggle || !chat) return;

  toggle.addEventListener("click", () => {
    chat.hidden = !chat.hidden;
    if (!chat.hidden) form.question.focus();
  });

  function push(text, who) {
    const div = document.createElement("div");
    div.className = `msg msg--${who}`;
    div.textContent = text;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const question = form.question.value.trim();
    if (!question) return;
    push(question, "me");
    form.question.value = "";
    try {
      const res = await fetch("/api/assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      push(data.answer || "…", "bot");
    } catch (err) {
      push("support@tickethub.kz", "bot");
    }
  });
})();
