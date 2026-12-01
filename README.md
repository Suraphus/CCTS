# CCTS: AI Multi-Camera Vehicle Tracker

> 🚧 **Work in progress.** This is a learning project, built step by step. See [Status](#status) for what works today.

CCTS follows vehicles across a network of cameras. Each camera sends video frames to a backend, where AI **detects and tracks** vehicles and reads their **colour, type and licence plate**. When a vehicle on a **watchlist** is seen, the monitor dashboard raises a live alert and draws the vehicle's **route between cameras** on a map.

## How it works

```mermaid
flowchart LR
    subgraph Frontend["Frontend (Vite + TypeScript)"]
        Cam["Camera Node<br/>video → frames"]
        Mon["Monitor Dashboard<br/>map, routes, alerts"]
    end

    subgraph Backend["Backend (Python FastAPI)"]
        API["REST API<br/>/api/detect"]
        YOLO["YOLO + ByteTrack<br/>detect & track"]
        DB[("SQLite<br/>cameras, detections, watchlist")]
        WS["WebSocket hub<br/>/ws/monitor"]
    end

    VLM["Gemini Vision<br/>colour, type, plate"]

    Cam -- "1. frames (~4 fps)" --> API
    API -- "2. detect" --> YOLO
    YOLO -- "3. crop of each new vehicle" --> VLM
    VLM -- "4. structured JSON" --> API
    API -- "5. save sighting" --> DB
    API -- "6. watchlist match" --> WS
    WS -- "7. live alert + route" --> Mon

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef planned fill:#f1f5f9,stroke:#94a3b8,color:#475569,stroke-dasharray: 4 3
    class Cam,Mon,API done
    class YOLO,DB,WS,VLM planned
```

Green boxes are working; grey dashed boxes are planned.

Two design choices:

- **Cars are matched across cameras by plate number.** A tracker's `track_id` only means something within one camera, so the plate (normalised) is what links sightings at different cameras into one route.
- **The AI is only called once per vehicle.** The tracker gives each vehicle a stable ID while it stays in view, so the expensive Vision API call happens once per new vehicle, not once per frame.

## Status

| Feature | Status |
|---|---|
| Monitor map with camera markers and route drawing (MapLibre GL) | ✅ Done |
| Camera Node page: play a video, capture frames, upload them | ✅ Done |
| Continuous capture loop that adapts to server speed (no request pile-up) | ✅ Done |
| FastAPI upload endpoint with validation and CORS | ✅ Done |
| Vehicle detection and tracking (YOLO + ByteTrack) | 🔜 Next |
| Colour / type / plate reading (Gemini Vision, structured output) | ⬜ Planned |
| SQLite storage of sightings | ⬜ Planned |
| Live alerts over WebSocket, routes that grow as a vehicle moves | ⬜ Planned |
| Watchlist management page | ⬜ Planned |

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | [Vite](https://vite.dev/), TypeScript (no UI framework), [MapLibre GL JS](https://maplibre.org/) |
| Backend | Python, [FastAPI](https://fastapi.tiangolo.com/), Pydantic |
| AI (planned) | [Ultralytics YOLO](https://docs.ultralytics.com/) with ByteTrack, Google Gemini Vision |
| Storage (planned) | SQLite |

## Project structure

```
CCTS/
├── backend/
│   ├── main.py              # FastAPI app: /api/health, /api/detect
│   └── requirements.txt
└── frontend/
    ├── index.html           # Monitor dashboard (map)
    ├── camera.html          # Camera Node (video capture)
    └── src/
        ├── main.ts          # Monitor page logic
        ├── camera.ts        # Camera page logic + capture loop
        ├── map.ts           # MapLibre: map, markers, routes
        ├── capture.ts       # Video frame → JPEG
        ├── api.ts           # Calls to the backend
        ├── types.ts         # Shared data types (mirror the backend models)
        └── cameras.ts       # Camera list (temporary, will come from the backend)
```

## Getting started

### Prerequisites

- **Node.js** 20.19 or newer
- **Python** 3.12 or newer (developed on 3.14)

### 1. Backend

```bash
cd backend
python -m venv .venv

# Activate the virtual environment
.venv\Scripts\Activate.ps1      # Windows (PowerShell)
source .venv/bin/activate       # macOS / Linux
```

#### Optional: GPU build of PyTorch (NVIDIA GPUs)

YOLO runs much faster on an NVIDIA GPU. To use one, install the GPU build of PyTorch **before** the other requirements:

```bash
pip install --no-cache-dir torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126
```

- You only need a recent NVIDIA driver. The wheels already include the CUDA libraries, so you don't have to install the CUDA Toolkit.
- **The order matters.** `ultralytics` depends on `torch`. If it's installed first, pip picks the CPU-only build from PyPI, and a later `torch==2.14.1` request counts as "already satisfied", so pip silently keeps the CPU build.
- The download is about 3 GB. `--no-cache-dir` stops pip from keeping a second copy in its cache.

Check that it worked:

```bash
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

You should see `2.14.1+cu126 True`. If you see `+cpu` or `False`, YOLO will fall back to the CPU.

Without an NVIDIA GPU, skip this step. YOLO still works, but runs on the CPU, which is slower.

#### Install and run

```bash
pip install -r requirements.txt
fastapi dev main.py
```

The API runs at http://localhost:8000. Interactive API docs are at http://localhost:8000/docs.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

- Monitor dashboard: http://localhost:5173
- Camera Node: http://localhost:5173/camera.html

### 3. Try it

1. Open the **Camera Node** page.
2. Choose a camera from the dropdown and pick a traffic video file from your computer. The video stays on your machine; only captured frames are sent to your local backend.
3. Click **Capture & send** for a single frame, or **Start** to send frames continuously.

> Use `localhost`, not `127.0.0.1`, in the browser. The backend only allows requests from `http://localhost:5173` (CORS).

## Privacy

Licence plates and people in video are personal data. Test with **public stock footage or video you recorded yourself**. By design, the backend does not store full video frames; it is planned to keep only detection records and a small crop of each vehicle.

## Development log

This project is built in small labs, from TypeScript basics to the full AI pipeline. [`PROGRESS.md`](PROGRESS.md) records what was built each day and the lessons learned; [`BACKLOG.md`](BACKLOG.md) lists ideas for after the core is done.
