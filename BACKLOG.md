# Backlog (after the labs)
- [ ] Theme switch button (light/dark map + toolbar). Watch out: setStyle removes the route layer
- [ ] Capture loop: retry automatically with increasing delays (backoff) when the backend is down, instead of stopping
- [ ] Capture loop: sleep only for what's left of the 250 ms (`Math.max(0, 250 - elapsed)`) to hit exactly 4 fps
- [ ] Rename `cameras.ts` (data) so it's not confused with `camera.ts` (page), e.g. `cameraData.ts`
- [ ] Navigation links between the Monitor and Camera pages
