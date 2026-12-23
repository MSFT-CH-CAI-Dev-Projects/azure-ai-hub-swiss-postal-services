import { useEffect, useRef, useState } from "react";
import {
	ReviewPanel,
	type ReviewState,
	type SourceReference,
} from "../../components/ReviewPanel";
import { useI18n } from "../../i18n/I18nProvider";
import { Dialog } from "./Dialog";
import {
	type Field,
	type Finding,
	fieldLabel,
	type Session,
	type Wording,
} from "./useReview";

type Decision = Extract<ReviewState, { status: "reviewed" }>["decision"];
type References = Extract<ReviewState, { status: "draft" }>["sources"];

function noReview() {}

function Question({
	initial,
	sources,
	simulated,
}: {
	initial: string;
	sources: References;
	simulated?: boolean;
}) {
	const { t } = useI18n();
	const m = t.uc004;
	const [content, setContent] = useState(initial);
	const [decision, decide] = useState<Decision>();
	const [edit, setEdit] = useState<string>();
	const reviewer = simulated ? `${m.role} · ${m.simulated}` : m.role;
	const state: ReviewState = decision
		? { status: "reviewed", decision, content, sources }
		: { status: "draft", content, sources };
	return (
		<div>
			<ReviewPanel
				reviewer={reviewer}
				state={state}
				onAccept={() => decide("accepted")}
				onEdit={() => setEdit(content)}
				onReject={() => decide("rejected")}
			/>
			{decision && (
				<button
					type="button"
					className="uc-enlarge"
					onClick={() => decide(undefined)}
				>
					{m.reopen}
				</button>
			)}
			{edit !== undefined && (
				<Dialog
					title={`${t.review.heading} · ${t.review.edit}`}
					onClose={() => setEdit(undefined)}
				>
					<form
						method="dialog"
						className="uc-editor"
						onSubmit={(event) => {
							event.preventDefault();
							if (!edit.trim()) return;
							setContent(edit.trim());
							decide("edited");
							event.currentTarget.closest("dialog")?.close();
						}}
					>
						<p>
							{simulated && `${m.simulated} · `}
							{m.local}
						</p>
						<textarea
							aria-label={t.review.heading}
							rows={4}
							value={edit}
							required
							spellCheck={false}
							autoComplete="off"
							onChange={(event) => setEdit(event.target.value)}
						/>
						<div className="review-panel__actions">
							<button
								type="submit"
								className="button button--primary"
								disabled={!edit.trim()}
							>
								{m.save}
							</button>
							<button
								type="button"
								className="button button--outline"
								onClick={(event) =>
									event.currentTarget.closest("dialog")?.close()
								}
							>
								{m.cancel}
							</button>
						</div>
					</form>
				</Dialog>
			)}
		</div>
	);
}

function Draft({
	wording,
	sources,
	retry,
}: {
	wording: Wording;
	sources: SourceReference[];
	retry: () => void;
}) {
	const { t } = useI18n();
	const { draft, draftStatus, simulated } = wording;
	const [first, ...rest] = sources;
	if (draftStatus === "ready" && draft && first) {
		return (
			<Question
				initial={draft}
				sources={[first, ...rest]}
				simulated={simulated}
			/>
		);
	}
	const error =
		draftStatus === "ready" || draftStatus === "not_requested"
			? "invalid"
			: draftStatus;
	return (
		<>
			<ReviewPanel
				reviewer={t.uc004.role}
				state={{ status: "error", message: t.uc004.draftErrors[error] }}
				onAccept={noReview}
				onEdit={noReview}
				onReject={noReview}
			/>
			<button type="button" className="button button--outline" onClick={retry}>
				{t.catalog.retry}
			</button>
		</>
	);
}

function Rules({
	finding,
	sources,
}: {
	finding: Finding;
	sources: SourceReference[];
}) {
	const {
		t: { uc004: m },
		format,
	} = useI18n();
	const { baseline, outcome, reason, calculation } = finding;
	const title = useRef<HTMLHeadingElement>(null);
	useEffect(() => {
		if (document.activeElement === document.body) title.current?.focus();
	}, []);
	return (
		<section className="uc-rules" aria-labelledby="uc-rules-title">
			<div className="uc-columns">
				<span>{m.form}</span>
				<strong data-baseline={baseline}>{m.baseline[baseline]}</strong>
			</div>
			{calculation && (
				<div className="uc-invoice">
					<p>
						<a href="#F1.quantity">{format.number(calculation.quantity)}</a>
						{" × "}
						<a href="#F1.unitPrice">
							{format.chf(calculation.unitPrice.minor / 100)}
						</a>
						{" = "}
						{format.chf(calculation.calculatedTotal.minor / 100)}
					</p>
					{m.printedTotal}:{" "}
					<a href="#F1.total">
						{format.chf(calculation.printedTotal.minor / 100)}
					</a>
				</div>
			)}
			<div>
				<p className="uc-meta">{m.rules}</p>
				<h2 id="uc-rules-title" ref={title} tabIndex={-1}>
					{m.outcome[outcome]}
				</h2>
			</div>
			<p>{m.reason[reason]}</p>
			<details open={outcome !== "clarification"}>
				<summary>{m.ruleSources}</summary>
				<ul className="uc-links">
					{sources.map(({ id, href, label }) => (
						<li key={id}>
							<a href={href}>{label}</a>
						</li>
					))}
				</ul>
			</details>
		</section>
	);
}

