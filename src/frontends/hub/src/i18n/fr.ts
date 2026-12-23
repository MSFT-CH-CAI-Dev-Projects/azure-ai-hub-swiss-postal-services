import type { Messages } from "./messages";
import { uc004 } from "./uc004/fr";

export const fr: Messages = {
	meta: { title: "Azure AI Demo Hub pour les services postaux suisses" },
	brand: { name: "Azure AI Demo Hub", tagline: "Services postaux suisses" },
	nav: {
		skip: "Aller au contenu",
		home: "Retour à l’accueil",
		language: "Langue",
		theme: "Présentation",
		themeAzure: "Azure",
		themePostal: "Poste",
	},
	notice: {
		synthetic: "Données de démonstration synthétiques",
		disclaimer:
			"Données synthétiques uniquement. Ne convient ni à la production ni aux décisions opérationnelles.",
	},
	hero: {
		eyebrow: "Azure AI pour les services postaux suisses",
		headlineLead: "L’IA propose.",
		headlineRest: "Les personnes décident.",
		lead: "Découvrez ce que l’IA et l’apprentissage automatique d’Azure peuvent apporter à des processus postaux réalistes, et où se situent leurs limites.",
		primary: "Voir les démos",
		secondary: "Comment fonctionne une démo",
		imageAlt:
			"Illustration : convoyeur à colis, camionnette de livraison sur une route au bord d’un lac et train de montagne sous un sommet alpin.",
	},
	statement:
		"Chaque démo suit un processus postal. Azure AI rédige une proposition à partir de données synthétiques et en montre les sources. La personne spécialisée responsable la vérifie, la modifie ou la rejette.",
	steps: {
		heading: "Comment fonctionne une démo",
		items: [
			{
				title: "Cas synthétique",
				text: "Un colis, un document ou un événement d’acheminement fictif lance le processus.",
			},
			{
				title: "Proposition de l’IA",
				text: "Azure AI rédige un résultat et relie chaque constat à sa source.",
			},
			{
				title: "Contrôle par une personne spécialisée",
				text: "Elle accepte, modifie ou rejette la proposition. Rien n’agit sur des systèmes réels.",
			},
		],
	},
	catalog: {
		eyebrow: "Démos",
		emptyLead: "Aucune démo n’est encore publiée.",
		emptyRest: "Les démos apparaissent ici une fois développées et vérifiées.",
		emptyText:
			"Une idée spécifiée n’est pas encore une démo fonctionnelle : rien n’est affiché tant qu’elle n’a pas été vérifiée.",
		readyLead: "Ouvrir un processus.",
		readyRest: "Vérifiez ce que propose l’IA.",
		loading: "Chargement des démos",
		open: "Ouvrir la démo",
		perspectives: "Perspectives",
		errorTitle: "La liste des démos n’a pas pu être chargée.",
		errorText: "Vérifiez la connexion et réessayez.",
		retry: "Réessayer",
		signedOutTitle: "Votre session a expiré.",
		signedOutText: "Reconnectez-vous pour continuer.",
		reload: "Recharger",
	},
	perspectives: {
		operations: "Exploitation",
		service: "Service à la clientèle",
	},
	perspectiveControl: { switch: "Choisir la perspective" },
	review: {
		heading: "Proposition de l’IA",
		reviewer: "Vérification par",
		loading: "Chargement de la proposition",
		error: "Proposition indisponible",
		missing: "Aucune proposition à vérifier",
		draft: "À vérifier",
		sources: "Sources",
		accept: "Accepter",
		edit: "Modifier",
		reject: "Rejeter",
		accepted: "Acceptée",
		edited: "Modifiée",
		rejected: "Rejetée",
	},
	footer: {
		independent:
			"Démonstration indépendante d’Azure AI pour les services postaux suisses. Pas un service officiel.",
		signOut: "Se déconnecter",
	},
	uc004,
	demos: { "uc-004.title": uc004.title },
};
