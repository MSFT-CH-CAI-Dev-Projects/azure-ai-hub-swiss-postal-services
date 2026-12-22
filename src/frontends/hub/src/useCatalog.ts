import { useCallback, useEffect, useRef, useState } from "react";
import { type Catalog, Perspective } from "./catalog";

export type CatalogState =
	| { status: "loading" }
	| { status: "ready"; catalog: Catalog }
	| { status: "signed-out" }
	| { status: "error" };

const KNOWN = new Set<string>(Object.values(Perspective));

function isCatalog(body: unknown): body is Catalog {
	if (typeof body !== "object" || body === null || !("demos" in body)) {
		return false;
	}
	const { demos } = body;
	return (
		Array.isArray(demos) &&
		demos.every(
			(demo) =>
				typeof demo === "object" &&
				demo !== null &&
				typeof demo.id === "string" &&
				typeof demo.titleKey === "string" &&
				typeof demo.route === "string" &&
				Array.isArray(demo.perspectives) &&
				demo.perspectives.every(
					(perspective: unknown) =>
						typeof perspective === "string" && KNOWN.has(perspective),
				),
		)
	);
}

export async function fetchCatalog(
	signal?: AbortSignal,
): Promise<CatalogState> {
	try {
		const response = await fetch("/api/catalog", {
			credentials: "same-origin",
			cache: "no-store",
			headers: { Accept: "application/json" },
			signal,
		});
		if (response.status === 401 || response.status === 403) {
			return { status: "signed-out" };
		}
		if (!response.ok) {
			return { status: "error" };
		}
		const body: unknown = await response.json();
		return isCatalog(body)
			? { status: "ready", catalog: body }
			: { status: "error" };
	} catch {
		return { status: "error" };
	}
}

export function useCatalog() {
	const [state, setState] = useState<CatalogState>({ status: "loading" });
	const pending = useRef<AbortController | undefined>(undefined);

	const load = useCallback(() => {
		pending.current?.abort();
		const controller = new AbortController();
		pending.current = controller;
		setState({ status: "loading" });
		void fetchCatalog(controller.signal).then((next) => {
			if (!controller.signal.aborted) {
				setState(next);
			}
		});
	}, []);

	useEffect(() => {
		load();
		return () => pending.current?.abort();
	}, [load]);

	return { state, reload: load };
}
