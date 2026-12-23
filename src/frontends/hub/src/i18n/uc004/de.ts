import type { WorkspaceMessages } from "./messages";

export const uc004: WorkspaceMessages = {
	title: "Wertangabe prüfen",
	role: "Fachperson für die Importverzollung",
	local: "Die Rückfrage wird nicht versendet.",
	caseLabel: "Beispielfall",
	cases: {
		caseA: "Wert ohne Zusatz",
		caseB: "Gesamtwert",
		caseC: "Zwei Pakete",
		caseD: "Verdeckter Betrag",
		caseE: "Lesefehler (Simulation)",
		caseF: "Zwei Währungen",
		caseG: "Rechnungssumme",
	},
	declaration: "Zolldeklaration",
	invoice: "Rechnung",
	enlarge: "Vergrössern",
	close: "Schliessen",
	readings: "Von der KI gelesen",
	confirmed: "Geprüft",
	original: "Ursprünglich gelesen",
	fields: {
		order: "Bestellung",
		parcel: "Paket",
		quantity: "Anzahl",
		item: "Artikel",
		valueLabel: "Bezeichnung",
		value: "Betrag",
		unitPrice: "Stückpreis",
		shipping: "Versand",
		total: "Gesamtbetrag",
	},
	unavailable: {
		missing: "Fehlt",
		unreadable: "Unleserlich",
		conflict: "Widersprüchlich",
	},
	overview: "Ein Heft oder das ganze Paket?",
	instruction:
		"Lesen Sie die Angaben mit Azure AI aus. Prüfen Sie die markierten Stellen anschliessend an den Originalen.",
	analyse: "Felder auslesen",
	analysing: "Azure AI liest die Dokumente …",
	check: "Felder prüfen",
	confirm:
		"Wählen Sie ein Feld, um die Stelle zu sehen. Korrigieren Sie Lesefehler und bestätigen Sie jedes lesbare Feld. Prüfen Sie die Bestellnummern auch bei Übereinstimmung.",
	compare: "Angaben vergleichen",
	comparing: "Die Regeln prüfen die Angaben …",
	form: "Pflichtfelder und Rechenprüfung",
	baseline: {
		incomplete: "Unvollständig",
		pass: "Bestanden",
		fail: "Nicht bestanden",
	},
	rules: "Regelvergleich",
	outcome: {
		clarification: "Rückfrage möglich",
		match: "Gesamtwert stimmt überein",
		manual_review: "Manuell prüfen",
	},
	reason: {
		unit_or_total:
			"«Wert» entspricht dem Stückpreis. Ob der Betrag für ein Heft oder für alle gilt, bleibt offen.",
		explicit_total:
			"Der ausdrücklich angegebene Gesamtwert stimmt mit der Rechnung überein. Keine Rückfrage.",
		missing_allocation:
			"Die Rechnung gilt für zwei Pakete. Ohne Packliste fehlt die Zuordnung der Artikel.",
		unreadable_value:
			"Der deklarierte Betrag ist verdeckt. Er lässt sich nicht aus der Rechnung ableiten.",
		ambiguous_label_after_correction:
			"Der Betrag stimmt mit der Summe überein. «Wert» bezeichnet aber nicht ausdrücklich den Gesamtwert.",
		currency_mismatch:
			"Die Währungen sind nicht durchgehend CHF. Keine Umrechnung.",
		inconsistent_invoice:
			"Die gedruckte Summe weicht von Anzahl × Stückpreis ab.",
		unavailable: "Belege fehlen, sind unleserlich oder widersprüchlich.",
		unconfirmed: "Bestätigen Sie die noch offenen Felder.",
		simulated_reading:
			"Korrigieren Sie den simulierten Lesefehler anhand des Originals.",
		order_mismatch:
			"Die Dokumente lassen sich nicht derselben Bestellung zuordnen.",
		parcel_mismatch:
			"Die Dokumente lassen sich nicht demselben Paket zuordnen.",
		item_mismatch: "Die Artikel lassen sich nicht eindeutig zuordnen.",
		quantity_mismatch: "Die Stückzahlen stimmen nicht überein.",
		nonzero_shipping:
			"Dieser Vergleich setzt auf beiden Seiten ausdrücklich kostenlose Lieferung voraus.",
		value_mismatch:
			"Der Unterschied lässt sich nicht durch Stückpreis und Gesamtbetrag erklären.",
	},
	printedTotal: "Gedruckte Summe",
	ruleSources: "Belege zum Vergleich",
	simulated: "Simulation",
	replay:
		"Der Betrag auf D1 wurde absichtlich falsch ausgelesen. Korrigieren Sie ihn am Original. Der frühere Entwurf trifft dann nochmals verspätet ein.",
	replayQuestion:
		"Gelten die {amount} für ein Heft oder für alle Hefte zusammen?",
	discarded: "Verspätete Kopie verworfen. Der alte Entwurf bleibt ungültig.",
	template: "Feste Vorlage zum Vergleich",
	templateText: "Sind {amount} der Stückpreis oder der Gesamtbetrag?",
	reword: "Rückfrage neu formulieren",
	save: "Änderung übernehmen",
	cancel: "Abbrechen",
	reopen: "Erneut prüfen",
	loading: "Beispielfälle werden geladen …",
	errors: {
		cases: "Die Fälle konnten nicht geladen werden.",
		image: "Das Original ist nicht verfügbar.",
		analyse:
			"Die Felder konnten nicht ausgelesen werden. Die Originale bleiben verfügbar.",
		review:
			"Der Vergleich ist nicht verfügbar. Ihre Lesungen bleiben erhalten.",
		stale:
			"Die Ausgangsdaten haben sich geändert. Lesen Sie die Dokumente erneut aus und prüfen Sie die Felder.",
		correction:
			"Prüfen Sie die Korrekturen. Geben Sie Beträge mit Währung, die Anzahl als ganze Zahl und die Bezeichnung wie gedruckt ein.",
	},
	draftErrors: {
		timeout: "Die Antwort hat zu lange gedauert.",
		refused: "Das Modell hat keine Rückfrage formuliert.",
		invalid: "Die Antwort hat die Sprach- oder Belegprüfung nicht bestanden.",
		unavailable:
			"Der Entwurf ist nicht verfügbar. Prüfen Sie die Belege manuell.",
	},
};
