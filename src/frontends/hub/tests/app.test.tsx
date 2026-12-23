import {
	cleanup,
	fireEvent,
	render,
	screen,
	waitFor,
	within,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../src/App";
import { createFormatters } from "../src/i18n/format";
import { MESSAGES } from "../src/i18n/I18nProvider";
import {
	LANGUAGE_NAMES,
	LANGUAGES,
	type Language,
} from "../src/i18n/languages";

function response(status: number, body: unknown) {
	return {
		ok: status >= 200 && status < 300,
		status,
		json: async () => body,
	};
}

function setCatalogResponse(...results: ReturnType<typeof response>[]) {
	const fetchMock = vi.fn();
	for (const result of results) {
		fetchMock.mockResolvedValueOnce(result);
	}
	vi.stubGlobal("fetch", fetchMock);
	return fetchMock;
}

describe("hub shell", () => {
	beforeEach(() => {
		sessionStorage.clear();
		document.documentElement.removeAttribute("data-theme");
		document.documentElement.lang = "";
	});

	afterEach(() => {
		cleanup();
		vi.unstubAllGlobals();
	});

	it("changes language and theme by keyboard without refetching the catalog", async () => {
		const user = userEvent.setup();
		const fetchMock = setCatalogResponse(response(200, { demos: [] }));
		render(<App />);
		await screen.findByText(MESSAGES.de.catalog.emptyText);

		await user.tab();
		expect(document.activeElement?.textContent).toContain(MESSAGES.de.nav.skip);
		await user.tab();
		await user.tab();
		await user.tab();
		await user.tab();
		await user.tab();
		expect(document.activeElement).toBe(
			screen.getByRole("button", { name: "EN English" }),
		);
		await user.keyboard("{Enter}");
		expect(document.documentElement.lang).toBe("en");
		expect(screen.getByText(MESSAGES.en.catalog.emptyText)).toBeTruthy();

		await user.tab();
		await user.tab();
		expect(document.activeElement?.textContent).toBe("Postal");
		await user.keyboard("{Enter}");
		expect(document.documentElement.dataset.theme).toBe("postal");
		expect(sessionStorage.getItem("hub.language")).toBe("en");
		expect(sessionStorage.getItem("hub.theme")).toBe("postal");
		expect(fetchMock).toHaveBeenCalledTimes(1);
	});

	it("shows the empty catalog honestly", async () => {
		setCatalogResponse(response(200, { demos: [] }));
		render(<App />);

		expect(await screen.findByText(MESSAGES.de.catalog.emptyText)).toBeTruthy();
		expect(
			screen.getByRole("heading", { name: /Noch keine Demo freigegeben/ }),
		).toBeTruthy();
	});

	it("announces the loading state while the catalog request is pending", () => {
		vi.stubGlobal("fetch", vi.fn().mockReturnValue(new Promise(() => {})));
		render(<App />);

		expect(
			screen.getByRole("status", { name: MESSAGES.de.catalog.loading }),
		).toBeTruthy();
	});

	it("shows a populated catalog with translated perspectives and a title-key fallback", async () => {
		setCatalogResponse(
			response(200, {
				demos: [
					{
						id: "uc-999",
						titleKey: "uc-999.title",
						route: "/demos/uc-999",
						perspectives: ["operations", "service"],
					},
				],
			}),
		);
		render(<App />);

		const link = await screen.findByRole("link", {
			name: /Demo öffnen: uc-999.title/,
		});
		expect(link.getAttribute("href")).toBe("/demos/uc-999");
		expect(screen.getByText("uc-999.title")).toBeTruthy();
		expect(screen.getByText(MESSAGES.de.perspectives.operations)).toBeTruthy();
		expect(screen.getByText(MESSAGES.de.perspectives.service)).toBeTruthy();
	});

	it("shows an error and retries the catalog request", async () => {
		const user = userEvent.setup();
		const fetchMock = setCatalogResponse(
			response(503, {}),
			response(200, { demos: [] }),
		);
		render(<App />);

		expect((await screen.findByRole("alert")).textContent).toContain(
			MESSAGES.de.catalog.errorText,
		);
		await user.click(
			screen.getByRole("button", { name: MESSAGES.de.catalog.retry }),
		);
		expect(await screen.findByText(MESSAGES.de.catalog.emptyText)).toBeTruthy();
		expect(fetchMock).toHaveBeenCalledTimes(2);
	});

	it("shows the signed-out state for an unauthorised catalog response", async () => {
		setCatalogResponse(response(401, {}));
		render(<App />);

		expect((await screen.findByRole("alert")).textContent).toContain(
			MESSAGES.de.catalog.signedOutText,
		);
	});

	it("discards the open view without cancelling the native sign-out POST", async () => {
		const fetchMock = setCatalogResponse(response(200, { demos: [] }));
		render(<App />);
		await screen.findByText(MESSAGES.de.catalog.emptyText);

		const form = screen
			.getByRole("button", { name: MESSAGES.de.footer.signOut })
			.closest("form");
		if (!form) throw new Error("Missing sign-out form");
		expect(form.method).toBe("post");
		expect(form.getAttribute("action")).toBe("/auth/logout");
		expect(fireEvent.submit(form)).toBe(true);
		expect(form.isConnected).toBe(true);
		expect(screen.queryByText(MESSAGES.de.catalog.emptyText)).toBeNull();
		expect(screen.getByRole("heading").textContent).toBe(
			MESSAGES.de.catalog.signedOutText,
		);
		const home = screen.getByRole("link", { name: MESSAGES.de.nav.home });
		expect(home.getAttribute("href")).toBe("/");
		expect(document.activeElement).toBe(home);
		expect(fetchMock).toHaveBeenCalledOnce();
	});

	it.each(LANGUAGES)("uses Swiss time, numbers and CHF in %s", (language) => {
		const instant = "2026-01-02T03:04:00Z";
		const formats = createFormatters(language);

		expect(formats.date(instant)).toBe("02.01.2026");
		expect(formats.time(instant)).toBe("04:04");
		expect(formats.dateTime(instant)).toBe("02.01.2026 04:04");
		expect(formats.dateTime("2026-07-01T22:30:00Z")).toBe("02.07.2026 00:30");
		// Swiss French uses an apostrophe in Node and a narrow no-break space in Chromium.
		expect(formats.chf(12345.5)).toMatch(
			language === "fr" ? /^12['’\u202f]345\.50\sCHF$/ : /^CHF\s12['’]345\.50$/,
		);
		expect(formats.number(12345.5)).toMatch(
			language === "fr" ? /^12['’\u202f]345,5$/ : /^12['’]345\.5$/,
		);
	});

	it("keeps all locale message keys aligned and non-empty", () => {
		const flatten = (value: unknown, prefix = ""): string[] => {
			if (Array.isArray(value)) {
				return value.flatMap((item, index) =>
					flatten(item, `${prefix}[${index}]`),
				);
			}
			if (typeof value === "object" && value !== null) {
				return Object.entries(value).flatMap(([key, item]) =>
					flatten(item, prefix ? `${prefix}.${key}` : key),
				);
			}
			return [prefix];
		};
		const strings = (value: unknown): string[] => {
			if (typeof value === "string") {
				return [value];
			}
			if (Array.isArray(value)) {
				return value.flatMap(strings);
			}
			if (typeof value === "object" && value !== null) {
				return Object.values(value).flatMap(strings);
			}
			return [];
		};
		const keys = flatten(MESSAGES.de).sort();

		for (const [language, messages] of Object.entries(MESSAGES) as [
			Language,
			(typeof MESSAGES)[Language],
		][]) {
			expect(flatten(messages).sort(), language).toEqual(keys);
			expect(
				strings(messages).every((value) => value.trim().length > 0),
				language,
			).toBe(true);
		}
	});

	it("includes visible header labels in the accessible names", async () => {
		setCatalogResponse(response(200, { demos: [] }));
		render(<App />);

		const languageGroup = screen.getByRole("group", {
			name: MESSAGES.de.nav.language,
		});
		const themeGroup = screen.getByRole("group", {
			name: MESSAGES.de.nav.theme,
		});
		const { brand, nav } = MESSAGES.de;
		const name = `${brand.name} ${brand.tagline} ${nav.home}`;
		const home = screen.getByRole("link", { name });
		expect(home.getAttribute("href")).toBe("/");
		// At high zoom the header collapses to the mark alone.
		within(home)
			.getByText(brand.tagline)
			.parentElement?.setAttribute("hidden", "");
		expect(screen.getByRole("link", { name })).toBe(home);
		for (const code of LANGUAGES) {
			const button = within(languageGroup).getByRole("button", {
				name: `${code.toUpperCase()} ${LANGUAGE_NAMES[code]}`,
			});
			expect(button.getAttribute("aria-pressed")).toBe(String(code === "de"));
		}
		expect(
			within(themeGroup)
				.getByRole("button", { name: "Azure" })
				.getAttribute("aria-pressed"),
		).toBe("true");
		await waitFor(() => expect(document.documentElement.lang).toBe("de-CH"));
	});
});
