import {
	createContext,
	type ReactNode,
	useContext,
	useEffect,
	useMemo,
	useState,
} from "react";
import { readPreference, writePreference } from "../storage";
import { de } from "./de";
import { en } from "./en";
import { createFormatters, type Formatters } from "./format";
import { fr } from "./fr";
import { it } from "./it";
import { DEFAULT_LANGUAGE, isLanguage, type Language } from "./languages";
import type { Messages } from "./messages";

export const MESSAGES: Record<Language, Messages> = { de, fr, it, en };

const STORAGE_KEY = "hub.language";

interface I18n {
	language: Language;
	setLanguage: (language: Language) => void;
	t: Messages;
	format: Formatters;
}

const I18nContext = createContext<I18n | undefined>(undefined);

export function I18nProvider({ children }: { children: ReactNode }) {
	const [language, setLanguageState] = useState<Language>(
		() => readPreference(STORAGE_KEY, isLanguage) ?? DEFAULT_LANGUAGE,
	);

	const value = useMemo<I18n>(
		() => ({
			language,
			setLanguage: (next) => {
				writePreference(STORAGE_KEY, next);
				setLanguageState(next);
			},
			t: MESSAGES[language],
			format: createFormatters(language),
		}),
		[language],
	);

	useEffect(() => {
		document.documentElement.lang = language === "en" ? "en" : `${language}-CH`;
		document.title = value.t.meta.title;
	}, [language, value.t]);

	return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18n {
	const value = useContext(I18nContext);
	if (!value) {
		throw new Error("useI18n needs an I18nProvider");
	}
	return value;
}
