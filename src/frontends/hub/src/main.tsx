import "@fontsource/selawik/latin-400.css";
import "@fontsource/selawik/latin-600.css";
import "./styles/tokens.css";
import "./styles/base.css";
import "./styles/shell.css";
import "./styles/landing.css";
import "./styles/review.css";
import "./styles/uc004.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";

const root = document.getElementById("root");
if (!root) {
	throw new Error("Missing root element");
}

createRoot(root).render(
	<StrictMode>
		<App />
	</StrictMode>,
);
