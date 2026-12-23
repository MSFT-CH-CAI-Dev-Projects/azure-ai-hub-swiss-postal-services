import {
	cleanup,
	fireEvent,
	render,
	screen,
	within,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import axe from "axe-core";
import { type ReactNode, useState } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import sample from "../../../../data/synthetic/shared/review.json";
import { Perspective } from "../src/catalog";
import { LanguageSwitcher, ThemeSwitch } from "../src/components/Controls";
import { PerspectiveControl } from "../src/components/PerspectiveControl";
import { ReviewPanel, type ReviewState } from "../src/components/ReviewPanel";
import { Shell } from "../src/components/Shell";
import { createFormatters } from "../src/i18n/format";
import { I18nProvider, MESSAGES, useI18n } from "../src/i18n/I18nProvider";
import { LANGUAGES, type Language } from "../src/i18n/languages";
import { ThemeProvider } from "../src/theme/ThemeProvider";

function withI18n(children: ReactNode) {
	return <I18nProvider>{children}</I18nProvider>;
}

function draft(language: Language, perspective: Perspective) {
	const { content, source } = sample[language][perspective];
	const id = perspective === Perspective.operations ? "transfer" : "invoice";
	return { content, sources: [{ id, label: source, href: `#${id}` }] } as const;
}

function InteractiveReview() {
	const [perspective, setPerspective] = useState(Perspective.operations);
	const [accepted, setAccepted] = useState(false);
	const { language, format } = useI18n();
	const proposal = draft(language, perspective);
	return (
		<>
			<LanguageSwitcher />
			<PerspectiveControl
				perspectives={[Perspective.operations, Perspective.service]}
				value={perspective}
				onChange={(next) => {
					setPerspective(next);
					setAccepted(false);
				}}
			/>
			<ThemeSwitch />
			<h1>{sample.caseId}</h1>
			<p id="transfer">{format.dateTime(sample.transferAt)}</p>
			<p id="invoice">{format.chf(sample.totalChf)}</p>
			<ReviewPanel
				reviewer={sample[language][perspective].reviewer}
				state={
					accepted
						? { ...proposal, status: "reviewed", decision: "accepted" }
						: { ...proposal, status: "draft" }
				}
				onAccept={() => setAccepted(true)}
				onEdit={vi.fn()}
				onReject={vi.fn()}
			/>
		</>
	);
}

function renderInteractiveReview() {
	render(
		withI18n(
			<ThemeProvider>
				<main>
					<InteractiveReview />
				</main>
			</ThemeProvider>,
		),
	);
}

function renderReview(
	state: ReviewState,
	actions = {
		onAccept: vi.fn(),
		onEdit: vi.fn(),
		onReject: vi.fn(),
	},
) {
	render(
		withI18n(
			<ReviewPanel
				reviewer={sample.de.service.reviewer}
				state={state}
				onAccept={actions.onAccept}
				onEdit={actions.onEdit}
				onReject={actions.onReject}
			/>,
		),
	);
	return actions;
}

afterEach(() => {
	cleanup();
	vi.unstubAllGlobals();
	vi.restoreAllMocks();
});

describe("perspective controls", () => {
	it("keeps the single demo perspective in the translated header until sign-out", async () => {
		const user = userEvent.setup();
		render(
			withI18n(
				<ThemeProvider>
					<Shell
						perspective={{
							perspectives: [Perspective.service],
							value: Perspective.service,
						}}
					>
						<h1>{sample.caseId}</h1>
					</Shell>
				</ThemeProvider>,
			),
		);
		const header = within(screen.getByRole("banner"));
		expect(header.getByText(MESSAGES.de.perspectives.service)).toBeTruthy();
		header.getByRole("button", { name: "FR Français" }).focus();
		await user.keyboard("{Enter}");
		header.getByRole("button", { name: MESSAGES.fr.nav.themePostal }).focus();
		await user.keyboard("{Enter}");
		expect(header.getByText(MESSAGES.fr.perspectives.service)).toBeTruthy();
		expect(header.getByText(MESSAGES.fr.notice.synthetic)).toBeTruthy();
		const scan = await axe.run(document.body, {
			rules: { "color-contrast": { enabled: false } },
		});
		expect(scan.violations.map(({ id }) => id)).toEqual([]);
		const form = screen
			.getByRole("button", { name: MESSAGES.fr.footer.signOut })
			.closest("form");
		if (!form) throw new Error("No sign-out form");
		fireEvent.submit(form);
		expect(header.queryByText(MESSAGES.fr.perspectives.service)).toBeNull();
	});

	it("shows a single perspective as a labelled icon indicator", () => {
		render(
			withI18n(
				<PerspectiveControl
					perspectives={[Perspective.service]}
					value={Perspective.service}
					onChange={vi.fn()}
				/>,
			),
		);

		expect(screen.getByText(MESSAGES.de.perspectives.service)).toBeTruthy();
		expect(
			screen
				.getByText(MESSAGES.de.perspectives.service)
				.parentElement?.querySelector("svg"),
		).toBeTruthy();
		expect(screen.queryByRole("button")).toBeNull();
	});

	it.each(LANGUAGES)(
		"keeps the open review through keyboard switches in %s",
		async (language) => {
			const user = userEvent.setup();
			const fetchMock = vi.fn();
			vi.stubGlobal("fetch", fetchMock);
			renderInteractiveReview();
			expect(screen.getByRole("heading", { name: sample.caseId })).toBeTruthy();
			for (const code of LANGUAGES) {
				await user.tab();
				if (code === language) await user.keyboard("{Enter}");
			}
			const { nav, perspectiveControl, perspectives, review } =
				MESSAGES[language];
			const { operations, service } = sample[language];
			const group = screen.getByRole("group", {
				name: perspectiveControl.switch,
			});
			await user.tab();
			expect(document.activeElement).toBe(
				within(group).getByRole("button", {
					name: perspectives.operations,
					pressed: true,
				}),
			);
			expect(screen.getByText(operations.reviewer)).toBeTruthy();
			expect(screen.getByText(operations.content)).toBeTruthy();
			const transfer = screen.getByRole<HTMLAnchorElement>("link", {
				name: operations.source,
			});
			expect(document.querySelector(transfer.hash)?.textContent).toBe(
				"02.01.2026 04:04",
			);

			await user.tab();
			const switchToService = within(group).getByRole("button", {
				name: perspectives.service,
				pressed: false,
			});
			expect(document.activeElement).toBe(switchToService);
			await user.keyboard("{Enter}");
			expect(screen.queryByText(operations.content)).toBeNull();
			await user.tab();
			await user.tab();
			expect(document.activeElement).toBe(
				screen.getByRole("button", { name: nav.themePostal }),
			);
			await user.keyboard("{Enter}");
			expect(document.documentElement.dataset.theme).toBe("postal");
			expect(screen.getByText(review.draft)).toBeTruthy();
			expect(screen.getByText(service.reviewer)).toBeTruthy();
			expect(screen.getByText(service.content)).toBeTruthy();
			await user.tab();
			const invoice = screen.getByRole<HTMLAnchorElement>("link", {
				name: service.source,
			});
			expect(document.activeElement).toBe(invoice);
			expect(document.querySelector(invoice.hash)?.textContent).toBe(
				createFormatters(language).chf(sample.totalChf),
			);
			await user.tab();
			expect(document.activeElement).toBe(
				screen.getByRole("button", { name: review.accept }),
			);
			await user.keyboard("{Enter}");
			screen.getByRole("button", { name: nav.themeAzure }).focus();
			await user.keyboard("{Enter}");
			expect(document.documentElement.dataset.theme).toBe("azure");
			expect(screen.getByRole("status").textContent).toBe(review.accepted);
			expect(screen.getByRole("heading", { name: sample.caseId })).toBeTruthy();
			expect(
				screen.getByRole("button", {
					name: perspectives.service,
					pressed: true,
				}),
			).toBeTruthy();
			expect(
				screen.getByRole("link", { name: service.source }).getAttribute("href"),
			).toBe("#invoice");
			expect(fetchMock).not.toHaveBeenCalled();
		},
	);

	it("keeps the selected perspective when translating an open review", async () => {
		const user = userEvent.setup();
		renderInteractiveReview();
		await user.click(
			screen.getByRole("button", { name: MESSAGES.de.perspectives.service }),
		);
		await user.click(screen.getByRole("button", { name: "FR Français" }));

		expect(document.documentElement.lang).toBe("fr-CH");
		expect(screen.getByRole("heading", { name: sample.caseId })).toBeTruthy();
		expect(
			screen.getByRole("button", {
				name: MESSAGES.fr.perspectives.service,
				pressed: true,
			}),
		).toBeTruthy();
		expect(screen.getByText(sample.fr.service.content)).toBeTruthy();
		expect(screen.getByText(sample.fr.service.reviewer)).toBeTruthy();
	});
});

describe("review panel states", () => {
	it("announces loading, error and missing states without rendering success actions", () => {
		const actions = renderReview({ status: "loading" });
		expect(screen.getByRole("status").textContent).toBe(
			MESSAGES.de.review.loading,
		);
		expect(screen.getByText(sample.de.service.reviewer)).toBeTruthy();
		expect(screen.queryByRole("button")).toBeNull();
		cleanup();

		renderReview({ status: "error", message: "Retry the analysis." }, actions);
		expect(screen.getByRole("alert").textContent).toBe("Retry the analysis.");
		expect(screen.queryByRole("button")).toBeNull();
		cleanup();

		renderReview({ status: "missing", message: sample.de.missing }, actions);
		expect(screen.getByRole("status").textContent).toBe(sample.de.missing);
		expect(screen.queryByRole("link")).toBeNull();
		expect(screen.queryByRole("button")).toBeNull();
	});

	it("links every draft to its source and exposes explicit review actions", async () => {
		const user = userEvent.setup();
		const actions = {
			onAccept: vi.fn(),
			onEdit: vi.fn(),
			onReject: vi.fn(),
		};
		renderReview(
			{ status: "draft", ...draft("de", Perspective.service) },
			actions,
		);

		expect(screen.getByText(MESSAGES.de.review.heading)).toBeTruthy();
		expect(screen.getByText(sample.de.service.reviewer)).toBeTruthy();
		expect(screen.getByText(sample.de.service.content)).toBeTruthy();
		expect(
			screen
				.getByRole("link", { name: sample.de.service.source })
				.getAttribute("href"),
		).toBe("#invoice");

		await user.click(
			screen.getByRole("button", { name: MESSAGES.de.review.accept }),
		);
		await user.click(
			screen.getByRole("button", { name: MESSAGES.de.review.edit }),
		);
		await user.click(
			screen.getByRole("button", { name: MESSAGES.de.review.reject }),
		);
		expect(actions.onAccept).toHaveBeenCalledOnce();
		expect(actions.onEdit).toHaveBeenCalledOnce();
		expect(actions.onReject).toHaveBeenCalledOnce();
	});

	it("shows the recorded human decision without offering a second draft action", () => {
		renderReview({
			status: "reviewed",
			decision: "rejected",
			...draft("de", Perspective.service),
		});

		expect(screen.getByRole("status").textContent).toBe(
			MESSAGES.de.review.rejected,
		);
		expect(screen.getByText(MESSAGES.de.review.rejected).className).toContain(
			"review-panel__status--rejected",
		);
		expect(screen.queryByRole("button")).toBeNull();
	});

	it("gives every review panel its own accessible heading", () => {
		const reviewPanel = () => (
			<ReviewPanel
				reviewer={sample.de.service.reviewer}
				state={{ status: "missing", message: sample.de.missing }}
				onAccept={vi.fn()}
				onEdit={vi.fn()}
				onReject={vi.fn()}
			/>
		);
		render(
			withI18n(
				<>
					{reviewPanel()}
					{reviewPanel()}
				</>,
			),
		);

		const panels = screen.getAllByRole("region", {
			name: MESSAGES.de.review.heading,
		});
		const labels = panels.map((panel) => panel.getAttribute("aria-labelledby"));
		expect(new Set(labels).size).toBe(2);
	});
});

describe.each(["azure", "postal"] as const)(
	"perspective and review accessibility in %s theme",
	(theme) => {
		it("has no automated accessibility violations", async () => {
			sessionStorage.setItem("hub.theme", theme);
			renderInteractiveReview();

			const result = await axe.run(document.body, {
				rules: { "color-contrast": { enabled: false } },
			});
			expect(result.violations.map(({ id, help }) => ({ id, help }))).toEqual(
				[],
			);
		});
	},
);
