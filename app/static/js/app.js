// Progressive enhancement hooks for confirmations and inline disclosure panels.
document.addEventListener("submit", (event) => {
    const form = event.target;
    const message = form.getAttribute("data-confirm");
    if (message && !window.confirm(message)) {
        event.preventDefault();
    }
});

document.addEventListener("click", (event) => {
    const closeBtn = event.target.closest("[data-close-details]");
    if (!closeBtn) {
        return;
    }
    const details = closeBtn.closest("details");
    if (details) {
        details.open = false;
    }
});
