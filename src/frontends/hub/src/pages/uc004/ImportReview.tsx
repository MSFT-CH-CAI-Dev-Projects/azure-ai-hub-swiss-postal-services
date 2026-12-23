import { type ReactNode, useCallback, useEffect, useState } from "react";
import { useI18n } from "../../i18n/I18nProvider";
import { type Example, listCases, loadOriginals, RequestFailure } from "./api";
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
	const { selected, sourceRevision } = session;
	const load = useCallback(
		(signal: AbortSignal) => loadOriginals(selected, sourceRevision, signal),
		[selected, sourceRevision],
	);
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
			<Load key={sourceRevision} load={load} errorMessage={m.errors.image}>
				{(originals) => <Documents session={session} originals={originals} />}
			</Load>
		</>
	);
}

function Load<T extends object>({
	load,
	errorMessage,
	children,
}: {
	load: (signal: AbortSignal) => Promise<T>;
	errorMessage: string;
	children: (data: T) => ReactNode;
}) {
	const { t } = useI18n();
	const [result, setResult] = useState<T | "loading" | "error" | "signedOut">(
		"loading",
	);

	useEffect(() => {
		if (result !== "loading") return;
		const controller = new AbortController();
		const { signal } = controller;
		load(signal)
			.then((items) => {
				if (!signal.aborted) setResult(items);
			})
			.catch((error) => {
				if (signal.aborted) return;
				setResult(
					error instanceof RequestFailure && [401, 403].includes(error.status)
						? "signedOut"
						: "error",
				);
			});
		return () => controller.abort();
	}, [result, load]);
	if (result === "signedOut") return <SignedOut />;
	if (result === "loading")
		return (
			<p className="uc-message" role="status">
				{t.uc004.loading}
			</p>
		);
	if (result === "error")
		return (
			<div className="uc-message" role="alert">
				<p>{errorMessage}</p>
				<button
					type="button"
					className="button button--outline"
					onClick={() => setResult("loading")}
				>
					{t.catalog.retry}
				</button>
			</div>
		);
	return children(result);
}

export function ImportReview() {
	const { t } = useI18n();
	const m = t.uc004;
	return (
		<div className="uc-review">
			<div className="container uc-layout">
				<div className="uc-title">
					<h1>{m.title}</h1>
					<p>
						{t.review.reviewer}: {m.role} · {m.local}
					</p>
				</div>
				<Load load={listCases} errorMessage={m.errors.cases}>
					{(cases) => cases[0] && <Workspace cases={cases} first={cases[0]} />}
				</Load>
			</div>
		</div>
	);
}
