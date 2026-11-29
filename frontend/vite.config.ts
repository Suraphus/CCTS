import { defineConfig } from 'vite';

export default defineConfig({
    build: {
        rollupOptions: {
            input: {
                monitor: 'index.html',
                camera: 'camera.html',
            },
        },
    },
});