import { useEffect, useState } from "react";
import { useI18n } from "../../i18n/I18nProvider";
import type { WorkspaceMessages } from "../../i18n/uc004/messages";
import type { Original } from "./api";
import { Dialog } from "./Dialog";
import { ReviewRail } from "./ReviewRail";
import { type Field, fieldLabel, type Session, value } from "./useReview";

interface Selection {
	page: string;
	source?: string;
}

function pageTitle(m: WorkspaceMessages, page: string) {
	return `${page} · ${page === "F1" ? m.invoice : m.declaration}`;
}

// The mapper returns rectangular bounds in page fractions. Keep the outline outside the printed text.
function bounds(polygon: number[]) {
	const x = polygon.filter((_, i) => i % 2 === 0);
	const y = polygon.filter((_, i) => i % 2 === 1);
	return {
		left: `${100 * Math.min(...x)}%`,
		top: `${100 * Math.min(...y)}%`,
		width: `${100 * (Math.max(...x) - Math.min(...x))}%`,
		height: `${100 * (Math.max(...y) - Math.min(...y))}%`,
	};
}

function Scan({
	original,
	marks,
	onLoad,
	onError,
}: {
	original: Original;
	marks: Field[];
	onLoad?: () => void;
	onError: () => void;
}) {
	return (
		<div className="uc-scan">
			<img
				src={original.src}
				lang={original.language}
				alt={original.text}
				width={1200}
				height={800}
				onLoad={onLoad}
				onError={onError}
			/>
			{marks.map(
				({ source, reading }) =>
					reading.polygon && (
						<span
							key={source}
							aria-hidden="true"
							className="uc-mark"
							data-source={source}
							style={bounds(reading.polygon)}
						/>
					),
			)}
		</div>
	);
}

function Enlarged({
	original,
	field,
	onClose,
}: {
	original: Original;
	field?: Field;
	onClose: () => void;
}) {
	const {
		t: { uc004: m },
	} = useI18n();
	const [failed, setFailed] = useState(false);
	return (
		<Dialog
			title={field ? fieldLabel(m, field) : pageTitle(m, original.page)}
			onClose={onClose}
		>
			{field && (field.correction !== null || field.reading.simulated) && (
				<p>
					{field.reading.simulated && `${m.simulated} · `}
					{m.original}: {field.reading.raw}
				</p>
			)}
			{failed ? (
				<p role="alert">{m.errors.image}</p>
			) : (
				<Scan
					original={original}
					marks={field ? [field] : []}
					onError={() => setFailed(true)}
				/>
			)}
		</Dialog>
	);
}

function ReadingRow({
	field,
	mark,
	focus,
	open,
	edit,
}: {
	field: Field;
	mark: boolean;
	focus: () => void;
	open: () => void;
	edit: Session["edit"];
}) {
	const {
		t: { uc004: m },
	} = useI18n();
	const { source, reading, page, correction, confirmed } = field;
	const label = m.fields[reading.name];
	const name = `${label} ${page}`;
	const corrected = correction !== null;
	return (
		<div className="uc-field" data-mark={mark}>
			<button
				type="button"
				className="uc-field-source"
				aria-label={`${name} · ${m.enlarge}`}
				aria-haspopup="dialog"
				title={m.enlarge}
				onFocus={focus}
				onClick={open}
			>
				{label}
			</button>
			{reading.status === "candidate" ? (
				<>
					<input
						id={source}
						type="text"
						aria-label={name}
						maxLength={40}
						autoComplete="off"
						spellCheck={false}
						value={value(field)}
						onFocus={focus}
						aria-describedby={
							corrected || reading.simulated ? `note-${source}` : undefined
						}
						onChange={(event) => edit(source, event.target.value)}
					/>
					<label className="uc-confirm">
						<input
							type="checkbox"
							aria-label={`${m.confirmed}: ${name}`}
							checked={confirmed}
							disabled={
								!value(field).trim() || (reading.simulated && !corrected)
							}
							onFocus={focus}
							onChange={(event) => edit(source, event.target.checked)}
						/>
					</label>
					{(corrected || reading.simulated) && (
						<span className="uc-original" id={`note-${source}`}>
							{reading.simulated && `${m.simulated} · `}
							{m.original}: {reading.raw}
						</span>
					)}
				</>
			) : (
				<span id={source} className="uc-warning">
					{m.unavailable[reading.status]}
				</span>
			)}
		</div>
	);
}

