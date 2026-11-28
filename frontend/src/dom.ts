export function getEl<T extends HTMLElement>(selector: string): T {
    const el = document.querySelector<T>(selector);
    if (el === null) {
        throw new Error(`Element not found: ${selector}`);
    }
    return el;
}