// Copy the data-copy value of a button to the clipboard.
document.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-copy]");
  if (!button) return;
  navigator.clipboard.writeText(button.dataset.copy).then(
    () => {
      button.parentNode.querySelectorAll(".copy-note").forEach((n) => n.remove());
      const note = document.createElement("span");
      note.className = "copy-note small ms-1";
      note.setAttribute("role", "status");
      note.textContent = button.dataset.copied;
      button.after(note);
      setTimeout(() => note.remove(), 2000);
    },
    // Without clipboard access, offer the text for manual copying.
    () => window.prompt("", button.dataset.copy),
  );
});
