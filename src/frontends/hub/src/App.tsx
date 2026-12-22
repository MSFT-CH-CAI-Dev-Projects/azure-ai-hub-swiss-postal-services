import { Shell } from "./components/Shell";
import { I18nProvider } from "./i18n/I18nProvider";
import { Landing } from "./pages/Landing";
import { ThemeProvider } from "./theme/ThemeProvider";

// Both providers sit above every page, so language and theme follow the presenter between demos.
export function App() {
	return (
		<I18nProvider>
			<ThemeProvider>
				<Shell>
					<Landing />
				</Shell>
			</ThemeProvider>
		</I18nProvider>
	);
}
