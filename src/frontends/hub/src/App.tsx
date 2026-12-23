import { Perspective } from "./catalog";
import { Shell } from "./components/Shell";
import { I18nProvider } from "./i18n/I18nProvider";
import { Landing } from "./pages/Landing";
import { ImportReview } from "./pages/uc004/ImportReview";
import { ThemeProvider } from "./theme/ThemeProvider";

// Both providers sit above every page, so language and theme follow the presenter between demos.
export function App() {
	const review = window.location.pathname === "/demos/uc-004";
	return (
		<I18nProvider>
			<ThemeProvider>
				<Shell
					perspective={
						review
							? {
									value: Perspective.service,
									perspectives: [Perspective.service],
								}
							: undefined
					}
				>
					{review ? <ImportReview /> : <Landing />}
				</Shell>
			</ThemeProvider>
		</I18nProvider>
	);
}
