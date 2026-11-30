# CCTS: Progress Log

## Day 1 (2026-11-28)

### Done

| Lab | Result | Commit |
|---|---|---|
| Lab 0: TypeScript basics | `CameraPoint` interface, typed array, strict mode on, git set up | `Lab 0: CameraPoint interface` |
| Lab 1: Leaflet map | Map, camera markers with popups, Draw/Clear route buttons | `Phase 1: Leaflet map...` |
| Lab 1.5: migrate to MapLibre | Vector map (Positron style), route drawn from a GeoJSON source | `Change Map Library from leaflet to Maplibre` |

### Concepts learned

- TypeScript = JavaScript + type hints (like mypy). Types are removed before the code runs.
- **Vite does not type-check.** Always run `npx tsc`.
- `const`/`let`, arrow functions (`=>` is like `lambda`), template strings (`` `${x}` `` is like an f-string)
- `for (const x of list)` is like `for x in list`. **Use `of`, not `in`.**
- `.map()` is like a list comprehension. Use `for` when you don't need a new list back.
- **JS has no tuples:** `(a, b)` uses the comma operator and gives `b`. Use `[a, b]`.
- `null` vs `[]` is like SQL's `NULL` vs 0 rows
- Union type `X | null` is like `Optional[X]`. Narrowing works like mypy after `if x is None: raise`.
- Generics `<T extends HTMLElement>` are like `TypeVar(bound=...)` or a C++ template
- Events and callbacks (`addEventListener`); the browser runs an event loop like asyncio's
- Lost reference bug: overwriting your only reference leaves the object alive (the map still holds it) but unreachable
- Promise + `await` are like an asyncio Future. **Anything you await must finish or fail, never hang.**
- MapLibre: **`[lng, lat]` order** (Leaflet was `[lat, lng]`); source + layer is like a table + view
- Bundlers break libraries that guess file paths (Leaflet icons, the MapLibre worker). Fix it by giving the exact URL (`?url` import).
- npm: `dependencies` vs `-D` devDependencies; `@types/*` packages are like `.pyi` stubs or C headers; install what you import yourself

---

## Days 2–3 (2026-11-29 → 2026-11-30)

### Done

| Lab | Result | Commit |
|---|---|---|
| Lab 2A: FastAPI backend | venv (Python 3.14), `GET /api/health`, `POST /api/detect` (receives `camera_id` + image, returns a `DetectResponse`) | `detect endpoint` |
| Lab 2B: Camera Node page | `camera.html`: pick a video + camera, capture a frame with a canvas (max 640px), upload with `fetch` + `FormData`, CORS fixed | `Lab 2B: camera page sends frames to FastAPI` |
| Lab 2C: continuous capture | Start/Stop async loop (~3.8 fps), at most 1 request in flight, adapts to server speed | `continuous capture loop` |
| Race-condition fix | Start is re-enabled only when the old loop has really exited | `Fix: prevent overlapping capture loops` |

### Current files

**Backend (`backend/`)**

| File | Purpose |
|---|---|
| `main.py` | FastAPI app, CORS for `http://localhost:5173`, `DetectResponse` Pydantic model, `/api/health`, `/api/detect` |
| `requirements.txt` | `fastapi[standard]` |
| `.gitignore` | `.venv/`, `__pycache__/`, `*.db` |

**Frontend (`frontend/`)**

| File | Purpose |
|---|---|
| `index.html` + `src/main.ts` | Monitor page (map) |
| `camera.html` + `src/camera.ts` | Camera Node page: video, camera dropdown, Capture & send, Start/Stop loop |
| `src/types.ts` | `CameraPoint`, `DetectResponse` (must match the Pydantic model; `received_at` is a `string` in JSON) |
| `src/cameras.ts` | `CAMERAS`: 4 hard-coded cameras |
| `src/capture.ts` | `captureFrame(video)`: canvas → JPEG `Blob`, longest side scaled to 640px |
| `src/api.ts` | `sendFrame(cameraId, blob)` → `Promise<DetectResponse>`, checks `res.ok` |
| `src/map.ts` | MapLibre: `createMap`, `addCameraMarkers`, `showRoute`, `clearRoute` |
| `src/dom.ts` | `getEl<T>(selector)` |
| `vite.config.ts` | Lists both pages for `npm run build` |

### Concepts learned

**Python / backend**
- venv: activate once per terminal (`.venv\Scripts\Activate.ps1`); never put your own files inside `.venv`
- FastAPI: decorators for routes, `Form()` / `File()` / `UploadFile`, automatic `/docs` page
- Pydantic `BaseModel` is like a dataclass that validates types; return the model, not a dict
- JSON has no date type: Pydantic `datetime` becomes an ISO string, so it's a `string` in TypeScript
- **Client-side validation is for convenience; server-side validation is for safety.** curl bypasses the browser.
- Frames are not stored: they live in memory for one request. Later we keep detection rows in SQLite + vehicle crops as files on disk (store the path, not a BLOB).
- `git check-ignore -v <file>` finds the rule that hides a file

