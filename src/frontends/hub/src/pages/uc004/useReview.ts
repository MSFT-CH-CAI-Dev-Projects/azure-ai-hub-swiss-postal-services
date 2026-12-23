import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Language, ReviewResultDraftStatus } from "../../generated/api";
import { useI18n } from "../../i18n/I18nProvider";
import type { WorkspaceMessages } from "../../i18n/uc004/messages";
import {
	analyse,
	type Context,
	compare,
	type Example,
	questionSources,
	type Reading,
	RequestFailure,
	type Result,
	type Review,
} from "./api";

export interface Field {
	source: string;
	page: string;
	reading: Reading;
	correction: string | null;
	confirmed: boolean;
}

export function value(field: Field) {
	return field.correction ?? field.reading.raw ?? "";
}

export function fieldLabel(m: WorkspaceMessages, field: Field) {
	const { status, name } = field.reading;
	return `${field.page} · ${m.fields[name]}: ${status === "candidate" ? value(field) : m.unavailable[status]}`;
}

export type Finding = Pick<
	Result,
	"baseline" | "outcome" | "reason" | "sources" | "calculation"
>;
export type Wording = Context &
	Pick<Result, "evidenceId" | "draft" | "draftSources" | "draftStatus"> & {
		simulated?: boolean;
	};

interface State {
	selected: Example;
	sourceRevision: number;
	context: Context;
	evidence?: { evidenceId: string; analysisRevision: number };
	fields: Field[];
	finding?: Finding;
	wording?: Wording;
	replay?: Wording;
	discarded?: boolean;
	pending?: "analyse" | "review";
	error?: "signedOut" | "stale" | "correction" | "analyse" | "review";
}

function initial(selected: Example, language: Language, revision = 0): State {
	return {
		selected,
		sourceRevision: revision,
		context: { case: selected.id, language, perspective: "service", revision },
		fields: [],
	};
}

function advance(context: Context): Context {
	return { ...context, revision: context.revision + 1 };
}

function matches(current: Context, reply: Context) {
	return (
		current.case === reply.case &&
		current.language === reply.language &&
		current.perspective === reply.perspective &&
		current.revision === reply.revision
	);
}

function receive(state: State, reply: Result | Wording): State {
	if (
		!matches(state.context, reply) ||
		state.evidence?.evidenceId !== reply.evidenceId
	) {
		return reply === state.replay
			? { ...state, replay: undefined, discarded: true }
			: state;
	}
	if (!("outcome" in reply)) return { ...state, wording: reply };
	const {
		baseline,
		outcome,
		reason,
		calculation,
		sources,
		draft,
		draftStatus,
		draftSources,
		evidenceId,
	} = reply;
	return {
		...state,
		pending: undefined,
		finding: { baseline, outcome, reason, calculation, sources },
		wording:
			outcome === "clarification"
				? { ...state.context, evidenceId, draft, draftStatus, draftSources }
				: undefined,
	};
}

// E shows an explicitly fictional *previous* draft. Never request wording for the injected error.
function exampleDraft(state: State, text: string): Wording | undefined {
	const reading = state.fields.find(
		(field) => field.reading.simulated,
	)?.reading;
	if (
		state.selected.id !== "E" ||
		!state.evidence ||
		!reading?.raw ||
		state.fields.some(({ reading }) => reading.status !== "candidate") ||
		!questionSources.every((id) =>
			state.fields.some((field) => field.source === id),
		)
	)
		return;
	return {
		...state.context,
		evidenceId: state.evidence.evidenceId,
		draftStatus: ReviewResultDraftStatus.ready,
		draft: text.replace("{amount}", reading.raw),
		draftSources: questionSources,
		simulated: true,
	};
}

export function useReview(first: Example) {
	const { language, t } = useI18n();
	const [state, set] = useState(() => initial(first, Language[language]));
	const pending = useRef<AbortController | null>(null);

	useLayoutEffect(() => {
		set((s) =>
			s.context.language === language
				? s
				: {
						...s,
						context: { ...advance(s.context), language: Language[language] },
						pending: undefined,
						wording: undefined,
					},
		);
		return () => pending.current?.abort();
	}, [language]);

	const { replay } = state;
	const correction = state.fields.find(
		(field) => field.reading.simulated,
	)?.correction;
	useEffect(() => {
		if (!replay || !correction?.trim()) return;
		const timer = window.setTimeout(() => set((s) => receive(s, replay)), 1000);
		return () => window.clearTimeout(timer);
	}, [replay, correction]);

	function select(selected: Example) {
		pending.current?.abort();
		set((s) => initial(selected, s.context.language, s.context.revision + 1));
	}

	function edit(source: string, change: string | boolean) {
		pending.current?.abort();
		set((s) => ({
			...s,
			context: advance(s.context),
			fields: s.fields.map((field) => {
				if (field.source !== source) return field;
				if (typeof change === "boolean") return { ...field, confirmed: change };
				return {
					...field,
					correction: change === field.reading.raw ? null : change,
					confirmed: false,
				};
			}),
			pending: undefined,
			error: undefined,
			finding: undefined,
			wording:
				typeof change === "boolean" && s.wording?.simulated
					? s.wording
					: undefined,
		}));
	}

	async function submit() {
		if (state.pending) return;
		const controller = new AbortController();
		pending.current = controller;
		const { signal } = controller;
		const { evidence, selected } = state;
		const context = advance(state.context);
		const operation = evidence ? "review" : "analyse";
		set({
			...state,
			context,
			pending: operation,
			error: undefined,
			wording: undefined,
		});
		try {
			if (!evidence) {
				const data = await analyse(context, selected.pages, signal);
				if (signal.aborted) return;
				if (!matches(context, data)) throw new Error();
				const next: State = {
					selected,
					sourceRevision: state.sourceRevision,
					context,
					evidence: {
						evidenceId: data.evidenceId,
						analysisRevision: data.revision,
					},
					fields: data.pages.flatMap((page) =>
						page.fields.map((reading) => ({
							source: `${page.id}.${reading.name}`,
							page: page.id,
							reading,
							correction: null,
							confirmed: false,
						})),
					),
				};
				const previous = exampleDraft(next, t.uc004.replayQuestion);
				set({ ...next, replay: previous, wording: previous });
				return;
			}
			const body: Review = {
				...context,
				...evidence,
				fields: state.fields.map(
					({ source, reading, correction, confirmed }) => ({
						source,
						original: reading.raw,
						correction,
						confirmed,
					}),
				),
			};
			const result = await compare(body, signal);
			if (signal.aborted) return;
			if (!matches(context, result)) throw new Error();
			set((s) => receive(s, result));
		} catch (error) {
			if (signal.aborted) return;
			const status = error instanceof RequestFailure ? error.status : undefined;
			if (status === 401 || status === 403 || status === 409) {
				set({
					...initial(selected, context.language, context.revision),
					error: status === 409 ? "stale" : "signedOut",
				});
			} else {
				set((s) => ({
					...s,
					pending: undefined,
					error: status === 422 && evidence ? "correction" : operation,
				}));
			}
		}
	}

	return { ...state, select, edit, submit };
}

export type Session = ReturnType<typeof useReview>;
