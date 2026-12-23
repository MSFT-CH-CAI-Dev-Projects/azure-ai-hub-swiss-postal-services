import type { ReactNode } from "react";
import type { Demo } from "../catalog";
import { useI18n } from "../i18n/I18nProvider";
import { useCatalog } from "../useCatalog";
import { PerspectiveTag } from "./PerspectiveTag";

function DemoTile({ demo }: { demo: Demo }) {
	const { t } = useI18n();
	const title = t.demos[demo.titleKey] ?? demo.titleKey;
	return (
		<li className="tile">
			<h3 className="tile__title">{title}</h3>
			<div className="tile__foot">
				<ul className="tags" aria-label={t.catalog.perspectives}>
					{demo.perspectives.map((perspective) => (
						<li key={perspective}>
							<PerspectiveTag perspective={perspective} />
						</li>
					))}
				</ul>
				<a className="button button--primary" href={demo.route}>
					{t.catalog.open}
					<span className="visually-hidden">: {title}</span>
				</a>
			</div>
		</li>
	);
}

export function CatalogSection() {
	const { t } = useI18n();
	const { state, reload } = useCatalog();

	const demos = state.status === "ready" ? state.catalog.demos : [];

	let heading: ReactNode;
	if (state.status === "loading") {
		heading = t.catalog.loading;
	} else if (state.status === "error") {
		heading = t.catalog.errorTitle;
	} else if (state.status === "signed-out") {
		heading = t.catalog.signedOutTitle;
	} else {
		const [lead, rest] =
			demos.length > 0
				? [t.catalog.readyLead, t.catalog.readyRest]
				: [t.catalog.emptyLead, t.catalog.emptyRest];
		heading = (
			<>
				{lead} <span className="two-tone__rest">{rest}</span>
			</>
		);
	}

	return (
		<section
			id="demos"
			className="section section--soft"
			aria-labelledby="catalog-heading"
		>
			<div className="container">
				<p className="eyebrow">{t.catalog.eyebrow}</p>
				<h2 id="catalog-heading" className="heading">
					{heading}
				</h2>
				<div className="catalog" aria-live="polite">
					{state.status === "loading" && (
						<div
							className="skeleton"
							role="status"
							aria-label={t.catalog.loading}
						>
							<span />
							<span />
						</div>
					)}
					{state.status === "ready" && demos.length === 0 && (
						<div className="panel">
							<p className="panel__text">{t.catalog.emptyText}</p>
						</div>
					)}
					{demos.length > 0 && (
						<ul className="tiles">
							{demos.map((demo) => (
								<DemoTile key={demo.id} demo={demo} />
							))}
						</ul>
					)}
					{state.status === "error" && (
						<div className="panel" role="alert">
							<p className="panel__text">{t.catalog.errorText}</p>
							<button
								type="button"
								className="button button--outline"
								onClick={reload}
							>
								{t.catalog.retry}
							</button>
						</div>
					)}
					{state.status === "signed-out" && (
						<div className="panel" role="alert">
							<p className="panel__text">{t.catalog.signedOutText}</p>
							<button
								type="button"
								className="button button--outline"
								onClick={() => window.location.reload()}
							>
								{t.catalog.reload}
							</button>
						</div>
					)}
				</div>
			</div>
		</section>
	);
}
