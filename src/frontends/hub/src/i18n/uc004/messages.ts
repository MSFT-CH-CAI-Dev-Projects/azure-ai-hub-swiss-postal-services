import type {
	components,
	FieldName,
	ReadingStatus,
	Reason,
} from "../../generated/api";

type Result = components["schemas"]["ReviewResult"];
export type CaseKey = `case${"A" | "B" | "C" | "D" | "E" | "F" | "G"}`;

export interface WorkspaceMessages {
	title: string;
	role: string;
	local: string;
	caseLabel: string;
	cases: Record<CaseKey, string>;
	declaration: string;
	invoice: string;
	enlarge: string;
	close: string;
	readings: string;
	confirmed: string;
	original: string;
	fields: Record<FieldName, string>;
	unavailable: Record<Exclude<`${ReadingStatus}`, "candidate">, string>;
	overview: string;
	instruction: string;
	analyse: string;
	analysing: string;
	check: string;
	confirm: string;
	compare: string;
	comparing: string;
	form: string;
	baseline: Record<Result["baseline"], string>;
	rules: string;
	outcome: Record<Result["outcome"], string>;
	reason: Record<Reason, string>;
	printedTotal: string;
	ruleSources: string;
	simulated: string;
	replay: string;
	replayQuestion: string;
	discarded: string;
	template: string;
	templateText: string;
	reword: string;
	save: string;
	cancel: string;
	reopen: string;
	loading: string;
	errors: Record<
		"cases" | "image" | "analyse" | "review" | "stale" | "correction",
		string
	>;
	draftErrors: Record<
		Exclude<`${Result["draftStatus"]}`, "ready" | "not_requested">,
		string
	>;
}
