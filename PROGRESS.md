# CCTS: Progress Log

## Day 1 (2026-11-28)

### Done today

| Lab | Result | Commit |
|---|---|---|
| Lab 0: TypeScript basics | `CameraPoint` interface, typed array, strict mode on, git set up | `Lab 0: CameraPoint interface` |
| Lab 1: Leaflet map | Map, camera markers with popups, Draw/Clear route buttons | `Phase 1: Leaflet map...` |
| Lab 1.5: migrate to MapLibre | Vector map (Positron style), route drawn from a GeoJSON source | `Change Map Library from leaflet to Maplibre` |

### Current frontend files (`frontend/src/`)

| File | Purpose |
|---|---|
| `types.ts` | `CameraPoint` interface (`id`, `name`, `lat`, `lng`). Field names must match the backend Pydantic model. |
| `cameras.ts` | `CAMERAS`: 4 hard-coded cameras. Will come from the backend in Lab 4. |
| `dom.ts` | `getEl<T>(selector)`: safe element lookup that throws a clear error instead of using `!` |
| `map.ts` | `createMap` (returns a Promise, waits for `'load'`), `addCameraMarkers`, `showRoute`, `clearRoute` |
| `main.ts` | Connects the pieces: awaits the map, adds markers, wires up buttons |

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
- Habits: commit before risky changes, one source of truth, read compiler errors carefully ("never used" often means unfinished code), `console.log` to see which code actually ran, "it compiles" ≠ "it works"

---

## ⚠️ Before starting tomorrow

There are uncommitted changes (the Positron style + `BACKLOG.md` + this file):

```powershell
cd C:\Users\Surap\OneDrive\Desktop\CCTS
git add -A
git commit -m "Positron map style, backlog, progress log"
```

## How to resume

```powershell
cd C:\Users\Surap\OneDrive\Desktop\CCTS\frontend
npm run dev        # open http://localhost:5173
npx tsc            # type-check (should be 0 errors)
```

---

## Next: Lab 2. Camera Node page + first FastAPI endpoint

Goal: a second page plays a traffic video, captures frames with `<canvas>`, and sends them to FastAPI.

What you'll learn:
- A second Vite page (`camera.html`): multi-page setup
- `<video>` + `<canvas>` + `canvas.toBlob()` to capture frames
- `fetch` + `FormData` + `async/await` + `try/catch`, compared with Python's `asyncio` and `requests`
- Python side: create a venv, install FastAPI, write an `UploadFile` endpoint
- Your first **CORS error** (5173 → 8000) and how to fix it with `CORSMiddleware`

Prepare before Lab 2:
- [ ] A short traffic video file (`.mp4`, 10–60 s), public footage or your own recording
- [ ] Python 3.14 is installed. If PyTorch/Ultralytics fails to install later (Lab 3), we'll use a Python 3.12 venv.

---

## Plan review decisions (from Day 1)

These are fixes to the original plan (`plan_roadmap.md`) to keep in mind:

1. **ByteTrack needs closely spaced frames.** One frame every 1–2 s breaks `track_id`. Send about 4–5 frames/s at about 640px wide, and also deduplicate by plate + camera + time window.
2. **One tracker per camera.** `model.track(persist=True)` keeps state inside the model, so keep a `dict[camera_id, YOLO]`.
3. **Matching a car across cameras uses the plate number**, not `track_id`. Normalise plate text (remove spaces and dashes) before comparing.
4. **YOLO and Gemini are slow.** Use `def` endpoints, which FastAPI runs in a thread pool, or background tasks, so frames don't pile up (Lab 4).
5. Generate timestamps on the server, in ISO 8601 UTC.
6. Test only with public or self-recorded footage. Plates and people are personal data.
7. Live routes will grow over time, so update the line in place with `source.setData()` rather than blocking new draws.

## Overall progress

- Frontend: about 20% (Monitor map foundation done; Camera Node page not started)
- Backend: 0%
- AI pipeline: 0%
- See `BACKLOG.md` for post-lab ideas (theme switch button).