function Instructions({
	session,
	ready,
}: {
	session: Session;
	ready: boolean;
}) {
	const { t } = useI18n();
	const m = t.uc004;
	const { fields, evidence, error, pending, submit } = session;
	const available = fields.filter(
		({ reading }) => reading.status === "candidate",
	);
	const checked = available.filter(({ confirmed }) => confirmed).length;
	return (
		<section className="uc-instructions">
			<h2>{evidence ? m.check : m.overview}</h2>
			<p>{evidence ? m.confirm : m.instruction}</p>
			{available.length > 0 && (
				<div className="uc-progress">
					<label htmlFor="uc-checked">
						{m.confirmed}: {checked} / {available.length}
					</label>
					<progress id="uc-checked" value={checked} max={available.length} />
				</div>
			)}
			{fields.length > available.length && (
				<p className="uc-warning">{m.reason.unavailable}</p>
			)}
			{error && error !== "signedOut" && <p role="alert">{m.errors[error]}</p>}
			{pending ? (
				<p role="status">{pending === "analyse" ? m.analysing : m.comparing}</p>
			) : (
				<button
					type="button"
					className="button button--primary"
					onClick={submit}
					disabled={!ready || checked !== available.length}
				>
					{error === "analyse" || error === "review"
						? t.catalog.retry
						: evidence
							? m.compare
							: m.analyse}
				</button>
			)}
		</section>
	);
}

export function ReviewRail({
	session,
	ready,
	open,
}: {
	session: Session;
	ready: boolean;
	open: (field: Field) => void;
}) {
	const { t, format } = useI18n();
	const m = t.uc004;
	const { finding, wording, fields, pending, error, submit } = session;
	function links(ids: string[]): SourceReference[] {
		return ids.flatMap((id) => {
			const field = fields.find(({ source }) => source === id);
			return field ? [{ id, href: `#${id}`, label: fieldLabel(m, field) }] : [];
		});
	}
	return (
		<aside
			className="uc-rail"
			aria-label={m.title}
			onClickCapture={(event) => {
				// Enhance both the shared panel's field links and the rule links with the same enlarged original.
				if (
					!(event.target instanceof HTMLAnchorElement) ||
					event.ctrlKey ||
					event.metaKey ||
					event.shiftKey ||
					event.altKey
				)
					return;
				const id = event.target.hash.slice(1);
				const field = fields.find(({ source }) => source === id);
				if (field) {
					event.preventDefault();
					open(field);
				}
			}}
		>
			{finding ? (
				<Rules finding={finding} sources={links(finding.sources)} />
			) : (
				<Instructions session={session} ready={ready} />
			)}
			{session.replay && (
				<p className="uc-warning">
					<strong>{m.simulated}</strong> · {m.replay}
				</p>
			)}
			{session.discarded && <p role="status">{m.discarded}</p>}
			{wording && (
				<Draft
					key={wording.revision}
					wording={wording}
					sources={links(wording.draftSources)}
					retry={submit}
				/>
			)}
			{finding?.outcome === "clarification" &&
				!wording &&
				(pending ? (
					<p role="status">{t.review.loading}</p>
				) : (
					<>
						{error && error !== "signedOut" && (
							<p role="alert">{m.errors[error]}</p>
						)}
						<button
							type="button"
							className="button button--primary"
							onClick={submit}
						>
							{error ? t.catalog.retry : m.reword}
						</button>
					</>
				))}
			{wording?.draftStatus === "ready" && finding?.calculation && (
				<details className="uc-template">
					<summary>{m.template}</summary>
					<p>
						{m.templateText.replace(
							"{amount}",
							format.chf(finding.calculation.unitPrice.minor / 100),
						)}
					</p>
				</details>
			)}
		</aside>
	);
}
