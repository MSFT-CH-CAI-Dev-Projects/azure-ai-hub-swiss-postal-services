import { useI18n } from "../i18n/I18nProvider";
import { LANGUAGE_NAMES, LANGUAGES } from "../i18n/languages";
import { THEMES, type Theme, useTheme } from "../theme/ThemeProvider";

export function LanguageSwitcher() {
	const { language, setLanguage, t } = useI18n();
	return (
		<fieldset className="segmented">
			<legend className="visually-hidden">{t.nav.language}</legend>
			{LANGUAGES.map((code) => (
				<button
					key={code}
					type="button"
					lang={code}
					aria-pressed={code === language}
					onClick={() => setLanguage(code)}
				>
					{code.toUpperCase()}{" "}
					<span className="visually-hidden">{LANGUAGE_NAMES[code]}</span>
				</button>
			))}
		</fieldset>
	);
}

export function ThemeSwitch() {
	const { theme, setTheme } = useTheme();
	const { t } = useI18n();
	const labels: Record<Theme, string> = {
		azure: t.nav.themeAzure,
		postal: t.nav.themePostal,
	};
	return (
		<fieldset className="segmented">
			<legend className="visually-hidden">{t.nav.theme}</legend>
			{THEMES.map((name) => (
				<button
					key={name}
					type="button"
					aria-pressed={name === theme}
					onClick={() => setTheme(name)}
				>
					{labels[name]}
				</button>
			))}
		</fieldset>
	);
}
