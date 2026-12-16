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

## Day 4 (2026-12-01)

### Done

| Step | Result | Commit |
|---|---|---|
| Move project | Fresh `git clone` to `D:\dev\CCTS` (C: had only ~6 GB free) | n/a |
| Lab 3 Step 0: GPU install | New venv (Python 3.14.7); `torch 2.14.1+cu126` + `torchvision 0.29.1+cu126` **before** `ultralytics 8.4.224`; GPU check prints `True`; README "GPU build of PyTorch" section | `add ultralytics, document GPU setup` |
| Lab 3 Step 1A: one frame | `backend/try_yolo.py`: read frame 0 with OpenCV, `predict` with vehicle classes, print class / conf / box, save `r.plot()`. Finds 14 vehicles. | `YOLO vehicle detection on one frame` |

### Concepts learned

**Installing**
- `$env:TMP = ...` only lasts for **that terminal** (like `os.environ` in one process). A new terminal falls back to `C:\...\Temp`.
- PyTorch GPU builds come from PyTorch's own index (`cu126`), not PyPI. **Install them first**: if `ultralytics` pulls in the CPU build, a later `torch==2.14.1` is "already satisfied" and pip **silently** keeps the CPU build (like `INSERT ... ON CONFLICT DO NOTHING`).
- Hardware-specific installs go in the README, not `requirements.txt`. List runtime deps explicitly (`lap`) so nothing gets pip-installed in the middle of a request.

**YOLO / OpenCV**
- `cap.read()` → `(ok, frame)`; `frame` is a NumPy array `(height, width, 3)` in **BGR** order.
- `model.predict(...)` always returns a **list**, one `Results` per input image (like `fetchall()`). We pass one frame, so `r = results[0]`. The `1` in `shape (1, 3, 640, 384)` is the batch size.
- `r.boxes.xyxy / .conf / .cls` are parallel tensors on the GPU; `.tolist()` copies them to Python. Boxes come back in **original** frame pixels.
- COCO vehicle classes: 2 car, 3 motorcycle, 5 bus, 7 truck. `model.names` maps ID → name.
- `r.plot()` = copy `r.orig_img` + `cv2.rectangle` + `cv2.putText` per box; returns a new array. Debug only: the real app sends numbers and the browser draws.
- **Silent failures:** `cap.read()` and `cv2.imwrite()` return `False` instead of raising, so `try/except` can't catch them. Check the return value (same as `fetch` + `res.ok`, or C's `fopen` returning `NULL`). Exit with `raise`/`SystemExit("msg")` (exit code 1), not `exit()` (code 0).

### Measured (yolo26n, RTX 2080 SUPER, test video)

- `imgsz` (YOLO shrinks the longest side to this): 640 → **13.3** vehicles/frame, 20 ms · 960 → 20.1, 20 ms · 1280 → **23.1**, 22 ms. At 640, a 45 px far-away car becomes ~15 px, too small to recognise.
- ⚠️ **Open question for Step 6:** `capture.ts` already shrinks frames to 640 px before upload, so the backend can't use a bigger `imgsz`. Bigger uploads vs. more detections, to be measured.
- ⚠️ **Ultralytics 8.4's default tracker is TrackTrack**, not ByteTrack. It only starts tracks above 0.7 confidence → 2 of 14 vehicles. Always pass `tracker="bytetrack.yaml"`.
- ByteTrack on every frame (30 fps): ~10.5 boxes/frame. Every 8th frame (~4 fps, what the browser sends): **~3.5 boxes/frame**. Low frame rates break tracking (plan-review decision 1) → Step 1C experiment.

---

## Day 5 (2026-12-02)

### Done

| Step | Result | Commit |
|---|---|---|
| Lab 3 Step 1B: tracking | `backend/try_track.py`: `model.track(..., persist=True, tracker="bytetrack.yaml")` on every frame, live `cv2.imshow` window, unique-ID count (517 frames, 113 IDs) | `track vehicles through the video` |
| Lab 3 Step 1C: frame-rate experiment | `backend/try_track_fps.py`: `STEP` skips frames; prints frames read/processed, avg boxes, unique IDs, empty frames, avg ms (warm-up call excluded) | `measure tracking at different frame rates` |

