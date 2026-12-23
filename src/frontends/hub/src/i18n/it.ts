import type { Messages } from "./messages";
import { uc004 } from "./uc004/it";

export const it: Messages = {
	meta: { title: "Azure AI Demo Hub per i servizi postali svizzeri" },
	brand: { name: "Azure AI Demo Hub", tagline: "Servizi postali svizzeri" },
	nav: {
		skip: "Vai al contenuto",
		home: "Vai alla pagina iniziale",
		language: "Lingua",
		theme: "Presentazione",
		themeAzure: "Azure",
		themePostal: "Posta",
	},
	notice: {
		synthetic: "Dati dimostrativi sintetici",
		disclaimer:
			"Solo dati sintetici. Non per l’uso in produzione né per decisioni operative.",
	},
	hero: {
		eyebrow: "Azure AI per i servizi postali svizzeri",
		headlineLead: "L’IA propone.",
		headlineRest: "Le persone decidono.",
		lead: "Scoprite che cosa possono fare l’IA e il machine learning di Azure in processi postali credibili, e dove si fermano.",
		primary: "Vedi le demo",
		secondary: "Come funziona una demo",
		imageAlt:
			"Illustrazione: nastro trasportatore di pacchi, furgone di consegna su una strada lungo un lago e ferrovia di montagna sotto una cima alpina.",
	},
	statement:
		"Ogni demo segue un processo postale. Azure AI prepara una proposta da dati sintetici e ne mostra le fonti. Lo specialista responsabile la verifica, la modifica o la respinge.",
	steps: {
		heading: "Come funziona una demo",
		items: [
			{
				title: "Caso sintetico",
				text: "Un pacco, un documento o un evento di instradamento fittizio avvia il processo.",
			},
			{
				title: "Proposta dell’IA",
				text: "Azure AI prepara un risultato e collega ogni rilievo alla sua fonte.",
			},
			{
				title: "Verifica da parte di uno specialista",
				text: "Accetta, modifica o respinge la proposta. Nulla agisce su sistemi reali.",
			},
		],
	},
	catalog: {
		eyebrow: "Demo",
		emptyLead: "Nessuna demo è ancora pubblicata.",
		emptyRest: "Le demo compaiono qui dopo lo sviluppo e la verifica.",
		emptyText:
			"Un’idea specificata non è ancora una demo funzionante: non viene mostrato nulla finché non è verificata.",
		readyLead: "Aprire un processo.",
		readyRest: "Verificate che cosa propone l’IA.",
		loading: "Caricamento delle demo",
		open: "Aprire la demo",
		perspectives: "Prospettive",
		errorTitle: "Impossibile caricare l’elenco delle demo.",
		errorText: "Controllate la connessione e riprovate.",
		retry: "Riprova",
		signedOutTitle: "La sessione è scaduta.",
		signedOutText: "Accedete di nuovo per continuare.",
		reload: "Ricarica",
	},
	perspectives: { operations: "Esercizio", service: "Servizio clienti" },
	perspectiveControl: { switch: "Scegliere la prospettiva" },
	review: {
		heading: "Proposta dell’IA",
		reviewer: "Verifica da parte di",
		loading: "Caricamento della proposta",
		error: "Proposta non disponibile",
		missing: "Nessuna proposta da verificare",
		draft: "Da verificare",
		sources: "Fonti",
		accept: "Accetta",
		edit: "Modifica",
		reject: "Rifiuta",
		accepted: "Accettata",
		edited: "Modificata",
		rejected: "Rifiutata",
	},
	footer: {
		independent:
			"Dimostrazione indipendente di Azure AI per i servizi postali svizzeri. Non è un servizio ufficiale.",
		signOut: "Esci",
	},
	uc004,
	demos: { "uc-004.title": uc004.title },
};
