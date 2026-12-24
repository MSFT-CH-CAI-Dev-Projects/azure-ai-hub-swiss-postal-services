import { readFileSync } from "node:fs";
import { act, fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import axe from "axe-core";
import { afterEach, describe, expect, it, vi } from "vitest";
import outcomes from "../../../../data/synthetic/uc-004/expected-outcomes.json";
import manifest from "../../../../data/synthetic/uc-004/inputs/manifest.json";
import { App } from "../src/App";
import { FieldName, ReadingStatus } from "../src/generated/api";
import { MESSAGES } from "../src/i18n/I18nProvider";
import type { Context, Reading, Review } from "../src/pages/uc004/api";

type CaseId = keyof typeof manifest.cases;
const t = MESSAGES.de;
const m = t.uc004;
const cases = Object.entries(manifest.cases).map(([id, example]) => ({
	id,
	labelKey: `case${id}`,
	pages: Object.keys(example.pages),
}));
const rectangles = readFileSync(
	"../../../data/synthetic/uc-004/expected-fields.csv",
	"utf8",
)
	.trim()
	.split(/\r?\n/)
	.slice(1)
	.map((line) => line.split(","));

// These are printed references for the browser double, not extraction or model measurements.
function analysis(context: Context) {
	const id = context.case as CaseId;
	const pages = Object.entries(manifest.cases[id].pages).map(
		([page, image]) => ({
			id: page,
			fields: rectangles.flatMap(
				([file, key, text, x, y, right, bottom]): Reading[] => {
					const name = Object.values(FieldName).find((value) => value === key);
					if (image !== file || !name) return [];
					const replay = manifest.cases.E.replay;
					const simulated = id === "E" && `${page}.${name}` === replay.field;
					const raw = simulated ? replay.reading : text || null;
					const [l, h, r, b] = [
						Number(x) / 1200,
						Number(y) / 800,
						Number(right) / 1200,
						Number(bottom) / 800,
					] as const;
					return [
						{
							name,
							raw,
							normalized: raw,
							simulated,
							status: raw ? ReadingStatus.candidate : ReadingStatus.unreadable,
							polygon: raw ? [l, h, r, h, r, b, l, b] : null,
						},
					];
				},
			),
		}),
	);
	return { ...context, evidenceId: "a".repeat(64), pages };
}

const questions = {
	de: "Beziehen sich die CHF 40 auf ein Heft oder auf beide Hefte zusammen?",
	fr: "Les CHF 40 déclarés concernent-ils un seul cahier ou les deux cahiers ?",
	it: "L’importo di CHF 40 si riferisce a un quaderno o a tutti i quaderni insieme?",
	en: "Does CHF 40 cover one notebook or both notebooks?",
};

function finding({ fields, analysisRevision, ...context }: Review) {
	const id = context.case as CaseId;
	const expected = outcomes[id];
	const money = (minor: number) => ({ currency: "CHF", minor });
	return {
		...context,
		...expected,
		baseline: id === "D" ? "incomplete" : id === "G" ? "fail" : "pass",
		calculation: ["A", "B", "E", "G"].includes(id)
			? {
					quantity: 2,
					unitPrice: money(4000),
					printedTotal: money(id === "G" ? outcomes.G.printedTotalMinor : 8000),
					calculatedTotal: money(8000),
				}
			: null,
		draftStatus: id === "A" ? "ready" : "not_requested",
		draft: id === "A" ? questions[context.language] : null,
		draftSources:
			id === "A" ? ["D1.value", "D1.quantity", "F1.unitPrice", "F1.total"] : [],
	};
}

function ok(body: unknown) {
	return Response.json(body);
}
async function respond(path: string, init: RequestInit) {
	if (path === "/api/uc-004/cases") return ok(cases);
	for (const [id, example] of Object.entries(manifest.cases)) {
		if (path !== `/api/uc-004/cases/${id}/transcripts`) continue;
		return ok(
			Object.fromEntries(
				Object.entries(example.pages).map(([page, file]) => [
					page,
					{
						language:
							manifest.pages[page as keyof typeof manifest.pages].language,
						text: manifest.transcripts[
							file as keyof typeof manifest.transcripts
						],
					},
				]),
			),
		);
	}
	const body = JSON.parse(String(init.body));
	if (path === "/api/uc-004/analyse") return ok(analysis(body));
	if (path === "/api/uc-004/review") return ok(finding(body));
	throw new Error("Unexpected request");
}
function mount() {
	const api = vi.fn(respond);
	vi.stubGlobal("fetch", api);
	window.history.replaceState(null, "", "/demos/uc-004");
	render(<App />);
	return api;
}
type Api = ReturnType<typeof mount>;
function body(api: Api): Review {
	return JSON.parse(String(api.mock.lastCall?.[1].body));
}
function button(name: string) {
	return screen.getByRole<HTMLButtonElement>("button", { name });
}
function input(name: string) {
	return screen.getByRole<HTMLInputElement>("textbox", { name });
}
async function choose(id: CaseId) {
	const select = screen.getByRole<HTMLSelectElement>("combobox");
	if (select.value !== id) fireEvent.change(select, { target: { value: id } });
	for (const img of await screen.findAllByRole("img")) fireEvent.load(img);
}
async function read(id: CaseId = "A") {
	await screen.findByRole("combobox");
	await choose(id);
	fireEvent.click(button(m.analyse));
	await screen.findByText(m.check);
}
function confirm() {
	for (const check of screen.getAllByRole<HTMLInputElement>("checkbox")) {
		if (!check.checked) fireEvent.click(check);
	}
	fireEvent.click(button(m.compare));
}

afterEach(() => {
	window.history.replaceState(null, "", "/");
	vi.useRealTimers();
	vi.unstubAllGlobals();
});

describe("Service import review", () => {
	it("requires checked originals, links the draft to both pages and keeps review decisions local", async () => {
		const user = userEvent.setup();
		const api = mount();
		const select = await screen.findByRole("combobox");
		expect(select.textContent).toContain(m.cases.caseA);
		expect(screen.getByText(t.perspectives.service)).toBeTruthy();
		expect(screen.getByText(t.notice.synthetic)).toBeTruthy();
		await screen.findByRole("button", { name: m.analyse });
		expect(button(m.analyse).disabled).toBe(true);
		expect(api).toHaveBeenCalledTimes(2);
		await read();
		expect(body(api)).toEqual({
			case: "A",
			revision: 1,
			language: "de",
			perspective: "service",
		});
		expect(document.activeElement).toBe(input("Bestellung D1"));
		await user.tab();
		await user.keyboard(" ");
		expect(button(m.compare).disabled).toBe(true);
		const amount = input("Betrag D1");
		await user.click(amount);
		const mark = document.querySelector<HTMLElement>(
			'[data-source="D1.value"]',
		);
		const printed = analysis(body(api)).pages[0]?.fields.find(
			(field) => field.name === "value",
		)?.polygon;
		if (!mark || !printed) throw new Error("Missing declared amount region");
		expect(Number.parseFloat(mark.style.left) / 100).toBeCloseTo(
			printed[0] ?? -1,
		);
		expect(Number.parseFloat(mark.style.top) / 100).toBeCloseTo(
			printed[1] ?? -1,
		);
		confirm();
		await screen.findByText(questions.de);
		expect(body(api).analysisRevision).toBe(1);
		expect(body(api).fields).toHaveLength(14);
		expect(body(api).fields.every((field) => field.confirmed)).toBe(true);
		expect(screen.getByText(m.baseline.pass)).toBeTruthy();
		expect(screen.getByText(m.reason.unit_or_total)).toBeTruthy();
		expect(screen.getByText(m.template)).toBeTruthy();
		const panel = within(
			screen.getByRole("region", { name: t.review.heading }),
		);
		expect(
			panel.getAllByRole<HTMLAnchorElement>("link").map((a) => a.hash),
		).toEqual(["#D1.value", "#D1.quantity", "#F1.unitPrice", "#F1.total"]);
		const scan = await axe.run(document.body, {
			rules: { "color-contrast": { enabled: false } },
		});
		expect(scan.violations.map(({ id }) => id)).toEqual([]);
		await user.click(button(t.review.reject));
		expect(panel.getByText(t.review.rejected)).toBeTruthy();
		await user.click(button(m.reopen));
		await user.click(button(t.review.accept));
		button(t.nav.themePostal).focus();
		await user.keyboard("{Enter}");
		expect(document.documentElement.dataset.theme).toBe("postal");
		expect(panel.getByText(t.review.accepted)).toBeTruthy();
		expect(api).toHaveBeenCalledTimes(4);
		fireEvent.change(amount, { target: { value: "CHF 80" } });
		expect(screen.queryByText(questions.de)).toBeNull();
		expect(screen.queryByText(m.reason.unit_or_total)).toBeNull();
		expect(screen.queryByText(t.review.accepted)).toBeNull();
		expect(screen.getByText(`${m.original}: CHF 40`)).toBeTruthy();
		expect(button(m.compare).disabled).toBe(true);
		expect(Object.keys(sessionStorage)).toEqual(["hub.theme"]);
	});

	it("retains corrections and rule arithmetic across explicit language-specific redrafts", async () => {
		const api = mount();
		await read();
		fireEvent.change(input("Bestellung D1"), { target: { value: "O2" } });
		fireEvent.change(input("Bestellung F1"), { target: { value: "O2" } });
		confirm();
		await screen.findByText(questions.de);
		for (const lang of ["fr", "it", "en", "de"] as const) {
			const previous = body(api);
			const count = api.mock.calls.length;
			const next = MESSAGES[lang].uc004;
			fireEvent.click(
				screen.getByRole("button", {
					name: new RegExp(`^${lang.toUpperCase()} `),
				}),
			);
			expect(screen.queryByText(questions[previous.language])).toBeNull();
			expect(screen.getByText(next.reason.unit_or_total)).toBeTruthy();
			expect(input(`${next.fields.order} D1`).value).toBe("O2");
			expect(api).toHaveBeenCalledTimes(count);
			fireEvent.click(button(next.reword));
			await screen.findByText(questions[lang]);
			expect(body(api)).toMatchObject({
				...previous,
				language: lang,
				revision: previous.revision + 2,
			});
			expect(body(api).fields).toContainEqual({
				source: "D1.order",
				original: "K4",
				correction: "O2",
				confirmed: true,
			});
		}
		expect(
			api.mock.calls.filter(([url]) => url.endsWith("/analyse")),
		).toHaveLength(1);
	});

	it.each(["B", "C", "D", "F", "G"] as const)(
		"presents %s from the server without a question",
		async (id) => {
			const api = mount();
			await read(id);
			if (id === "D") {
				expect(screen.getByText(m.unavailable.unreadable)).toBeTruthy();
				expect(
					screen.getByRole("img", { name: /Wert: unleserlich/ }),
				).toBeTruthy();
				expect(screen.queryByRole("textbox", { name: "Betrag D1" })).toBeNull();
			}
			confirm();
			const expected = outcomes[id];
			await screen.findByText(
				m.reason[expected.reason as keyof typeof m.reason],
			);
			expect(screen.queryByText(t.review.heading)).toBeNull();
			for (const source of expected.sources) {
				expect(document.querySelector(`a[href="#${source}"]`)).toBeTruthy();
			}
			if (id === "B") expect(screen.getByText(m.baseline.pass)).toBeTruthy();
			if (id === "C") expect(body(api).fields).toHaveLength(21);
			if (id === "D")
				expect(body(api).fields).toContainEqual({
					source: "D1.value",
					original: null,
					correction: null,
					confirmed: false,
				});
			if (id === "F") expect(input("Stückpreis F1").value).toBe("EUR 40");
			if (id === "G") {
				expect(screen.getByRole("complementary").textContent).toMatch(
					/2 × CHF\s40\.00 = CHF\s80\.00/,
				);
				expect(screen.getByRole("link", { name: /CHF\s70\.00/ })).toBeTruthy();
			}
			await choose("A");
			expect(screen.queryByText(m.form)).toBeNull();
			expect(screen.queryByRole("textbox")).toBeNull();
			expect(
				api.mock.calls.filter(([, init]) => init.method === "POST"),
			).toHaveLength(2);
		},
	);

	it("discards E's delayed simulation and approval after correction, even after a newer comparison", async () => {
		const api = mount();
		await read("E");
		const count = api.mock.calls.length;
		expect(
			screen.getByRole("img", { name: /Wert: CHF 80/ }).getAttribute("lang"),
		).toBe("de");
		expect(input("Betrag D1").value).toBe("CHF 40");
		const previous = m.replayQuestion.replace(
			"{amount}",
			manifest.cases.E.replay.reading,
		);
		expect(screen.getByText(previous)).toBeTruthy();
		expect(screen.getByText(m.simulated)).toBeTruthy();
		fireEvent.click(button(t.review.accept));
		expect(screen.getByText(t.review.accepted)).toBeTruthy();
		vi.useFakeTimers();
		fireEvent.change(input("Betrag D1"), { target: { value: "CHF 80" } });
		expect(screen.queryByText(previous)).toBeNull();
		expect(screen.queryByText(t.review.accepted)).toBeNull();
		expect(api).toHaveBeenCalledTimes(count);
		await act(async () => confirm());
		expect(body(api).fields).toContainEqual({
			source: "D1.value",
			original: "CHF 40",
			correction: "CHF 80",
			confirmed: true,
		});
		await act(() => vi.advanceTimersByTimeAsync(1500));
		expect(screen.getByText(m.discarded)).toBeTruthy();
		expect(
			screen.getByText(m.reason.ambiguous_label_after_correction),
		).toBeTruthy();
		expect(input("Betrag D1").value).toBe("CHF 80");
		expect(screen.queryByText(t.review.heading)).toBeNull();
		expect(api).toHaveBeenCalledTimes(count + 1);
	});

	it("keeps the keyboard source action on the selected amount, not a neighbouring reading", async () => {
		const user = userEvent.setup();
		mount();
		await read("E");
		input("Betrag D1").focus();
		await user.tab({ shift: true });
		expect(document.activeElement).toBe(button(`Betrag D1 · ${m.enlarge}`));
		expect(
			document.querySelector('#page-D1 [data-source="D1.value"]'),
		).toBeTruthy();
	});

	it("keeps E's correction exercise but not its previous wording when switching language", async () => {
		const api = mount();
		await read("E");
		const count = api.mock.calls.length;
		fireEvent.click(button("FR Français"));
		const fr = MESSAGES.fr.uc004;
		expect(screen.queryByText(MESSAGES.fr.review.heading)).toBeNull();
		expect(screen.getByText(fr.simulated)).toBeTruthy();
		vi.useFakeTimers();
		fireEvent.change(input("Montant D1"), { target: { value: "CHF 80" } });
		await act(() => vi.advanceTimersByTimeAsync(1500));
		expect(screen.getByText(fr.discarded)).toBeTruthy();
		expect(screen.queryByText(MESSAGES.fr.review.heading)).toBeNull();
		expect(api).toHaveBeenCalledTimes(count);
	});

	it("cancels pending work on edits, language changes, case switches and sign-out", async () => {
		const api = mount();
		await read();
		for (const invalidate of [
			() =>
				fireEvent.change(input("Betrag D1"), {
					target: { value: "CHF 40.00" },
				}),
			() => fireEvent.click(button("FR Français")),
			() => choose("B"),
			() =>
				fireEvent.submit(
					button(t.footer.signOut).closest("form") as HTMLFormElement,
				),
		]) {
			let resume: () => void = () => {};
			const wait = new Promise<void>((resolve) => {
				resume = resolve;
			});
			api.mockImplementationOnce(async (path, init) => {
				await wait;
				return respond(path, init);
			});
			if (screen.queryAllByRole("textbox").length) confirm();
			else fireEvent.click(button(m.analyse));
			const signal = api.mock.lastCall?.[1].signal;
			expect(signal?.aborted).toBe(false);
			await invalidate();
			expect(signal?.aborted).toBe(true);
			await act(async () => resume());
			if (document.documentElement.lang === "fr-CH")
				fireEvent.click(button("DE Deutsch"));
			expect(screen.queryByText(questions.de)).toBeNull();
			expect(screen.queryByText(m.form)).toBeNull();
		}
		expect(screen.queryByRole("textbox")).toBeNull();
	});

	it("keeps unavailable readings out of the editor and out of confirmed evidence", async () => {
		const api = mount();
		await screen.findByRole("button", { name: m.analyse });
		api.mockImplementationOnce(async (_, init) => {
			const data = analysis(JSON.parse(String(init.body)));
			for (const page of data.pages)
				for (const field of page.fields) {
					if (field.name === "shipping") {
						field.status =
							page.id === "D1" ? ReadingStatus.missing : ReadingStatus.conflict;
						field.normalized = null;
					}
				}
			return ok(data);
		});
		await read();
		expect(screen.getByText(m.unavailable.missing)).toBeTruthy();
		expect(screen.getByText(m.unavailable.conflict)).toBeTruthy();
		expect(screen.queryByRole("textbox", { name: "Versand D1" })).toBeNull();
		api.mockResolvedValueOnce(new Response(null, { status: 503 }));
		confirm();
		await screen.findByText(m.errors.review);
		expect(
			body(api).fields.filter(({ source }) => source.endsWith(".shipping")),
		).toEqual([
			{
				source: "D1.shipping",
				original: "CHF 0",
				correction: null,
				confirmed: false,
			},
			{
				source: "F1.shipping",
				original: "CHF 0",
				correction: null,
				confirmed: false,
			},
		]);
	});

	it("retries only by request and requires fresh readings on changed evidence", async () => {
		const api = mount();
		await screen.findByRole("combobox");
		await choose("A");
		api.mockResolvedValueOnce(new Response(null, { status: 503 }));
		fireEvent.click(button(m.analyse));
		await screen.findByText(m.errors.analyse);
		expect(screen.getAllByRole("img")).toHaveLength(2);
		fireEvent.click(button(t.catalog.retry));
		await screen.findByText(m.check);
		api.mockResolvedValueOnce(new Response(null, { status: 422 }));
		confirm();
		await screen.findByText(m.errors.correction);
		expect(button(m.compare).disabled).toBe(false);
		const originals = screen.getAllByRole<HTMLImageElement>("img");
		api.mockResolvedValueOnce(new Response(null, { status: 409 }));
		fireEvent.click(button(m.compare));
		await screen.findByText(m.errors.stale);
		expect(screen.queryByRole("textbox")).toBeNull();
		expect(api.mock.lastCall?.[0]).toBe("/api/uc-004/cases/A/transcripts");
		for (const [index, image] of screen
			.getAllByRole<HTMLImageElement>("img")
			.entries()) {
			expect(image.src).not.toBe(originals[index]?.src);
			expect(button(m.analyse).disabled).toBe(true);
			fireEvent.load(image);
		}
		expect(button(m.analyse).disabled).toBe(false);
		fireEvent.click(button(m.analyse));
		await screen.findByText(m.check);
		expect(button(m.compare).disabled).toBe(true);
		api.mockResolvedValueOnce(new Response(null, { status: 403 }));
		confirm();
		await screen.findByText(t.catalog.signedOutText);
		expect(screen.queryByRole("img")).toBeNull();
	});

	it("refuses stale echoes and never presents an unsupported draft or template as a successful response", async () => {
		const api = mount();
		await read();
		api.mockImplementationOnce(async (_, init) =>
			ok({ ...finding(JSON.parse(String(init.body))), language: "it" }),
		);
		confirm();
		await screen.findByText(m.errors.review);
		expect(screen.queryByText(questions.de)).toBeNull();
		for (const status of [
			"refused",
			"timeout",
			"unavailable",
			"invalid",
		] as const) {
			api.mockImplementationOnce(async (_, init) => {
				const result = finding(JSON.parse(String(init.body)));
				return ok(
					status === "invalid"
						? { ...result, draftSources: ["F1.total"] }
						: { ...result, draftStatus: status, draft: null, draftSources: [] },
				);
			});
			fireEvent.click(button(t.catalog.retry));
			await screen.findByText(m.draftErrors[status]);
			expect(screen.getByText(m.reason.unit_or_total)).toBeTruthy();
			expect(screen.queryByText(questions.de)).toBeNull();
			expect(screen.queryByText(m.template)).toBeNull();
		}
		fireEvent.click(button(t.catalog.retry));
		await screen.findByText(questions.de);
		expect(api).toHaveBeenCalledTimes(9);
	});
});