### Concepts learned

- `track` = `predict` + matching boxes to the previous call's boxes by **overlap (IoU)**. Like a JOIN between frame t−1 and t on "boxes overlap most".
- `persist=True` keeps tracker state inside the model between calls (like a C `static`). `persist=False` → a new tracker every call → IDs are just 1..N per frame (`ROW_NUMBER()`, not a primary key).
- `r.boxes.id` is `None` when nothing is confirmed. Check with `is None`, not `== None` (NumPy's `==` compares element-wise).
- **Tensors in sets/dicts are compared by identity**, even 0-d ones from `for i in tensor`. Convert with `.int().tolist()` at the boundary. `set.add(x)` adds one item; `set.update(iterable)` adds each.
- A variable assigned in a loop keeps only the **last** value; averages need running sums (`AVG = SUM / COUNT`). Counters go **before** the loop; check `ok` **before** counting anything.
- Python has no block scope: a `for i in ...` inside the loop overwrote the frame index `i`. Use descriptive names.
- `cv2.waitKey(1)` is what lets the window repaint (like returning control to the browser's event loop). Benchmark with `time.perf_counter()` and exclude the warm-up call (~11 s).
- **ID switches / fragmentation:** one vehicle can get several IDs (occlusion, far-away flicker, leaving the frame). That's why we deduplicate by plate + camera + time window.
- **New tracks are hidden until confirmed** by a match on the next call; unmatched candidates are deleted at once. IDs are used up by candidates, so IDs have gaps (up to 741 for 113 shown). Count with a set, never `max(id)`.
- A metric can "improve" for a bad reason (unique IDs 113 → 30 at low fps). Check it against a second metric.

### Measured (ByteTrack, yolo26n, GPU, test video)

| STEP | fps | avg boxes | unique IDs | empty frames | tracks started → confirmed |
|---|---|---|---|---|---|
| 1 | 30 | 10.5 | 113 | 0 | 748 → 113 |
| 2 | 15 | 10.1 | 76 | 0 | |
| 4 | 7.5 | 8.2 | 57 | 0 | |
| 8 | 3.75 | **3.5** | 30 | 9 | 498 → 30 |

Plain `predict` on every 8th frame still finds 10.7 vehicles: at low fps the **tracker** drops them (cars move too far to overlap, so candidates are never confirmed). Time per `track` call: ~22 ms at any frame rate.

### Decision: send ~10 fps per camera (to be measured in Step 6)

- The ~3.8 fps from Lab 2C comes from our own `FRAME_INTERVAL_MS = 250` sleep in `camera.ts`, not a hardware limit.
- GPU budget: 1000 ms / 22 ms ≈ 45 frames/s **shared by all cameras** → ~11 fps each for 4 cameras. Leave headroom (upload, JPEG decode, Gemini later) → aim for **~8–10 fps**.
- Later optimisation: batch frames from several cameras into one `predict` call.

---

## Day 6 (2026-12-03)

### Done

| Step | Result | Commit |
|---|---|---|
| Lab 3 Step 2A | `/api/detect` decodes the upload (`np.frombuffer` + `cv2.imdecode`) and runs YOLO; plain `def` endpoint; 400 for empty / undecodable uploads; `vehicle_count` in the response | `04edeb3` (committed together with the backlog entries) |
| Lab 3 Step 2B-1 | `KNOWN_CAMERAS`, `models` and `locks` dicts (one tracker + one lock per camera, created at startup); 404 for unknown cameras, checked first; `track` with `persist=True` + ByteTrack; `track_ids` in the response (`[]` when none) | `04edeb3` |

Swagger/curl checks that pass: `raw0.jpg` → 13 vehicles, IDs 1..13, same IDs when sent again · black image → 0 vehicles, `[]` · unknown camera → 404 · empty file → 400 · non-image → 400.

### Concepts learned

- Load the model **once at module level**, not per request (per request = new tracker every frame + seconds of loading).
- **`def` vs `async def`:** YOLO in an `async def` blocked `/api/health` for 1.77 s; in a `def` (thread pool) it answered in 3 ms. In a `def`, read uploads with `frame.file.read()`.
- `np.frombuffer` views bytes as a `uint8` array (like casting a `char*`); `cv2.imdecode` turns JPEG bytes into a BGR frame. It returns `None` for garbage but **raises** for empty bytes, so check `if not data` first.
- **4xx = the client's mistake, 5xx = a server bug.** Uncaught exceptions become 500; the traceback is in the server terminal, not in the response.
- `None` ≠ empty: `b''` is a value with no content (SQL `''` vs `NULL`).
- **Race conditions:** two threads tracking on the same model corrupt its state → one `threading.Lock` per camera (`with` = `std::lock_guard`). Creating models on demand is a check-then-act race → create them all at startup. Rule: one camera = one sender.
- Check cheap things first (camera ID before reading/decoding the upload).
- A variable assigned only inside an `if` doesn't exist on the other path (`UnboundLocalError`; in C it would be an uninitialised variable).
- Frontend and backend can't import each other's code; they only share HTTP + JSON. The backend should own shared data (see `BACKLOG.md`).
- Check `git status` after `git add`, before committing.

### Measured (prototype, browser-sized 360×640 JPEGs over HTTP)

- First request ever: ~9 s (startup); first request for a new camera: 0.34 s; normal request: ~24 ms (21 ms YOLO).
- 10 fps (every 3rd frame): 8.8 vehicles/frame. Two cameras at once: identical results, 31–32 ms per request (shared GPU).
- curl to `localhost` costs ~200 ms extra on Windows (tries IPv6 first); use `127.0.0.1` when timing with curl.

---

## Day 7 (2026-12-05)

### Done

| Step | Result | Commit |
|---|---|---|
| Lab 3 Step 2B-2 | `backend/send_frames.py cam-1 3`: plays the browser's role (every Nth frame → resize to 640 → JPEG 80 → `httpx` POST). Result at 10 fps: 173 sent, 8.77 vehicles/frame, 64 unique IDs, ~28 ms per request. | `Lab 3 Step 2B-2: send_frames.py test client` |

### Concepts learned

- `cv2.resize` takes `(width, height)`; `frame.shape` is `(height, width, 3)`. `cv2.imencode` is the opposite of `imdecode` (and of `toBlob`), and returns `(ok, buffer)`.
- `httpx` ↔ `fetch`: `data=` / `files=` ≈ `FormData`; `raise_for_status()` raises on 4xx/5xx itself (`fetch` doesn't). One `httpx.Client` around the loop reuses the connection (like a connection pool).
- JSON IDs are already plain `int`s, so they go straight into a set (`.update(list)`).
- Bracket the divisor: `total / (n - 1)`, not `total / n - 1`.
- Timings vary run to run (other programs, GPU clocks, server state). Compare several runs; one number is noise.
- **Stale tracker state:** a second run without restarting the server showed **0 vehicles on its first frame** and IDs from ~469, because the tracker didn't know the video started over (only a brand-new tracker confirms everything on its first frame). → `BACKLOG.md`: reset the tracker per session, decide in Step 6.

---

## Days 8–9 (2026-12-07 → 2026-12-08)

### Done

| Step | Result | Commit |
|---|---|---|
| Test 2: two cameras at once | cam-2 and cam-4 in parallel: both 173 sent / 8.78 vehicles / 64 IDs, first IDs `[1..13]`, ~32 ms (vs ~25 ms alone: shared GPU). Trackers are independent, locks don't block each other. | n/a |
| Lab 3 Step 2C | `Vehicle` model (`track_id`, `label`, `confidence`, `box` = xyxy ints) and `vehicles: list[Vehicle]` in `DetectResponse`; removed duplicated `vehicle_count` / `track_ids`; `send_frames.py` and `types.ts` updated, `npx tsc` 0 errors | `Lab 3 Step 2C: return the full vehicle list` |
| Lab 3 Step 2D | `lifespan` warms each model with `predict` on a black 640×360 image at startup (~3.6 s). First request: 2.9 s → 0.3 s, IDs still `[1..13]` | `Lab 3 Step 2D: warm up models at startup` |

### Concepts learned

- Nested Pydantic models = struct in a struct / one-to-many. Build them with **named** arguments; a plain list isn't a `Vehicle`. Pydantic validates the **response** too (rejected `confidence: int` for 0.88 and float boxes), which is a feature.
- Don't store the same fact twice (`vehicle_count` = `len(vehicles)`). Removing fields is a **breaking change**: every client (`send_frames.py`, `types.ts`) must follow. Python `int`/`float` → TS `number`.
- Box coordinates are in pixels of the **uploaded** image (360×640), not the video element. The browser must scale them.
- `fastapi dev` = reloader process + worker. If the worker dies during a reload, the port stays open but nothing answers (requests time out). Read the terminal, Ctrl+C, restart. Use `fastapi run` when not editing.
- `lifespan`: code before `yield` runs once at startup (requests wait for it), after `yield` once at shutdown (like `__enter__`/`__exit__`, RAII). Define it before `app = FastAPI(lifespan=...)`.
- Warm up with `predict`, **not `track`**: a `track` warm-up used up the tracker's "frame 1" on a black image, so the first real frame returned `[]`. A warm-up must not change state real requests depend on (cache with `SELECT`, never `INSERT`).
- A second `app = FastAPI(...)` silently replaced the one with `lifespan` (lost reference again).
- `print` to a file is buffered, so log order in a file can differ from the real order.
- **Memory:** each server with 4 models + PyTorch uses ~3.4 GB of commit. With two servers + apps, Windows' commit limit (RAM + page file, 24 GB) was nearly full and OpenCV failed with "Insufficient memory". Watch Task Manager → Memory → Committed.

---

## Days 10–11 (2026-12-08 → 2026-12-09)

### Done

| Step | Result | Commit |
|---|---|---|
| Lab 3 Step 6A: boxes overlay | `image_width` / `image_height` in `DetectResponse`; `<canvas id="overlay">` on top of the `<video>` in a `.video-wrap` (relative / absolute, `pointer-events: none`); `overlay.ts` `drawVehicles()` does the letterbox maths and draws `track_id label` boxes. Single frame lines up exactly. | `620ec5e` |
| Lab 3 Step 6B: ~10 fps | `FRAME_PERIOD_MS = 100`; the loop sleeps only for what's left (`Math.max(0, period - elapsed)`); stats show sent / fps / last request ms. Browser: ~9.5 fps, ~30 ms per request. | `60c596a` |
| Lab 3 Step 6C: tracker reset | `POST /api/cameras/{camera_id}/reset` (404 for unknown cameras; works for a camera that never tracked). `send_frames.py` resets first: two runs in a row both give IDs `[1..13]`, 173 / 8.78 / 64. Browser: Start resets, then starts the loop; new video mid-run resets too. | `791165e`, `6afcfb4` |

### Concepts learned

- **Canvas drawing size vs CSS size:** `canvas.width` / `height` are pixels you draw on; CSS only stretches them. Set `canvas.width = canvas.clientWidth` before drawing, or the boxes are scaled twice.
- **Letterbox maths** (`object-fit: contain`): `fit = min(cw / vw, ch / vh)`, shown size = video size × fit, offset = (canvas − shown) / 2, then scale boxes by shown size / uploaded image size.
- At 4 fps the boxes visibly lag and miss vehicles; at 10 fps they follow much better (decision from Step 1C confirmed by eye).
- Chrome does **not** pay the ~200 ms `localhost` penalty that `curl` does on Windows (~28 ms requests).
- Chrome throttles timers in background tabs, so the loop slows down when the tab is hidden.
- **Every `await` opens a gap where other code can run.** Three races in one step: double-click on Start (disable the button *before* the `await`), the dropdown changing mid-run (lock it, and read `cameraId` once at Start and pass it in), the order of "new video" vs "reset" (change `src` first, then reset, so mixed frames land in the tracker that gets wiped).
- After `video.src` changes, `videoWidth` is 0 for ~15 ms. That's "not ready yet", not an error: skip the frame (`sleep` **before** `continue`, or the loop spins and freezes the tab) and show `loading` so the screen tells the truth.
- `if` without braces: only the next statement belongs to it (like C, unlike Python's indentation). Always use `{}`.
- REST path parameters (`/api/cameras/{camera_id}/reset`): the ID lives in the URL, so don't send it again in a body.

---

## Day 12 (2026-12-10): tracking experiments

### Done

| Step | Result | Commit |
|---|---|---|
| E1: `experiment.py` | Standalone copy of the server pipeline (every 3rd frame → resize → JPEG 80 → decode → `track`), settings via `argparse` (`--step --side --imgsz --fp16 --tracker --show`). Baseline = `send_frames.py` exactly: 173 / 8.78 / 64. Prints boxes per ID and "jumps" (an ID moving > 1 box size between frames). | `3f0bc39` |
| E2–E3: measurements | Table below | `3f0bc39` |
| E4: adopted | Server `imgsz=960` + `trackers/bytetrack_match09.yaml` (path from `Path(__file__).parent`); browser and `send_frames.py` upload 960 px. Real server: **14.28 vehicles/frame (was 8.78), 66 IDs, first frame `[1..19]`, ~30 ms per request (was ~25)**. Visual check: more far cars boxed, no ID switches seen. | `3f0bc39` |

### Results (10 fps, yolo26n, GPU)

| Run | Boxes/frame | IDs | Boxes/ID | Jumps | ms | KB/frame |
|---|---|---|---|---|---|---|
| 640 baseline (×2) | 8.78 | 64 | 23.7 | | 20.5–20.8 | 57 |
| 640 `fp16` | 8.84 | 66 | | | 22.6 (slower) | 57 |
| 640 BoT-SORT | 9.20 | 62 | | | 26.6 | 57 |
| 960 upload, imgsz 640 | 9.43 | 69 | | | 21.8 | 104 |
| **960 / 960** | 12.80 | 85 | 26.0 | 1 | 22.8 | 104 |
| 960 + `match_thresh 0.9` | **14.28** | **66** | **37.4** | 2 | ~22 | 104 |
| 960 + `match_thresh 0.7` | 10.20 | 149 | 11.9 | | 21.1 | 104 |
| 960 + `track_buffer` 10 / 60 | ≈12.8 | ≈85 | ≈26 | | ≈ | 104 |
| 960 + `new_track_thresh 0.5` | 11.38 | 56 | 35.2 | | 21.0 | 104 |

### Concepts learned

- **Predict before you measure**, and measure the noise first: run the baseline several times. Boxes and IDs are deterministic (same input → same output); ms varies ~±1–2 ms within a session, more between sessions.
- **FP16** (`quantize=16`, which replaced the deprecated `half=True`) = C's `half` vs `float`. It made the nano model *slower*: the GPU maths is only a small part of each call. Optimise the slow part, so measure first.
- **Where you shrink matters:** JPEG at 960 then shrinking to 640 beat JPEG at 640 (+7%), because shrinking averages away JPEG artefacts that hurt small, far cars.
- **More unique IDs is ambiguous:** new vehicles (good) or broken tracks (bad). **Boxes per ID** (`COUNT(*) / COUNT(DISTINCT id)`, an ID has at most one box per frame) tells them apart: broken tracks make it fall.
- `match_thresh` is a **cost** limit (cost = 1 − similarity), so higher = looser. With `fuse_score: True`, similarity = IoU × confidence, so `match_thresh` mostly decides how weak a detection may be and still continue its track (far cars). Cars move only ~0.1 box sizes between frames at 10 fps. My first "fast cars" explanation was wrong until measured.
- `track_buffer` has no effect here: nothing hides the cars in this video. It would matter at a busy junction.
- **Our numbers can't see ID swaps** (no new ID is created). Jump detector: distance moved ÷ box size > 1 → suspicious. It still misses swaps between touching cars, so eyes stay the final check.
- One change at a time: a reused YAML file kept an old change (`new_track_thresh 0.5`). Use one file per experiment, named after the change.
- Warm-up size doesn't matter in PyTorch (measured: first 960 call ~245 ms after a 640 or a 960 warm-up). With TensorRT (fixed shapes) it would.
- `Path(__file__).parent / "trackers" / ...` makes a path independent of the current directory (like `fopen` with a relative path in C). After defining a constant, check it's actually used.
- A comment that contradicts the code is worse than none; recompute numbers in comments (1080×1920 × 0.5 = 540×960).

---

## Days 13–14 (2026-12-13 → 2026-12-14): Lab 3b starts (Gemini)

### Done

| Step | Result | Commit |
|---|---|---|
| 3b-0: key + SDK | `.env` added to `backend/.gitignore` **before** creating `backend/.env` (`GEMINI_API_KEY=...`); checked with `git check-ignore -v`. `google-genai` + `python-dotenv` in `requirements.txt`. `try_gemini_models.py` lists the models the key can use. | `20d60a2` |
| 3b-1: one crop | `try_gemini_crop.py`: frame 0 at full resolution → YOLO `imgsz 960` → biggest box → `frame[y1:y2, x1:x2]` → JPEG 90 → Gemini with `response_schema=VehicleInfo` (`color`, `vehicle_type: Literal[...]`, `plate: str \| None`), `temperature=0`. `resp.parsed` is a real `VehicleInfo`. Model in one constant: `GEMINI_MODEL = "gemini-3.5-flash-lite"`. | `20d60a2` |

### Measurements (same crop: grey SUV close to the camera)

| Model | Time per call | Notes |
|---|---|---|
| `gemini-3.8-flash` | **82–116 s** | "thinking" model: 254–665 hidden thought tokens, plus probably queueing on the free tier |
| `gemini-3.7-flash` | 9.2 s | thinking (397 tokens) |
| `gemini-3.1-flash-lite` | 2.9 s | |
| **`gemini-3.5-flash-lite`** | **0.8–1.0 s** | no thinking; same colour / type / plate as the big models on this (easy) crop |
| `gemini-3.5-flash`, `3.6-flash` | | `503 UNAVAILABLE` (high demand) |

- Same crop, same model, `temperature=0`, three runs: plate `DL03M0946` once, `DD03M0946` twice (and colour `dark grey` once). Other runs varied only in spacing (`DD03 M 0946` vs `DD03M0946`).
- Free tier for `gemini-3.5-flash-lite`: **15 requests/minute, 250K tokens/minute, 500 requests/day**. One call ≈ 1,100 tokens, so **requests** are the limit. 66 vehicles at 1 call each = 66 / 15 = **4.4 minutes** for a 17-second clip; a 3-crop vote = 13.2 min and only ~2.5 runs per day.

### Concepts learned

- Secrets live in environment variables (`getenv` in C, `os.environ` in Python); `.env` + `load_dotenv()` is a convenience. Ignore the file **before** creating it; never print the key.
- Ask the API which models exist (`client.models.list()`) instead of trusting blog posts. `...-image` / `nano-banana` models *generate* images; we need models that *read* them.
- Images are NumPy arrays indexed `[row, column]` = `[y, x]`: `frame[y1:y2, x1:x2]` (a slice needs the array name in front). Box coordinates must be ints to slice.
- "Keep the best so far" loops update the best item **and** the best score. Don't name a variable `max` (it replaces the built-in).
- `Literal[...]` = enum / SQL `CHECK IN`; `Field(description=...)` is sent to Gemini, so descriptions are instructions. A field forced to be a string invites invented plates: allow `null` and say "don't guess".
- "Newest / smartest" isn't "best for the job": a thinking model wasted ~100 s on "what colour is this car".
- `temperature=0` does **not** guarantee identical answers, and a model can't reliably say when it's guessing. One misread character = a different car when matching by plate → **normalise** plates (uppercase, no spaces/dashes) and **vote across crops from different frames of the same track** (new evidence), not the same crop re-asked (same evidence). Accept only a clear majority (`Counter.most_common`, SQL `GROUP BY ... HAVING COUNT(*) >= 2`), else `null`.
- Units: RPM is per **minute** (66 calls at 15 RPM = 4.4 min, not 66 s).
- Gemini is far slower than YOLO (1 request per 4 s vs ~45 frames/s) → never call it inside `/api/detect`; use a **queue + rate limiter**, accept results that arrive late (but bounded), one call per vehicle with the best crop.
- "Biggest box" is only a proxy for "best crop": motion blur (close cars move more pixels), boxes cut at the frame edge, steep top-down angle right under the camera, occlusion. Sharpness score: variance of `cv2.Laplacian` (compare within one track only).
- Tracker quality matters per ID: a **break** wastes calls but keeps true data (fix by deduplicating by plate); a **swap** mixes two cars' crops → wrong data. Two confident, different plates under one ID = a swap detector.
- Decision: stay on the free tier; design for few calls first. Google AI Pro is for the Gemini app, not the API (the API tier belongs to the Cloud project behind the key).

---

## How to resume

```powershell
# Terminal 1: backend
cd D:\dev\CCTS\backend
.venv\Scripts\Activate.ps1
python try_yolo.py             # Lab 3 YOLO experiments
python experiment.py --side 960 --imgsz 960 --tracker trackers/bytetrack_match09.yaml   # measure a setting
fastapi dev main.py            # http://localhost:8000/docs

# Terminal 2: frontend
cd D:\dev\CCTS\frontend
npm run dev                    # http://localhost:5173 (map), http://localhost:5173/camera.html (camera)
npx tsc                        # type-check (should be 0 errors)
```

For big `pip install`s, first set `$env:TMP = 'D:\dev\tmp'; $env:TEMP = 'D:\dev\tmp'` in that terminal.

Test video: `C:\Users\Surap\Downloads\13450758_1080_1920_30fps.mp4` (portrait 1080×1920, busy road from an overpass).

---

## Now: Lab 3. YOLO detection + tracking

Goal: the backend actually finds the vehicles in each frame, gives each one a `track_id`, and the camera page draws the boxes over the video.

Plan:
1. ✅ Install Ultralytics into the backend venv (Step 0).
2. **Test YOLO alone first** with a small Python script on the video file, with no FastAPI and no browser (same habit as Lab 2).
   - ✅ 1A: detect vehicles in one frame
   - ✅ 1B: track through the whole video, IDs in a live window
   - ✅ 1C: frame-rate experiment → decision: ~10 fps per camera
   - ✅ Step 2A: YOLO in `/api/detect` (decode, `def`, 400s)
   - ✅ Step 2B-1: one tracker + lock per camera, 404, `track_ids`
   - ✅ Step 2B-2: `send_frames.py`; Test 2 (two cameras at once) passed
   - ✅ Step 2C: full vehicle list in the response
   - ✅ Step 2D: warm-up at startup
   - ✅ Step 6A: boxes overlay on the camera page
   - ✅ Step 6B: ~10 fps loop
   - ✅ Step 6C: tracker reset on Start / new video
   - ✅ Experiment session (Day 12): 960 px uploads + `imgsz 960` + `match_thresh 0.9` adopted
   - ✅ Lab 3b-0: Gemini key in `backend/.env`, SDK installed, model list
   - ✅ Lab 3b-1: one crop → Gemini → `VehicleInfo` (`gemini-3.5-flash-lite`, ~1 s)
   - **▶ Next: Lab 3b-2, part 1: the crop collector** (zero Gemini calls). Track the video, save **every** crop of a few track IDs to a folder with box size, Laplacian sharpness and "touches the edge" in the name; look at them and choose the "best crop" rule from evidence. Check that each ID is one car the whole time.
   - Then 3b-2 part 1.5: compare a **local plate reader** (fast-alpr: YOLOv9-tiny plate detector + fast-plate-ocr, ONNX, no quota, crops stay on the PC) with Gemini on the same saved crops. First test (Day 15, `crop.jpg`, CPU): **123 ms**, read `DD03M094` (one character short of Gemini's `DD03M0946`), one character at confidence 0.45; on the full 1080×1920 frame it found **0 plates** (plates too small), so it must read vehicle crops. Idea to test: local reader on every frame of a track + vote + per-character confidence for plates; Gemini once per vehicle for colour / type only.
   - Then 3b-2 part 2: one call per track with the best crop, plate normalisation, a vote only when uncertain, saved crops reused for model comparisons. 3b-3: queue + rate limiter (15 RPM) in the server, results late but bounded (e.g. < 60 s).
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

- Frontend: about 55% (map foundation + Camera Node page with ~10 fps capture loop, boxes overlay and tracker reset; live alerts and WebSocket still to do)
- Backend: about 30% (YOLO + ByteTrack per camera in `/api/detect`, warm-up, reset endpoint; no database or WebSocket yet)
- AI pipeline: about 40% (detection + tracking live end to end; one crop read by Gemini in a standalone script; crop selection, voting and the server queue next)
- See `BACKLOG.md` for post-lab ideas.
