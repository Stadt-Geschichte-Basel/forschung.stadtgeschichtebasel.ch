// Copy the data-copy value of a button to the clipboard.
// A persistent live region announces the result. Screen readers miss regions that appear with their text.
function copyAnnouncer() {
  let region = document.getElementById("copy-status");
  if (!region) {
    region = document.createElement("div");
    region.id = "copy-status";
    region.className = "visually-hidden";
    region.setAttribute("role", "status");
    region.setAttribute("aria-live", "polite");
    region.setAttribute("aria-atomic", "true");
    document.body.append(region);
  }
  return region;
}

// Create the region when the page loads, so that screen readers register it before the first copy.
copyAnnouncer();

document.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-copy]");
  if (!button) return;
  navigator.clipboard.writeText(button.dataset.copy).then(
    () => {
      button.parentNode.querySelectorAll(".copy-note").forEach((n) => n.remove());
      // The visible note is hidden from assistive technology. The live region speaks for it.
      const note = document.createElement("span");
      note.className = "copy-note small ms-1";
      note.setAttribute("aria-hidden", "true");
      note.textContent = button.dataset.copied;
      button.after(note);
      const region = copyAnnouncer();
      region.textContent = "";
      // A short delay lets the region register the change when the same text repeats.
      setTimeout(() => {
        region.textContent = button.dataset.copied;
      }, 50);
      setTimeout(() => {
        note.remove();
        region.textContent = "";
      }, 2000);
    },
    // Without clipboard access, offer the text for manual copying.
    () => window.prompt("", button.dataset.copy),
  );
});
