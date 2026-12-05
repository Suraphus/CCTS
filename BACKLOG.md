# Backlog (after the labs)
- [ ] Theme switch button (light/dark map + toolbar). Watch out: setStyle removes the route layer
- [ ] Capture loop: retry automatically with increasing delays (backoff) when the backend is down, instead of stopping
- [ ] Capture loop: sleep only for what's left of the 250 ms (`Math.max(0, 250 - elapsed)`) to hit exactly 4 fps
- [ ] Rename `cameras.ts` (data) so it's not confused with `camera.ts` (page), e.g. `cameraData.ts`
- [ ] Navigation links between the Monitor and Camera pages
- [ ] One source of truth for cameras: the backend owns the list (SQLite `cameras` table) and serves `GET /api/cameras`; the camera page fills its dropdown from it, replacing `cameras.ts` and the hard-coded `KNOWN_CAMERAS` in `main.py`
- [ ] **Reset a camera's tracker when a new session starts** (page reload, Stop → Start, new video, long pause). Measured: a second run without reset showed 0 vehicles on its first frame and continued IDs from ~469. Options: `POST /api/cameras/{id}/reset` called on Start, a session ID sent with each frame, or auto-reset after N seconds without frames. Decide in Step 6.
- [ ] Generate the TypeScript API types (`DetectResponse`, ...) from FastAPI's `/openapi.json` instead of copying them by hand
