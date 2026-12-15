// Progressive enhancement hooks for confirmations and UI interactions.
document.addEventListener("submit", (event) => {
    const form = event.target;
    const message = form.getAttribute("data-confirm");
    if (message && !window.confirm(message)) {
        event.preventDefault();
    }
});

// Close menus and inline editors when clicking elsewhere or pressing Escape.
document.addEventListener("click", (event) => {
    document.querySelectorAll("details[open]").forEach((details) => {
        if (!details.contains(event.target)) {
            details.removeAttribute("open");
        }
    });
});

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        document.querySelectorAll("details[open]").forEach((details) => {
            details.removeAttribute("open");
        });
    }
});
