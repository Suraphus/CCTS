import type { DetectResponse } from './types.ts';

export function drawVehicles(canvas: HTMLCanvasElement, video: HTMLVideoElement, result: DetectResponse): void {
    // match the drawing size to the display size (this also clears the old boxes)
    canvas.width = canvas.clientWidth;
    canvas.height = canvas.clientHeight;
    const ctx = canvas.getContext('2d');
    if (ctx === null) return;

    // step 1: where i the picture inside the element? (letterbox)
    const fit = Math.min(canvas.width / video.videoWidth, canvas.height / video.videoHeight);
    const shownW = video.videoWidth * fit;
    const shownH = video.videoHeight * fit;
    const offsetX = (canvas.width - shownW) / 2;
    const offsetY = (canvas.height - shownH) / 2;

    // step 2: upload pixels → screen pixels
    const sx = shownW / result.image_width;
    const sy = shownH / result.image_height;

    ctx.lineWidth = 2;
    ctx.strokeStyle = '#22c55e';
    ctx.fillStyle = '#22c55e';
    ctx.font = '12px sans-serif';
    for (const v of result.vehicles) {
        const [x1, y1, x2, y2] = v.box;     // destructuring: like Python's  x1, y1, x2, y2 = box
        // ✍️ strokeRect(x, y, width, height) for the box, fillText(text, x, y) for "ID label" just above it
        const x = offsetX + x1 * sx
        const y = offsetY + y1 * sy
        const w = (x2 - x1) * sx
        const h = (y2 - y1) * sy

        ctx.strokeRect(x, y, w, h)
        ctx.fillText(`${v.track_id} ${v.label}`, x + (w / 4), y - 4)
    }
}