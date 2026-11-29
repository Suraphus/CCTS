import './style.css';
import { getEl } from './dom.ts';
import { CAMERAS } from './cameras.ts';
import { captureFrame } from './capture.ts';
import { sendFrame } from './api.ts';

const fileInput = getEl<HTMLInputElement>('#video-file');
const cameraSelect = getEl<HTMLSelectElement>('#camera-select');
const video = getEl<HTMLVideoElement>('#video');
const btnSend = getEl<HTMLButtonElement>('#btn-send');
const output = getEl<HTMLPreElement>('#output');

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
    } catch (err) {
        output.textContent = `❌ ${err}`;
        console.error(err)
    }
});