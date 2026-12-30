# Deployment and portfolio acceptance checklist

This is a checklist, not a claim that deployment or testing already happened. Record results only after observing them.

## Before public deployment

- [ ] Local backend tests and frontend build/lint pass.
- [ ] GitHub Actions manual hosted demo build succeeds if run.
- [ ] Render Blueprint selects exactly one Free web service with no paid disk or other paid resources.
- [ ] No secrets, database files, genuine personal records or credentials are committed.
- [ ] Public site clearly identifies the ephemeral demonstration.

## After deployment

- [ ] Open the actual assigned HTTPS URL and wait for cold startup.
- [ ] Run `python -B scripts/smoke_check.py <actual-origin> --wait 120`.
- [ ] Create a dedicated fictitious demonstration account with a unique password.
- [ ] Choose an empty fictional month and load sample data.
- [ ] Add, edit and filter transactions; test CSV preview and import.
- [ ] Verify budgets, goals, templates, print preview and account export.
- [ ] Sign out; confirm access requires a new session.
- [ ] Record the actual URL and test date in the README only after successful verification.
- [ ] Recheck the service after a restart; expect free demo records to be reset.

## Capture portfolio screenshots

Use a representative desktop viewport and a mobile viewport. Capture your own running application after loading fictional data. Do not expose real names, emails, passwords, tokens, private URLs or personal records. Do not represent a mockup as a working screenshot.

- Financial overview with populated charts and CSS 3D scene.
- Transaction history and CSV import preview.
- Budget progress, goals and historical trend views.
- Mobile dashboard and printable monthly report.

Save sanitized PNG screenshots under a `docs/screenshots/` directory, then link the actual files from the README. Include only screenshots that exist.

## Presentation talking points

- Explain integer-paise storage, account-scoped queries, idempotent import batches and transactional savings history.
- State that the public demonstration has fictional data and ephemeral storage.
