import type { WorkspaceMessages } from "./messages";

export const uc004: WorkspaceMessages = {
	title: "Vérifier la valeur déclarée",
	role: "Spécialiste du dédouanement à l’importation",
	local: "La question ne sera pas envoyée.",
	caseLabel: "Exemple",
	cases: {
		caseA: "Valeur sans précision",
		caseB: "Valeur totale",
		caseC: "Deux colis",
		caseD: "Montant masqué",
		caseE: "Erreur de lecture (simulation)",
		caseF: "Deux devises",
		caseG: "Total de la facture",
	},
	declaration: "Déclaration en douane",
	invoice: "Facture",
	enlarge: "Agrandir",
	close: "Fermer",
	readings: "Lecture par l’IA",
	confirmed: "Vérifié",
	original: "Lecture initiale",
	fields: {
		order: "Commande",
		parcel: "Colis",
		quantity: "Quantité",
		item: "Article",
		valueLabel: "Libellé",
		value: "Montant",
		unitPrice: "Prix unitaire",
		shipping: "Port",
		total: "Montant total",
	},
	unavailable: {
		missing: "Manquant",
		unreadable: "Illisible",
		conflict: "Contradictoire",
	},
	overview: "Un cahier ou tout le colis ?",
	instruction:
		"Extrayez les champs avec Azure AI. Vérifiez ensuite les passages mis en évidence sur les originaux.",
	analyse: "Extraire les champs",
	analysing: "Azure AI lit les documents…",
	check: "Vérifier les champs",
	confirm:
		"Sélectionnez un champ pour le localiser. Corrigez les erreurs et confirmez chaque champ lisible. Vérifiez les deux numéros de commande, même s’ils sont identiques.",
	compare: "Comparer les données",
	comparing: "Vérification selon les règles…",
	form: "Champs requis et calcul",
	baseline: { incomplete: "Incomplet", pass: "Réussi", fail: "Échec" },
	rules: "Comparaison par règles",
	outcome: {
		clarification: "Demande de précision possible",
		match: "Valeur totale concordante",
		manual_review: "Vérification manuelle",
	},
	reason: {
		unit_or_total:
			"« Wert » correspond au prix unitaire. On ne sait pas si ce montant concerne un seul cahier ou tous les cahiers.",
		explicit_total:
			"La valeur indiquée explicitement comme totale correspond à la facture. Aucune question.",
		missing_allocation:
			"La facture couvre deux colis. Sans liste de colisage, on ne peut pas répartir les articles.",
		unreadable_value:
			"Le montant déclaré est masqué. On ne peut pas le déduire de la facture.",
		ambiguous_label_after_correction:
			"Le montant correspond à la somme, mais « Wert » ne désigne pas explicitement une valeur totale.",
		currency_mismatch:
			"Les montants ne sont pas tous en CHF. Aucune conversion.",
		inconsistent_invoice:
			"Le total imprimé diffère de la quantité multipliée par le prix unitaire.",
		unavailable: "Des éléments manquent, sont illisibles ou se contredisent.",
		unconfirmed: "Confirmez les champs encore en attente.",
		simulated_reading:
			"Corrigez l’erreur de lecture simulée à l’aide de l’original.",
		order_mismatch: "Impossible de relier les documents à la même commande.",
		parcel_mismatch: "Impossible de relier les documents au même colis.",
		item_mismatch: "La correspondance entre les articles n’est pas établie.",
		quantity_mismatch: "Les quantités diffèrent.",
		nonzero_shipping:
			"Cette comparaison exige un port explicitement nul sur les deux documents.",
		value_mismatch:
			"L’écart ne s’explique pas par la différence entre prix unitaire et total.",
	},
	printedTotal: "Total imprimé",
	ruleSources: "Justificatifs de la comparaison",
	simulated: "Simulation",
	replay:
		"La lecture erronée et la proposition antérieure sont simulées. Corrigez le montant sur D1. Une copie arrivera en retard.",
	replayQuestion:
		"Le montant de {amount} concerne-t-il un seul cahier ou tous les cahiers ?",
	discarded: "Copie tardive écartée. La proposition antérieure reste invalide.",
	template: "Modèle fixe pour comparaison",
	templateText: "Le montant de {amount} est-il le prix unitaire ou le total ?",
	reword: "Reformuler la question",
	save: "Appliquer la modification",
	cancel: "Annuler",
	reopen: "Vérifier à nouveau",
	loading: "Chargement des exemples…",
	errors: {
		cases: "Impossible de charger les exemples.",
		image: "L’original n’est pas disponible.",
		analyse:
			"Impossible de lire les champs. Les originaux restent disponibles.",
		review: "La comparaison est indisponible. Vos lectures sont conservées.",
		stale:
			"Les données sources ont changé. Relisez les documents et vérifiez les champs.",
		correction:
			"Vérifiez les corrections. Indiquez la devise, une quantité entière et le libellé tel qu’il est imprimé.",
	},
	draftErrors: {
		timeout: "Le délai de réponse est dépassé.",
		refused: "Le modèle n’a pas formulé de question.",
		invalid: "La réponse n’a pas passé le contrôle de langue ou des sources.",
		unavailable: "Proposition indisponible. Vérifiez les pièces manuellement.",
	},
};
