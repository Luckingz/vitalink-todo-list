## Summary
<!-- Describe what this PR implements and which task/branch it corresponds to -->

## Target Branch Check
- [ ] This PR targets `develop` (or `develop` -> `main` by the merge lead)
- [ ] I did NOT push/commit directly to `main`

## Functional & Security Checklist
- [ ] No secrets, `.env`, or API keys are included in this PR
- [ ] Passwords use `User.set_password()` / `bcrypt` (never plaintext)
- [ ] All list/item queries enforce ownership (`get_owned_list_or_404` / `get_owned_item_or_404`)
- [ ] Works on both mobile and desktop viewports
- [ ] `pytest` passes locally (`pytest -v`)

## Testing Done
<!-- List test commands run and manual QA steps verified -->
