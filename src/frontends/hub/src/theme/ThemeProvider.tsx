import {
	createContext,
	type ReactNode,
	useContext,
	useLayoutEffect,
	useMemo,
	useState,
} from "react";
import { readPreference, writePreference } from "../storage";

export const THEMES = ["azure", "postal"] as const;

export type Theme = (typeof THEMES)[number];

export const DEFAULT_THEME: Theme = "azure";

function isTheme(value: unknown): value is Theme {
	return THEMES.some((theme) => theme === value);
}

const STORAGE_KEY = "hub.theme";

interface ThemeValue {
	theme: Theme;
	setTheme: (theme: Theme) => void;
}

const ThemeContext = createContext<ThemeValue | undefined>(undefined);

// The theme only sets a data attribute. It never touches application state, so a switch cannot rerun AI or change access.
export function ThemeProvider({ children }: { children: ReactNode }) {
	const [theme, setThemeState] = useState<Theme>(
		() => readPreference(STORAGE_KEY, isTheme) ?? DEFAULT_THEME,
	);

	useLayoutEffect(() => {
		document.documentElement.dataset.theme = theme;
	}, [theme]);

	const value = useMemo<ThemeValue>(
		() => ({
			theme,
			setTheme: (next) => {
				writePreference(STORAGE_KEY, next);
				setThemeState(next);
			},
		}),
		[theme],
	);

	return (
		<ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
	);
}

export function useTheme(): ThemeValue {
	const value = useContext(ThemeContext);
	if (!value) {
		throw new Error("useTheme needs a ThemeProvider");
	}
	return value;
}
