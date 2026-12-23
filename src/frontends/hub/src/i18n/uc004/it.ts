import type { WorkspaceMessages } from "./messages";

export const uc004: WorkspaceMessages = {
	title: "Verificare il valore dichiarato",
	role: "Specialista dello sdoganamento all’importazione",
	local: "La domanda non verrà inviata.",
	caseLabel: "Caso di esempio",
	cases: {
		caseA: "Valore non specificato",
		caseB: "Valore totale",
		caseC: "Due pacchi",
		caseD: "Importo coperto",
		caseE: "Errore di lettura (simulazione)",
		caseF: "Due valute",
		caseG: "Totale della fattura",
	},
	declaration: "Dichiarazione doganale",
	invoice: "Fattura",
	enlarge: "Ingrandisci",
	close: "Chiudi",
	readings: "Lettura dell’IA",
	confirmed: "Verificato",
	original: "Prima lettura",
	fields: {
		order: "Ordine",
		parcel: "Pacco",
		quantity: "Quantità",
		item: "Articolo",
		valueLabel: "Dicitura",
		value: "Importo",
		unitPrice: "Prezzo unitario",
		shipping: "Spedizione",
		total: "Importo totale",
	},
	unavailable: {
		missing: "Mancante",
		unreadable: "Illeggibile",
		conflict: "Contraddittorio",
	},
	overview: "Un quaderno o tutto il pacco?",
	instruction:
		"Estraete i campi con Azure AI. Verificate poi i passaggi evidenziati sugli originali.",
	analyse: "Estrai i campi",
	analysing: "Azure AI legge i documenti…",
	check: "Verificare i campi",
	confirm:
		"Selezionate un campo per localizzarlo. Correggete gli errori e confermate ogni campo leggibile. Verificate i due numeri d’ordine anche se coincidono.",
	compare: "Confronta i dati",
	comparing: "Verifica dei dati secondo le regole…",
	form: "Campi obbligatori e calcolo",
	baseline: {
		incomplete: "Incompleto",
		pass: "Superato",
		fail: "Non superato",
	},
	rules: "Confronto basato su regole",
	outcome: {
		clarification: "Chiarimento possibile",
		match: "Valore totale corrispondente",
		manual_review: "Verifica manuale",
	},
	reason: {
		unit_or_total:
			"«Wert» corrisponde al prezzo unitario. Non è chiaro se l’importo si riferisca a un quaderno o a tutti i quaderni.",
		explicit_total:
			"Il valore indicato espressamente come totale corrisponde alla fattura. Nessuna domanda.",
		missing_allocation:
			"La fattura copre due pacchi. Senza distinta di imballaggio non si possono assegnare gli articoli ai pacchi.",
		unreadable_value:
			"L’importo dichiarato è coperto. Non è possibile dedurlo dalla fattura.",
		ambiguous_label_after_correction:
			"L’importo corrisponde alla somma, ma «Wert» non indica esplicitamente il valore totale.",
		currency_mismatch:
			"Non tutti gli importi sono in CHF. Nessuna conversione.",
		inconsistent_invoice:
			"Il totale stampato non corrisponde alla quantità moltiplicata per il prezzo unitario.",
		unavailable: "Alcuni dati mancano, sono illeggibili o si contraddicono.",
		unconfirmed: "Confermate i campi ancora da verificare.",
		simulated_reading:
			"Correggete l’errore di lettura simulato consultando l’originale.",
		order_mismatch: "Non si possono collegare i documenti allo stesso ordine.",
		parcel_mismatch: "Non si possono collegare i documenti allo stesso pacco.",
		item_mismatch: "La corrispondenza tra gli articoli non è certa.",
		quantity_mismatch: "Le quantità non coincidono.",
		nonzero_shipping:
			"Il confronto richiede spese di spedizione esplicitamente pari a zero su entrambi i documenti.",
		value_mismatch:
			"La differenza non si spiega con il prezzo unitario e il totale.",
	},
	printedTotal: "Totale stampato",
	ruleSources: "Dati del confronto",
	simulated: "Simulazione",
	replay:
		"La lettura errata e la proposta precedente sono simulate. Correggete l’importo su D1. Una copia arriverà in ritardo.",
	replayQuestion:
		"L’importo di {amount} si riferisce a un quaderno o a tutti i quaderni insieme?",
	discarded: "Copia tardiva scartata. La proposta precedente resta non valida.",
	template: "Modello fisso per il confronto",
	templateText: "{amount} è il prezzo unitario o il totale?",
	reword: "Riformula la domanda",
	save: "Applica la modifica",
	cancel: "Annulla",
	reopen: "Verifica di nuovo",
	loading: "Caricamento degli esempi…",
	errors: {
		cases: "Impossibile caricare gli esempi.",
		image: "L’originale non è disponibile.",
		analyse:
			"Impossibile leggere i campi. Gli originali sono ancora disponibili.",
		review: "Il confronto non è disponibile. Le letture sono state conservate.",
		stale:
			"I dati originali sono cambiati. Estraete e verificate di nuovo i campi.",
		correction:
			"Controllate le correzioni. Indicate la valuta, una quantità intera e la dicitura come stampata.",
	},
	draftErrors: {
		timeout: "La risposta ha richiesto troppo tempo.",
		refused: "Il modello non ha formulato una domanda.",
		invalid:
			"La risposta non ha superato il controllo della lingua o delle fonti.",
		unavailable:
			"Proposta non disponibile. Verificate i documenti manualmente.",
	},
};
