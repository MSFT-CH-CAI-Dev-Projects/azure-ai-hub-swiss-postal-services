import type { WorkspaceMessages } from "./messages";

export const uc004: WorkspaceMessages = {
	title: "Check the declared value",
	role: "Import clearance specialist",
	local: "The question will not be sent.",
	caseLabel: "Example case",
	cases: {
		caseA: "Unspecified value",
		caseB: "Total value",
		caseC: "Two parcels",
		caseD: "Obscured amount",
		caseE: "Reading error (simulation)",
		caseF: "Two currencies",
		caseG: "Invoice total",
	},
	declaration: "Customs declaration",
	invoice: "Invoice",
	enlarge: "Enlarge",
	close: "Close",
	readings: "AI readings",
	confirmed: "Checked",
	original: "Original reading",
	fields: {
		order: "Order",
		parcel: "Parcel",
		quantity: "Quantity",
		item: "Item",
		valueLabel: "Label",
		value: "Amount",
		unitPrice: "Unit price",
		shipping: "Shipping",
		total: "Total amount",
	},
	unavailable: {
		missing: "Missing",
		unreadable: "Unreadable",
		conflict: "Conflicting",
	},
	overview: "One notebook or the whole parcel?",
	instruction:
		"Extract the fields with Azure AI. Then check the highlighted readings against the originals.",
	analyse: "Extract fields",
	analysing: "Azure AI is reading the documents…",
	check: "Check the readings",
	confirm:
		"Select a field to locate it. Correct any errors and confirm each readable field. Check both order references even when they match.",
	compare: "Compare fields",
	comparing: "Checking the fields against the rules…",
	form: "Required fields and arithmetic",
	baseline: { incomplete: "Incomplete", pass: "Pass", fail: "Fail" },
	rules: "Rule comparison",
	outcome: {
		clarification: "Clarification possible",
		match: "Total value matches",
		manual_review: "Manual review",
	},
	reason: {
		unit_or_total:
			"“Wert” matches the unit price. It is unclear whether this amount covers one notebook or all of them.",
		explicit_total:
			"The explicitly declared total matches the invoice. No question needed.",
		missing_allocation:
			"One invoice covers two parcels. Without a packing list, the items cannot be assigned to a parcel.",
		unreadable_value:
			"The declared amount is obscured. It cannot be inferred from the invoice.",
		ambiguous_label_after_correction:
			"The amounts agree, but “Wert” does not explicitly mean total value.",
		currency_mismatch: "Not all amounts are in CHF. No currency conversion.",
		inconsistent_invoice:
			"The printed total differs from quantity × unit price.",
		unavailable: "Evidence is missing, unreadable or conflicting.",
		unconfirmed: "Confirm the remaining fields.",
		simulated_reading:
			"Correct the simulated reading error against the original.",
		order_mismatch: "The documents cannot be linked to the same order.",
		parcel_mismatch: "The documents cannot be linked to the same parcel.",
		item_mismatch: "The items cannot be matched reliably.",
		quantity_mismatch: "The quantities differ.",
		nonzero_shipping:
			"This comparison requires explicit zero shipping charges on both documents.",
		value_mismatch: "The unit price and total do not explain the difference.",
	},
	printedTotal: "Printed total",
	ruleSources: "Evidence for the comparison",
	simulated: "Simulation",
	replay:
		"The misreading and previous draft are simulated. Correct the amount on D1. A late copy of the draft will be replayed.",
	replayQuestion:
		"Is {amount} for one notebook or for all the notebooks together?",
	discarded: "Late copy discarded. The old draft remains invalid.",
	template: "Fixed template for comparison",
	templateText: "Is {amount} the unit price or the total?",
	reword: "Draft in this language",
	save: "Apply edit",
	cancel: "Cancel",
	reopen: "Review again",
	loading: "Loading examples…",
	errors: {
		cases: "The cases could not be loaded.",
		image: "The original page is unavailable.",
		analyse:
			"The fields could not be extracted. The originals are still available.",
		review: "The comparison is unavailable. Your readings have been kept.",
		stale:
			"The source data changed. Extract the fields again and check the new readings.",
		correction:
			"Check the corrections. Include the currency, use a whole number for quantity and enter the label as printed.",
	},
	draftErrors: {
		timeout: "The response took too long.",
		refused: "The model declined to draft a question.",
		invalid: "The response failed the language or source check.",
		unavailable: "The draft is unavailable. Review the evidence manually.",
	},
};
