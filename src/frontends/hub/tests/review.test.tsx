import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import axe from "axe-core";
import { type ReactNode, useState } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Perspective } from "../src/catalog";
import { LanguageSwitcher } from "../src/components/Controls";
import { PerspectiveControl } from "../src/components/PerspectiveControl";
import { ReviewPanel, type ReviewState } from "../src/components/ReviewPanel";
import { I18nProvider, MESSAGES, useI18n } from "../src/i18n/I18nProvider";

function withI18n(children: ReactNode) {
	return <I18nProvider>{children}</I18nProvider>;
}

function InteractivePerspectiveControl() {
	const [perspective, setPerspective] = useState(Perspective.operations);
	const { t } = useI18n();
	const isOperations = perspective === Perspective.operations;
	return (
		<>
			<PerspectiveControl
				perspectives={[Perspective.operations, Perspective.service]}
				value={perspective}
				onChange={setPerspective}
			/>
			<LanguageSwitcher />
			<p data-testid="selected-perspective">{perspective}</p>
			<p data-testid="open-case">A</p>
			<ReviewPanel
				reviewer={isOperations ? "Parcel planner" : "Clearance specialist"}
				state={{
					status: "draft",
					content: isOperations ? "Operations draft" : "Service draft",
					sources: [
						{ id: "synthetic", label: t.review.sources, href: "#synthetic" },
					],
				}}
				onAccept={vi.fn()}
				onEdit={vi.fn()}
				onReject={vi.fn()}
			/>
		</>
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
				reviewer="Clearance specialist"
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
	vi.restoreAllMocks();
});

describe("perspective controls", () => {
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

	it("switches the selected perspective by keyboard and announces the active segment", async () => {
		const user = userEvent.setup();
		render(withI18n(<InteractivePerspectiveControl />));

		const group = screen.getByRole("group", {
			name: MESSAGES.de.perspectiveControl.switch,
		});
		const operations = within(group).getByRole("button", {
			name: MESSAGES.de.perspectives.operations,
		});
		const service = within(group).getByRole("button", {
			name: MESSAGES.de.perspectives.service,
		});
		expect(operations.getAttribute("aria-pressed")).toBe("true");
		expect(service.getAttribute("aria-pressed")).toBe("false");

		await user.tab();
		expect(document.activeElement).toBe(operations);
		await user.tab();
		expect(document.activeElement).toBe(service);
		await user.keyboard("{Enter}");

		expect(screen.getByTestId("selected-perspective").textContent).toBe(
			Perspective.service,
		);
		expect(service.getAttribute("aria-pressed")).toBe("true");
		expect(screen.getByText("Clearance specialist")).toBeTruthy();
		expect(screen.getByText("Service draft")).toBeTruthy();
		expect(screen.getByTestId("open-case").textContent).toBe("A");

		await user.click(screen.getByRole("button", { name: "FR Français" }));
		expect(document.documentElement.lang).toBe("fr-CH");
		expect(screen.getByTestId("selected-perspective").textContent).toBe(
			Perspective.service,
		);
		expect(screen.getByTestId("open-case").textContent).toBe("A");
	});
});

describe("review panel states", () => {
	it("announces loading, error and missing states without rendering success actions", () => {
		const actions = renderReview({ status: "loading" });
		expect(screen.getByRole("status").textContent).toBe(
			MESSAGES.de.review.loading,
		);
		expect(screen.getByText(/Clearance specialist/)).toBeTruthy();
		expect(screen.queryByRole("button")).toBeNull();
		cleanup();

		renderReview({ status: "error", message: "Retry the analysis." }, actions);
		expect(screen.getByRole("alert").textContent).toBe("Retry the analysis.");
		expect(screen.queryByRole("button")).toBeNull();
		cleanup();

		renderReview(
			{ status: "missing", message: "No evidence was found." },
			actions,
		);
		expect(screen.getByRole("status").textContent).toBe(
			"No evidence was found.",
		);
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
			{
				status: "draft",
				content: "Please confirm the declared amount.",
				sources: [
					{
						id: "invoice-total",
						label: "Invoice: total",
						href: "#invoice-total",
					},
				],
			},
			actions,
		);

		expect(screen.getByText(MESSAGES.de.review.heading)).toBeTruthy();
		expect(screen.getByText(/Clearance specialist/)).toBeTruthy();
		expect(
			screen.getByText("Please confirm the declared amount."),
		).toBeTruthy();
		expect(
			screen.getByRole("link", { name: "Invoice: total" }).getAttribute("href"),
		).toBe("#invoice-total");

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
			content: "Please confirm the declared amount.",
			sources: [
				{
					id: "invoice-total",
					label: "Invoice: total",
					href: "#invoice-total",
				},
			],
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
				reviewer="Clearance specialist"
				state={{ status: "missing", message: "No evidence was found." }}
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
			document.documentElement.dataset.theme = theme;
			render(
				withI18n(
					<main>
						<h1>Review workspace</h1>
						<PerspectiveControl
							perspectives={[Perspective.operations, Perspective.service]}
							value={Perspective.operations}
							onChange={vi.fn()}
						/>
						<ReviewPanel
							reviewer="Clearance specialist"
							state={{
								status: "draft",
								content: "Please confirm the declared amount.",
								sources: [
									{
										id: "invoice-total",
										label: "Invoice: total",
										href: "#invoice-total",
									},
								],
							}}
							onAccept={vi.fn()}
							onEdit={vi.fn()}
							onReject={vi.fn()}
						/>
					</main>,
				),
			);

			const result = await axe.run(document.body, {
				rules: { "color-contrast": { enabled: false } },
			});
			expect(result.violations.map(({ id, help }) => ({ id, help }))).toEqual(
				[],
			);
		});
	},
);
