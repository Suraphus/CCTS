import type { DetectResponse } from './types.ts';

const API_BASE = 'http://localhost:8000';

export async function sendFrame(cameraId: string, frame: Blob): Promise<DetectResponse> {
    const form = new FormData();
    // ✍️ form.append(name, value) for camera_id
    // ✍️ form.append(name, blob, filename) for frame → filename 'frame.jpg'
    form.append("camera_id", cameraId);
    form.append("frame", frame, "frame.jpg");
    const res = await fetch(`${API_BASE}/api/detect`, { method: 'POST', body: form });

    // ✍️ if (!res.ok) → throw new Error(...) including res.status and await res.text()
    if (!res.ok) {
        throw new Error(`Server error ${res.status}: ${await res.text()}`);
    }

    return (await res.json()) as DetectResponse;
}

export async function resetCamera(cameraId: string): Promise<void> {
    const res = await fetch(`${API_BASE}/api/cameras/${cameraId}/reset`, { method: 'POST' });

    if (!res.ok) {
        throw new Error(`Server error ${res.status}: ${await res.text()}`);
    }
}