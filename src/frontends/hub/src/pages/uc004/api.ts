import {
	type components,
	FieldName,
	ReadingStatus,
	Reason,
	ReviewResultBaseline,
	ReviewResultDraftStatus,
	ReviewResultOutcome,
} from "../../generated/api";
import type { CaseKey } from "../../i18n/uc004/messages";

type Schema = components["schemas"];
export type Example = Schema["CaseSummary"] & { labelKey: CaseKey };
export type Context = Schema["Context"];
export type Result = Schema["ReviewResult"];
export type Reading = Schema["Reading"];
export type Review = Schema["ReviewRequest"];
export type Original = Schema["Transcript"] & { page: string; src: string };

const root = "/api/uc-004";

export class RequestFailure extends Error {
	constructor(readonly status: number) {
		super();
	}
}

async function request<T>(
	path: string,
	signal: AbortSignal,
	body?: Context,
): Promise<T> {
	const response = await fetch(`${root}/${path}`, {
		method: body ? "POST" : "GET",
		mode: "same-origin",
		credentials: "same-origin",
		cache: "no-store",
		redirect: "error",
		headers: {
			Accept: "application/json",
			...(body && { "Content-Type": "application/json" }),
		},
		body: body && JSON.stringify(body),
		signal,
	});
	if (!response.ok) throw new RequestFailure(response.status);
	return response.json();
}

function validCase(item: Schema["CaseSummary"]): item is Example {
	return (
		/^[A-G]$/.test(item.id) &&
		item.labelKey === `case${item.id}` &&
		Array.isArray(item.pages) &&
		item.pages.includes("D1") &&
		item.pages.includes("F1") &&
		item.pages.every((page) => /^(D[12]|F1)$/.test(page)) &&
		new Set(item.pages).size === item.pages.length
	);
}

export async function listCases(signal: AbortSignal) {
	const cases = await request<Schema["CaseSummary"][]>("cases", signal);
	if (
		!Array.isArray(cases) ||
		!cases.length ||
		!cases.every(validCase) ||
		new Set(cases.map(({ id }) => id)).size !== cases.length
	)
		throw new Error();
	return cases;
}

export async function loadOriginals(
	{ id, pages }: Example,
	revision: number,
	signal: AbortSignal,
): Promise<Original[]> {
	const texts = await request<Record<string, Schema["Transcript"]>>(
		`cases/${id}/transcripts`,
		signal,
	);
	return ["D1", "F1", "D2"]
		.filter((page) => pages.includes(page))
		.map((page) => {
			const transcript = texts[page];
			if (
				!transcript?.text.trim() ||
				transcript.language !== (page === "F1" ? "fr" : "de")
			)
				throw new Error();
			return {
				...transcript,
				page,
				src: `${root}/cases/${id}/pages/${page}?revision=${revision}`,
			};
		});
}

function validReading(field: Reading) {
	const { name, polygon, status, raw } = field;
	return (
		Object.values(FieldName).includes(name) &&
		Object.values(ReadingStatus).includes(status) &&
		(raw === null || typeof raw === "string") &&
		(polygon === null ||
			(polygon.length === 8 &&
				polygon.every(
					(point) => Number.isFinite(point) && point >= 0 && point <= 1,
				))) &&
		(status !== "candidate" || (raw && polygon && field.normalized != null))
	);
}

export async function analyse(
	context: Context,
	pages: string[],
	signal: AbortSignal,
) {
	const analysis = await request<Schema["Analysis"]>(
		"analyse",
		signal,
		context,
	);
	if (
		!/^[a-f0-9]{64}$/.test(analysis.evidenceId) ||
		analysis.pages.length !== pages.length ||
		!pages.every((id) => {
			const fields = analysis.pages.find((page) => page.id === id)?.fields;
			return (
				fields?.length &&
				fields.every(validReading) &&
				new Set(fields.map(({ name }) => name)).size === fields.length
			);
		})
	)
		throw new Error();
	return analysis;
}

export const questionSources = [
	"D1.value",
	"D1.quantity",
	"F1.unitPrice",
	"F1.total",
];

function validCalculation(amounts: Result["calculation"]) {
	if (amounts === null) return true;
	return (
		Number.isSafeInteger(amounts.quantity) &&
		[amounts.unitPrice, amounts.printedTotal, amounts.calculatedTotal].every(
			(money) => money.currency === "CHF" && Number.isSafeInteger(money.minor),
		)
	);
}

export async function compare(body: Review, signal: AbortSignal) {
	const result = await request<Result>("review", signal, body);
	if (result.evidenceId !== body.evidenceId) throw new RequestFailure(409);
	if (
		!Object.values(Reason).includes(result.reason) ||
		!Object.values(ReviewResultBaseline).includes(result.baseline) ||
		!Object.values(ReviewResultOutcome).includes(result.outcome) ||
		!Object.values(ReviewResultDraftStatus).includes(result.draftStatus) ||
		!validCalculation(result.calculation) ||
		!result.sources.length ||
		!result.sources.every((id) =>
			body.fields.some(({ source }) => source === id),
		)
	)
		throw new Error();
	if (
		result.draftStatus === "ready" &&
		(!result.calculation ||
			typeof result.draft !== "string" ||
			!result.draft.trim() ||
			!Array.isArray(result.draftSources) ||
			result.draftSources?.length !== questionSources.length ||
			!questionSources.every(
				(id) => result.draftSources.includes(id) && result.sources.includes(id),
			))
	) {
		return {
			...result,
			draftStatus: ReviewResultDraftStatus.invalid,
			draft: null,
			draftSources: [],
		};
	}
	return result;
}
