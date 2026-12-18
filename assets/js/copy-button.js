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

// Only the newest copy may write to or clear the shared region.
let showTimer;
let clearTimer;

function announce(text, button) {
  const region = copyAnnouncer();
  // An aria-modal dialog hides everything outside it. Keep the region inside the open dialog.
  const host = button.closest(".modal") ?? document.body;
  if (region.parentNode !== host) host.append(region);
  clearTimeout(showTimer);
  clearTimeout(clearTimer);
  region.textContent = "";
  // A short delay lets the region register the change when the same text repeats.
  showTimer = setTimeout(() => {
    region.textContent = text;
  }, 50);
  clearTimer = setTimeout(() => {
    region.textContent = "";
  }, 2000);
}

function showCopied(button) {
  button.parentNode.querySelectorAll(".copy-note").forEach((n) => n.remove());
  // The visible note is hidden from assistive technology. The live region speaks for it.
  const note = document.createElement("span");
  note.className = "copy-note small ms-1";
  note.setAttribute("aria-hidden", "true");
  note.textContent = button.dataset.copied;
  button.after(note);
  setTimeout(() => note.remove(), 2000);
  announce(button.dataset.copied, button);
}

// Without clipboard access, offer the text for manual copying.
function copyManually(button) {
  window.prompt("", button.dataset.copy);
}

document.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-copy]");
  if (!button) return;
  // The Clipboard API exists only in secure contexts. An http mirror has no navigator.clipboard.
  if (!navigator.clipboard?.writeText) {
    copyManually(button);
    return;
  }
  navigator.clipboard
    .writeText(button.dataset.copy)
    .then(() => showCopied(button), () => copyManually(button));
});
