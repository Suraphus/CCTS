const MAX_SIDE = 640;   // YOLO works at 640px; sending bigger images just wastes bandwidth

export function captureFrame(video: HTMLVideoElement): Promise<Blob> {
    if (video.videoWidth === 0) {
        throw new Error('Video is not loaded yet');
    }
    // Scale so the LONGER side is at most 640. Your video is portrait (1080×1920) → 360×640.
    const scale = Math.min(1, MAX_SIDE / Math.max(video.videoWidth, video.videoHeight));
    const canvas = document.createElement('canvas');      // an off-screen canvas, never added to the page
    canvas.width = Math.round(video.videoWidth * scale);
    canvas.height = Math.round(video.videoHeight * scale);

    const ctx = canvas.getContext('2d');                  // the drawing API
    if (ctx === null) {
        throw new Error('Canvas 2D is not supported');
    }
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);   // "take a photo" of the current video frame

    // toBlob encodes the canvas as JPEG. It uses an old callback style, so we wrap it in a Promise.
    return new Promise((resolve, reject) => {
        canvas.toBlob((blob) => {
            // ✍️ blob is Blob | null.
            //    null → reject(new Error('Failed to encode frame'))
            //    otherwise → resolve(blob)
            if (blob === null) {
                reject(new Error('Failed to encode frame'))
            }
            else {
                resolve(blob)
            }
        }, 'image/jpeg', 0.8);   // 0.8 = JPEG quality
    });
}