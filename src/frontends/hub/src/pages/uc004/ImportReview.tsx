import { useEffect, useState } from "react";
import { useI18n } from "../../i18n/I18nProvider";
import { type Example, listCases, RequestFailure } from "./api";
import { Documents } from "./Documents";
import { useReview } from "./useReview";

function SignedOut() {
	const { t } = useI18n();
	return (
		<div className="uc-message" role="alert">
			<p>{t.catalog.signedOutText}</p>
			<button
				type="button"
				className="button button--outline"
				onClick={() => window.location.reload()}
			>
				{t.catalog.reload}
			</button>
		</div>
	);
}

function Workspace({ cases, first }: { cases: Example[]; first: Example }) {
	const {
		t: { uc004: m },
	} = useI18n();
	const session = useReview(first);
	if (session.error === "signedOut") return <SignedOut />;
	return (
		<>
			<label className="uc-select">
				{m.caseLabel}
				<select
					value={session.selected.id}
					onChange={(event) => {
						const selected = cases.find(
							(item) => item.id === event.target.value,
						);
						if (selected) session.select(selected);
					}}
				>
					{cases.map(({ id, labelKey }) => (
						<option key={id} value={id}>
							{id} · {m.cases[labelKey]}
						</option>
					))}
				</select>
			</label>
			<Documents key={session.selected.id} session={session} />
		</>
	);
}

export function ImportReview() {
	const { t } = useI18n();
	const m = t.uc004;
	const [cases, setCases] = useState<
		Example[] | "loading" | "error" | "signedOut"
	>("loading");

	useEffect(() => {
		if (cases !== "loading") return;
		const controller = new AbortController();
		const { signal } = controller;
		listCases(signal)
			.then((items) => {
				if (!signal.aborted) setCases(items);
			})
			.catch((error) => {
				if (signal.aborted) return;
				setCases(
					error instanceof RequestFailure && [401, 403].includes(error.status)
						? "signedOut"
						: "error",
				);
			});
		return () => controller.abort();
	}, [cases]);

	return (
		<div className="uc-review">
			<div className="container uc-layout">
				<div className="uc-title">
					<h1>{m.title}</h1>
					<p>
						{t.review.reviewer}: {m.role} · {m.local}
					</p>
				</div>
				{cases === "loading" ? (
					<p className="uc-message" role="status">
						{m.loading}
					</p>
				) : cases === "signedOut" ? (
					<SignedOut />
				) : cases === "error" ? (
					<div className="uc-message" role="alert">
						<p>{m.errors.cases}</p>
						<button
							type="button"
							className="button button--outline"
							onClick={() => setCases("loading")}
						>
							{t.catalog.retry}
						</button>
					</div>
				) : (
					cases[0] && <Workspace cases={cases} first={cases[0]} />
				)}
			</div>
		</div>
	);
}