**Browser / TypeScript**
- `<video>` + off-screen `<canvas>` + `drawImage` + `toBlob` to capture a frame
- `Blob` ≈ bytes + MIME type; `FormData` ≈ `requests` `data=` / `files=`
- **`fetch` does not throw on HTTP errors:** check `res.ok` yourself. Don't set `Content-Type` for `FormData`.
- `as SomeType` is a promise to the compiler, not a check
- Optional chaining `a?.[0]`; `try/catch`; `async` arrow functions; `JSON.stringify(x, null, 2)` ≈ `json.dumps(indent=2)`
- Wrapping callback APIs in a Promise (`toBlob`, `setTimeout` → `sleep`). Pass `resolve`, not `resolve()`.
- `void promise` = start it without waiting (like `asyncio.create_task`)
- CSS comes from `import './style.css'` in TypeScript, not a `<link>` tag. Style with **classes**, find with **ids**.

**Architecture lessons**
- **CORS:** origin = scheme + host + port. The browser blocks reading cross-origin responses unless the server sends `Access-Control-Allow-Origin`. It protects users, not servers. The server still processed the request (`200 OK` in the log).
- **Request pile-up:** `setInterval` doesn't wait, so when arrivals exceed the service rate the queue grows forever (measured: 26 in flight, 24.6 s latency). An async loop (send → wait for reply → sleep) self-regulates: 1 in flight, ~1 s.
- `time.sleep` inside `async def` blocks the **whole** FastAPI event loop. That's how CPU-heavy YOLO code behaves, so Lab 3 uses `def` for it.
- **Race condition:** Stop → Start quickly created a second loop while the old one was still alive. The fix is to **wait for the event** (the loop really exiting), not guess with a timer.

### Habits
- Test each side alone before connecting them (Swagger/curl for the backend, then the frontend)
- Commit before risky changes; check `git show --stat HEAD` to see what was really committed
- Remove temporary debug code (like `time.sleep`) before committing
- Comment the *why*, not the *what*; delete leftover hint comments
- Stop servers with Ctrl+C; an old process left running can silently serve old code

---

## How to resume

```powershell
# Terminal 1: backend
cd C:\Users\Surap\OneDrive\Desktop\CCTS\backend
.venv\Scripts\Activate.ps1
fastapi dev main.py            # http://localhost:8000/docs

# Terminal 2: frontend
cd C:\Users\Surap\OneDrive\Desktop\CCTS\frontend
npm run dev                    # http://localhost:5173 (map), http://localhost:5173/camera.html (camera)
npx tsc                        # type-check (should be 0 errors)
```

Test video: `C:\Users\Surap\Downloads\13450758_1080_1920_30fps.mp4` (portrait 1080×1920, busy road from an overpass).

---

## Next: Lab 3. YOLO detection + tracking

Goal: the backend actually finds the vehicles in each frame, gives each one a `track_id`, and the camera page draws the boxes over the video.

Plan:
1. Install Ultralytics into the backend venv (PyTorch is a big download).
2. **Test YOLO alone first** with a small Python script on the video file, with no FastAPI and no browser (same habit as Lab 2).
3. `model.track(persist=True)` + `track_id`; keep only vehicle classes (car, motorcycle, bus, truck).
4. **One tracker per camera** (`dict[camera_id, model]`).
5. `def` vs `async def` for CPU-heavy work (remember the pile-up experiment).
6. Add the boxes to `DetectResponse` (Pydantic + TypeScript interface), then draw them on a canvas over the `<video>`.
7. Later (Lab 3b): crop new vehicles and send them to Gemini for colour / type / plate.

Prepare before Lab 3:
- [ ] Free disk space: about 3 GB (PyTorch + models)
- [ ] A stable internet connection for the first install
- [ ] Optional for Lab 3b: a Gemini API key from Google AI Studio. **Never commit it**: we'll keep it in a `.env` file that git ignores.

---

## Plan review decisions (from Day 1)

These are fixes to the original plan (`plan_roadmap.md`) to keep in mind:

1. **ByteTrack needs closely spaced frames.** One frame every 1–2 s breaks `track_id`. We send about 4 frames/s at max 640px; also deduplicate by plate + camera + time window.
2. **One tracker per camera.** `model.track(persist=True)` keeps state inside the model, so keep a `dict[camera_id, YOLO]`.
3. **Matching a car across cameras uses the plate number**, not `track_id`. Normalise plate text (remove spaces and dashes) before comparing.
4. **YOLO and Gemini are slow.** Use `def` endpoints, which FastAPI runs in a thread pool, or background tasks. The frontend loop already waits for each reply (Lab 2C).
5. Generate timestamps on the server, in UTC. ✅ Done in `/api/detect`.
6. Test only with public or self-recorded footage. Plates and people are personal data.
7. Live routes will grow over time, so update the line in place with `source.setData()` rather than blocking new draws.

## Overall progress

- Frontend: about 45% (map foundation + Camera Node page with capture loop done; live alerts, WebSocket, boxes overlay still to do)
- Backend: about 15% (FastAPI skeleton + upload endpoint; no AI, database or WebSocket yet)
- AI pipeline: 0% (Lab 3)
- See `BACKLOG.md` for post-lab ideas.
