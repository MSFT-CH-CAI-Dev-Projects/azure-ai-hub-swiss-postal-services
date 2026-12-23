import type { Messages } from "./messages";
import { uc004 } from "./uc004/en";

export const en: Messages = {
	meta: { title: "Azure AI Demo Hub for Swiss Postal Services" },
	brand: { name: "Azure AI Demo Hub", tagline: "Swiss postal services" },
	nav: {
		skip: "Skip to content",
		home: "Go to the start page",
		language: "Language",
		theme: "Presentation theme",
		themeAzure: "Azure",
		themePostal: "Postal",
	},
	notice: {
		synthetic: "Synthetic demo data",
		disclaimer:
			"Synthetic data only. Not for production use or operational decisions.",
	},
	hero: {
		eyebrow: "Azure AI for Swiss postal services",
		headlineLead: "AI proposes.",
		headlineRest: "People decide.",
		lead: "Explore what current Azure AI and machine learning can do in credible postal workflows, and where they fall short.",
		primary: "See the demos",
		secondary: "How a demo works",
		imageAlt:
			"Illustration of a parcel conveyor, a delivery van on a lake road and a mountain railway under an Alpine peak.",
	},
	statement:
		"Each demo follows one postal workflow. Azure AI drafts a proposal from synthetic inputs and shows where it comes from. The assigned specialist reviews it, edits it or rejects it.",
	steps: {
		heading: "How a demo works",
		items: [
			{
				title: "Synthetic case",
				text: "A fictional parcel, document or route event starts the workflow.",
			},
			{
				title: "AI proposal",
				text: "Azure AI drafts a result and links each finding to its source.",
			},
			{
				title: "Review by a specialist",
				text: "They accept, edit or reject the proposal. Nothing acts on live systems.",
			},
		],
	},
	catalog: {
		eyebrow: "Demos",
		emptyLead: "No demo is released yet.",
		emptyRest: "Demos appear here after they are built and verified.",
		emptyText:
			"A specified idea is not yet a working demo, so nothing is shown here until it has been verified.",
		readyLead: "Open a workflow.",
		readyRest: "Review what the AI proposes.",
		loading: "Loading demos",
		open: "Open demo",
		perspectives: "Perspectives",
		errorTitle: "The demo list could not be loaded.",
		errorText: "Check the connection and try again.",
		retry: "Try again",
		signedOutTitle: "Your session has ended.",
		signedOutText: "Sign in again to continue.",
		reload: "Reload",
	},
	perspectives: { operations: "Operations", service: "Service" },
	perspectiveControl: { switch: "Choose perspective" },
	review: {
		heading: "AI draft",
		reviewer: "Reviewing role",
		loading: "Loading draft",
		error: "Draft unavailable",
		missing: "No draft to review",
		draft: "Needs review",
		sources: "Sources",
		accept: "Accept",
		edit: "Edit",
		reject: "Reject",
		accepted: "Accepted",
		edited: "Edited",
		rejected: "Rejected",
	},
	footer: {
		independent:
			"An independent demonstration of Azure AI for Swiss postal services. Not an official service.",
		signOut: "Sign out",
	},
	uc004,
	demos: { "uc-004.title": uc004.title },
};
