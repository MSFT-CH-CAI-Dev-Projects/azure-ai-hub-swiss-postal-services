export const LANGUAGES = ["de", "fr", "it", "en"] as const;

export type Language = (typeof LANGUAGES)[number];

export const DEFAULT_LANGUAGE: Language = "de";

export const LANGUAGE_NAMES: Record<Language, string> = {
	de: "Deutsch",
	fr: "Français",
	it: "Italiano",
	en: "English",
};

export const LOCALES: Record<Language, string> = {
	de: "de-CH",
	fr: "fr-CH",
	it: "it-CH",
	en: "en-CH",
};

export function isLanguage(value: unknown): value is Language {
	return LANGUAGES.some((language) => language === value);
}
