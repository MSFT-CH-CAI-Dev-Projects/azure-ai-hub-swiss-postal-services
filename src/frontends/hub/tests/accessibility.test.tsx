import { cleanup, render, screen } from "@testing-library/react";
import axe from "axe-core";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "../src/App";

describe.each(["azure", "postal"] as const)(
	"accessibility in %s theme",
	(theme) => {
		afterEach(() => {
			cleanup();
			vi.unstubAllGlobals();
		});

		it("has no automated accessibility violations on the landing page", async () => {
			vi.stubGlobal(
				"fetch",
				vi.fn().mockResolvedValue({
					ok: true,
					status: 200,
					json: async () => ({ demos: [] }),
				}),
			);
			sessionStorage.setItem("hub.theme", theme);
			render(<App />);
			await screen.findByText(/Eine spezifizierte Idee/);

			const result = await axe.run(document.body, {
				rules: { "color-contrast": { enabled: false } },
			});
			expect(result.violations.map(({ id, help }) => ({ id, help }))).toEqual(
				[],
			);
		});
	},
);
