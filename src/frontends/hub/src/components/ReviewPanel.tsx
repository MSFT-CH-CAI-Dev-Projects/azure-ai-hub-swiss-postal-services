import { useId } from "react";
import { useI18n } from "../i18n/I18nProvider";

export interface SourceReference {
	id: string;
	label: string;
	href: string;
}

type SourceList = readonly [SourceReference, ...SourceReference[]];

export type ReviewState =
	| { status: "loading" }
	| { status: "error" | "missing"; message: string }
	| { status: "draft"; content: string; sources: SourceList }
	| {
			status: "reviewed";
			content: string;
			sources: SourceList;
			decision: "accepted" | "edited" | "rejected";
	  };

export function ReviewPanel({
	reviewer,
	state,
	onAccept,
	onEdit,
	onReject,
}: {
	reviewer: string;
	state: ReviewState;
	onAccept: () => void;
	onEdit: () => void;
	onReject: () => void;
}) {
	const { t } = useI18n();
	const headingId = useId();
	const status =
		state.status === "reviewed"
			? t.review[state.decision]
			: t.review[state.status];
	const statusKind =
		state.status === "reviewed" ? state.decision : state.status;

	return (
		<section className="review-panel" aria-labelledby={headingId}>
			<header className="review-panel__header">
				<h2 id={headingId} className="review-panel__title">
					{t.review.heading}
				</h2>
				<span
					className={`review-panel__status review-panel__status--${statusKind}`}
					role={state.status === "reviewed" ? "status" : undefined}
				>
					{status}
				</span>
			</header>
			<p className="review-panel__reviewer">
				<span>{t.review.reviewer}:</span> {reviewer}
			</p>
			{state.status === "loading" && (
				<p className="review-panel__message" role="status">
					{t.review.loading}
				</p>
			)}
			{(state.status === "error" || state.status === "missing") && (
				<p
					className="review-panel__message"
					role={state.status === "error" ? "alert" : "status"}
				>
					{state.message}
				</p>
			)}
			{(state.status === "draft" || state.status === "reviewed") && (
				<div className="review-panel__body">
					<p className="review-panel__content">{state.content}</p>
					<div className="review-panel__sources">
						<h3>{t.review.sources}</h3>
						<ul>
							{state.sources.map((source) => (
								<li key={source.id}>
									<a href={source.href}>{source.label}</a>
								</li>
							))}
						</ul>
					</div>
					{state.status === "draft" ? (
						<div className="review-panel__actions">
							<button
								type="button"
								className="button button--primary"
								onClick={onAccept}
							>
								{t.review.accept}
							</button>
							<button
								type="button"
								className="button button--outline"
								onClick={onEdit}
							>
								{t.review.edit}
							</button>
							<button
								type="button"
								className="button button--outline"
								onClick={onReject}
							>
								{t.review.reject}
							</button>
						</div>
					) : null}
				</div>
			)}
		</section>
	);
}
