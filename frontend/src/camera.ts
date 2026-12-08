import './style.css';
import { getEl } from './dom.ts';
import { CAMERAS } from './cameras.ts';
import { captureFrame } from './capture.ts';
import { sendFrame } from './api.ts';
import { drawVehicles } from './overlay.ts';

const fileInput = getEl<HTMLInputElement>('#video-file');
const cameraSelect = getEl<HTMLSelectElement>('#camera-select');
const video = getEl<HTMLVideoElement>('#video');
const btnSend = getEl<HTMLButtonElement>('#btn-send');
const output = getEl<HTMLPreElement>('#output');
const overlay = getEl<HTMLCanvasElement>('#overlay');

// ✍️ A: fill the <select> with one <option> per camera
//    for each cam: const option = document.createElement('option');
//                  option.value = cam.id;  option.textContent = `${cam.name} (${cam.id})`;
//                  cameraSelect.append(option);
for (const cam of CAMERAS) {
    const option = document.createElement('option');
    option.value = cam.id;
    option.textContent = `${cam.name} (${cam.id})`;
    cameraSelect.append(option);
}


// B: when a file is chosen, play it
fileInput.addEventListener('change', () => {
    const file = fileInput.files?.[0];
    if (file === undefined) return;
    video.src = URL.createObjectURL(file);   // a temporary local URL for the file; nothing is uploaded
    video.play();
});

// ✍️ C: when btnSend is clicked:
//    try { capture → send (use cameraSelect.value as the id) → show the result in output }
//    catch (err) { show `❌ ${err}` in output, and console.error(err) }
btnSend.addEventListener('click', async () => {
    try {
        const frame = await captureFrame(video);
        const result = await sendFrame(cameraSelect.value, frame);
        output.textContent = JSON.stringify(result, null, 2);
        drawVehicles(overlay, video, result);
    } catch (err) {
        output.textContent = `❌ ${err}`;
        console.error(err);
    }
});

const btnStart = getEl<HTMLButtonElement>('#btn-start');
const btnStop = getEl<HTMLButtonElement>('#btn-stop');
const stats = getEl<HTMLSpanElement>('#stats');

function sleep(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
}


const FRAME_PERIOD_MS = 100;
let running = false;

function setRunning(value: boolean): void {
    running = value;
    btnStop.disabled = !value;
    if (value) {
        btnStart.disabled = true; // Start is only re-enabled when the loop really ends (captureLoop)
    }
}

async function captureLoop(): Promise<void> {
    let sent = 0;
    const loopStarted = performance.now();
    while (running) {
        const started = performance.now();
        try {
            const frame = await captureFrame(video);
            const result = await sendFrame(cameraSelect.value, frame);
            sent++;
            const elapsed = Math.round(performance.now() - started);
            drawVehicles(overlay, video, result);
            output.textContent = JSON.stringify(result, null, 2);
            const fps = sent / ((performance.now() - loopStarted) / 1000);
            stats.textContent = `Sent ${sent} · ${fps.toFixed(1)} fps · last request ${elapsed} ms`;
        } catch (err) {
            output.textContent = `❌ ${err}`;
            console.error(err);
            setRunning(false);
        }
        const workElapsed = Math.round(performance.now() - started);
        await sleep(Math.max(0, FRAME_PERIOD_MS - workElapsed));
    }
    stats.textContent = `Stopped after ${sent} frames`;
    btnStart.disabled = false;
}

btnStart.addEventListener('click', () => {
    setRunning(true);
    void captureLoop();
});

btnStop.addEventListener('click', () => {
    stats.textContent = 'Stopping…';
    setRunning(false);
});


