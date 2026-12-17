// Progressive enhancement hooks for confirmations and UI interactions.
document.addEventListener("submit", (event) => {
    const form = event.target;
    const message = form.getAttribute("data-confirm");
    if (message && !window.confirm(message)) {
        event.preventDefault();
    }
});


// Show / Hide password toggle inside password fields
document.addEventListener("click", (event) => {
    const toggleBtn = event.target.closest("[data-toggle-password]");
    if (!toggleBtn) return;

    const input = document.getElementById(toggleBtn.getAttribute("data-toggle-password"));
    if (!input) return;

    const isHidden = input.type === "password";
    input.type = isHidden ? "text" : "password";
    toggleBtn.textContent = isHidden ? "Hide" : "Show";
    toggleBtn.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
});
