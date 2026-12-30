# Offline status page

Only the hold notice may be previewed. Every application path uses the same page. The production build does not load the previous dashboard, mock data, maps, auth, external fonts, API clients or downloads. The development server is suspended.

From this directory with dependencies already installed, use `npm run build` then `npm run preview` for a loopback-only preview. Never publish a previous bundle or serve source directories. From the repository root, `python containment/check_ui.py` checks the production build in an isolated browser with Playwright and Chromium preinstalled.

Prior product and performance claims are withdrawn. See the [review record](../containment/PHASE1.md).
