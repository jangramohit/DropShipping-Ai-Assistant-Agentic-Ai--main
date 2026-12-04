# Frontend scope

- [src/App.js](src/App.js) owns manual hash routing. Landing is the default; workspace routes are home/discover/sell/launch/voice/guide. `performance` redirects to launch; the old PerformanceTracker component is not mounted.
- Features own their fetch/polling state. Use [src/presentation.js](src/presentation.js) to present safe service errors. Preserve cleanup on unmount and saved record navigation.
- API base is the build-time `REACT_APP_API_URL`, including `/api/v1`; never expose provider keys through browser configuration.
- CSS layers in App.js end with bauhaus.css. Check mobile overflow, keyboard focus, labels, failure states and reduced motion when changing UI.
- From this directory: `npm run build`; `npm run test:e2e` needs separately started disposable demo services. See [testing](../docs/engineering/testing.md).
- Update the relevant [journey](../docs/product/user-journeys.md) and route context when navigation/data handoff changes. Preserve evidence caveats and explicit sample labels.
