# Browser Verification

Use browser automation only when it actually exists in the environment.
Never assume Playwright/Chromium is installed.

## Preconditions

- Check for existing tooling: `playwright` in `package.json`, installed
  browsers, project e2e scripts. Do not install without permission.
- Start the local dev server only when appropriate, on a known port.
- Never test production systems without explicit authorisation.
- Never expose authenticated sessions or upload screenshots with
  sensitive data.

## Procedure

1. Launch the local server (record the command and port).
2. Open the affected page.
3. Collect: console errors/warnings, failed network requests, request
   payloads, API response shapes.
4. Verify the UI shows the expected values (not just "page loaded").
5. Check loading states and error states.
6. Capture a screenshot only when useful and safe.
7. Confirm the original failure is gone.
8. Close processes you started, where safe.

## Reporting

- Browser test PASSED only when a browser actually ran and the assertions
  held. Otherwise NOT AVAILABLE or NOT RUN with the reason.
- Include console/network evidence in the report (redacted).
- If browser tooling is unavailable, continue with API/unit/build
  verification and state the limitation clearly.