function Page({
	session,
	original,
	open,
	loaded,
}: {
	session: Session;
	original: Original;
	open: (selection: Selection) => void;
	loaded: () => void;
}) {
	const { t } = useI18n();
	const m = t.uc004;
	const { page } = original;
	const [failed, setFailed] = useState(false);
	const [focus, setFocus] = useState<string>();
	const fields = session.fields.filter((field) => field.page === page);
	const sources = session.finding?.sources;
	const marks = fields.filter((field) =>
		focus
			? field.source === focus
			: sources
				? sources.includes(field.source)
				: field.reading.name === (page === "F1" ? "unitPrice" : "value"),
	);
	useEffect(() => {
		if (sources) setFocus(undefined);
	}, [sources]);
	const title = pageTitle(m, page);
	return (
		<section
			className="uc-document"
			id={`page-${page}`}
			aria-labelledby={`heading-${page}`}
		>
			<header className="uc-page-heading">
				<h2 id={`heading-${page}`}>{title}</h2>
				{page === "D1" && session.selected.pages.includes("D2") && (
					<a href="#page-D2">D2</a>
				)}
				{!failed && (
					<button
						type="button"
						className="uc-enlarge"
						aria-label={`${m.enlarge}: ${title}`}
						onClick={() =>
							open({
								page,
								source: marks.length === 1 ? marks[0]?.source : undefined,
							})
						}
					>
						<svg
							viewBox="0 0 16 16"
							width="16"
							height="16"
							aria-hidden="true"
							fill="none"
							stroke="currentColor"
							strokeWidth="1.5"
						>
							<circle cx="6.5" cy="6.5" r="5" />
							<path d="m10 10 4.5 4.5M4 6.5h5m-2.5-2.5v5" />
						</svg>
						{m.enlarge}
					</button>
				)}
			</header>
			{failed ? (
				<div className="uc-message" role="alert">
					<p>{m.errors.image}</p>
					<button
						type="button"
						className="button button--outline"
						onClick={() => setFailed(false)}
					>
						{t.catalog.retry}
					</button>
				</div>
			) : (
				<Scan
					original={original}
					marks={marks}
					onLoad={loaded}
					onError={() => setFailed(true)}
				/>
			)}
			{fields.length > 0 && (
				<div className="uc-readings">
					<div className="uc-columns">
						<h3>{m.readings}</h3>
						<span>{m.confirmed}</span>
					</div>
					{fields.map((field) => (
						<ReadingRow
							key={field.source}
							field={field}
							mark={marks.includes(field)}
							focus={() => setFocus(field.source)}
							open={() => open({ page, source: field.source })}
							edit={session.edit}
						/>
					))}
				</div>
			)}
		</section>
	);
}

export function Documents({
	session,
	originals,
}: {
	session: Session;
	originals: Original[];
}) {
	const [selection, setSelection] = useState<Selection>();
	const enlarged = originals.find(({ page }) => page === selection?.page);
	const [loaded, setLoaded] = useState<Set<string>>(new Set());
	const { selected, evidence } = session;
	useEffect(() => {
		if (evidence && document.activeElement === document.body) {
			document
				.getElementById(selected.id === "E" ? "D1.value" : "D1.order")
				?.focus();
		}
	}, [evidence, selected]);
	return (
		<div className="uc-grid">
			{originals.map((original) => (
				<Page
					key={original.page}
					session={session}
					original={original}
					open={setSelection}
					loaded={() => setLoaded((pages) => new Set(pages).add(original.page))}
				/>
			))}
			<ReviewRail
				session={session}
				ready={loaded.size === selected.pages.length}
				open={({ page, source }) => setSelection({ page, source })}
			/>
			{enlarged && (
				<Enlarged
					original={enlarged}
					field={session.fields.find(
						({ source }) => source === selection?.source,
					)}
					onClose={() => setSelection(undefined)}
				/>
			)}
		</div>
	);
}
