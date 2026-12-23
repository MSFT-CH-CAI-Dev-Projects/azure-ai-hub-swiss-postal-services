export function readPreference<T extends string>(
	key: string,
	guard: (value: unknown) => value is T,
): T | undefined {
	try {
		const value = window.sessionStorage.getItem(key);
		return guard(value) ? value : undefined;
	} catch {
		return undefined;
	}
}

// Presentation choices live only for the browser session. Logout clears them with the other site data.
export function writePreference(key: string, value: string): void {
	try {
		window.sessionStorage.setItem(key, value);
	} catch {
		// Storage can be unavailable. The choice then lasts until the page reloads.
	}
}
