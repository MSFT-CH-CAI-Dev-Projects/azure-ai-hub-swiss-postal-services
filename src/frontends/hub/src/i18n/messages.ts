import type { Perspective } from "../catalog";
import type { WorkspaceMessages } from "./uc004/messages";

interface Step {
	title: string;
	text: string;
}

export interface Messages {
	meta: { title: string };
	brand: { name: string; tagline: string };
	nav: {
		skip: string;
		home: string;
		language: string;
		theme: string;
		themeAzure: string;
		themePostal: string;
	};
	notice: { synthetic: string; disclaimer: string };
	hero: {
		eyebrow: string;
		headlineLead: string;
		headlineRest: string;
		lead: string;
		primary: string;
		secondary: string;
		imageAlt: string;
	};
	statement: string;
	steps: { heading: string; items: readonly [Step, Step, Step] };
	catalog: {
		eyebrow: string;
		emptyLead: string;
		emptyRest: string;
		emptyText: string;
		readyLead: string;
		readyRest: string;
		loading: string;
		open: string;
		perspectives: string;
		errorTitle: string;
		errorText: string;
		retry: string;
		signedOutTitle: string;
		signedOutText: string;
		reload: string;
	};
	perspectives: Record<Perspective, string>;
	perspectiveControl: { switch: string };
	review: {
		heading: string;
		reviewer: string;
		loading: string;
		error: string;
		missing: string;
		draft: string;
		sources: string;
		accept: string;
		edit: string;
		reject: string;
		accepted: string;
		edited: string;
		rejected: string;
	};
	footer: { independent: string; signOut: string };
	uc004: WorkspaceMessages;
	// Demo titles, keyed by the titleKey that the release catalog publishes.
	demos: Readonly<Record<string, string>>;
}
