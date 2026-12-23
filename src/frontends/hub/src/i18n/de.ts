import type { Messages } from "./messages";
import { uc004 } from "./uc004/de";

export const de: Messages = {
	meta: { title: "Azure AI Demo Hub für Schweizer Postdienste" },
	brand: { name: "Azure AI Demo Hub", tagline: "Schweizer Postdienste" },
	nav: {
		skip: "Zum Inhalt springen",
		home: "Zur Startseite",
		language: "Sprache",
		theme: "Darstellung",
		themeAzure: "Azure",
		themePostal: "Post",
	},
	notice: {
		synthetic: "Synthetische Demodaten",
		disclaimer:
			"Nur synthetische Daten. Nicht für den Produktivbetrieb oder betriebliche Entscheidungen.",
	},
	hero: {
		eyebrow: "Azure AI für Schweizer Postdienste",
		headlineLead: "KI schlägt vor.",
		headlineRest: "Menschen entscheiden.",
		lead: "Entdecken Sie, was aktuelle Azure-KI und maschinelles Lernen in glaubwürdigen Postprozessen leisten und wo ihre Grenzen liegen.",
		primary: "Demos ansehen",
		secondary: "So funktioniert eine Demo",
		imageAlt:
			"Illustration: Paketförderband, Lieferwagen auf einer Seestrasse und Bergbahn unter einem Alpengipfel.",
	},
	statement:
		"Jede Demo folgt einem Postprozess. Azure AI erstellt aus synthetischen Eingaben einen Vorschlag und zeigt dessen Quellen. Die zuständige Fachperson prüft, ändert oder lehnt ihn ab.",
	steps: {
		heading: "So funktioniert eine Demo",
		items: [
			{
				title: "Synthetischer Fall",
				text: "Ein fiktives Paket, Dokument oder Routenereignis startet den Ablauf.",
			},
			{
				title: "KI-Vorschlag",
				text: "Azure AI entwirft ein Ergebnis und verknüpft jede Feststellung mit ihrer Quelle.",
			},
			{
				title: "Prüfung durch eine Fachperson",
				text: "Sie übernimmt, ändert oder verwirft den Vorschlag. Nichts greift auf Live-Systeme zu.",
			},
		],
	},
	catalog: {
		eyebrow: "Demos",
		emptyLead: "Noch keine Demo freigegeben.",
		emptyRest: "Demos erscheinen hier, sobald sie gebaut und geprüft sind.",
		emptyText:
			"Eine spezifizierte Idee ist noch keine funktionierende Demo. Deshalb steht hier nichts, bis sie geprüft ist.",
		readyLead: "Prozess öffnen.",
		readyRest: "Prüfen Sie, was die KI vorschlägt.",
		loading: "Demos werden geladen",
		open: "Demo öffnen",
		perspectives: "Perspektiven",
		errorTitle: "Die Demo-Liste konnte nicht geladen werden.",
		errorText: "Prüfen Sie die Verbindung und versuchen Sie es erneut.",
		retry: "Erneut versuchen",
		signedOutTitle: "Ihre Sitzung ist abgelaufen.",
		signedOutText: "Melden Sie sich erneut an, um fortzufahren.",
		reload: "Neu laden",
	},
	perspectives: { operations: "Betrieb", service: "Kundenservice" },
	perspectiveControl: { switch: "Perspektive auswählen" },
	review: {
		heading: "KI-Entwurf",
		reviewer: "Prüfung durch",
		loading: "Entwurf wird geladen",
		error: "Entwurf nicht verfügbar",
		missing: "Kein Entwurf zum Prüfen",
		draft: "Zur Prüfung",
		sources: "Quellen",
		accept: "Übernehmen",
		edit: "Bearbeiten",
		reject: "Ablehnen",
		accepted: "Übernommen",
		edited: "Bearbeitet",
		rejected: "Abgelehnt",
	},
	footer: {
		independent:
			"Eine unabhängige Demonstration von Azure AI für Schweizer Postdienste. Kein offizieller Dienst.",
		signOut: "Abmelden",
	},
	uc004,
	demos: { "uc-004.title": uc004.title },
};
