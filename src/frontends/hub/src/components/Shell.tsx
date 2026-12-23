import { type ReactNode, useEffect, useRef, useState } from "react";
import { useI18n } from "../i18n/I18nProvider";
import { LanguageSwitcher, ThemeSwitch } from "./Controls";
import { BrandMark, InfoIcon } from "./Icons";
import {
	PerspectiveControl,
	type PerspectiveSelection,
} from "./PerspectiveControl";

interface HeaderProps {
	perspective?: PerspectiveSelection;
}

function Header({ perspective }: HeaderProps) {
	const { t } = useI18n();
	const [scrolled, setScrolled] = useState(false);

	useEffect(() => {
		const update = () => setScrolled(window.scrollY > 8);
		update();
		window.addEventListener("scroll", update, { passive: true });
		return () => window.removeEventListener("scroll", update);
	}, []);

	return (
		<header
			className="site-header"
			data-scrolled={scrolled}
			data-perspective={perspective?.value}
		>
			<div className="site-header__bar">
				<a
					className="brand"
					href="/"
					aria-label={`${t.brand.name} ${t.brand.tagline} ${t.nav.home}`}
				>
					<BrandMark />
					<span className="brand__text">
						<span className="brand__name">{t.brand.name}</span>{" "}
						<span className="brand__tagline">{t.brand.tagline}</span>
					</span>
				</a>
				<p className="notice">
					<InfoIcon />
					{t.notice.synthetic}
				</p>
				{perspective && <PerspectiveControl {...perspective} />}
				<div className="site-header__controls">
					<LanguageSwitcher />
					<ThemeSwitch />
				</div>
			</div>
		</header>
	);
}

function Footer({ onSignOut }: { onSignOut?: () => void }) {
	const { t } = useI18n();
	return (
		<footer className="site-footer on-inverse">
			<div className="container site-footer__inner">
				<div className="site-footer__text">
					<p>{t.notice.disclaimer}</p>
					<p>{t.footer.independent}</p>
				</div>
				<form
					method="post"
					action="/auth/logout"
					onSubmit={onSignOut}
					hidden={!onSignOut}
				>
					<button type="submit" className="button button--inverse">
						{t.footer.signOut}
					</button>
				</form>
			</div>
		</footer>
	);
}

function SignInPrompt() {
	const { t } = useI18n();
	const home = useRef<HTMLAnchorElement>(null);
	useEffect(() => home.current?.focus(), []);

	return (
		<div className="container">
			<h1 className="hero__title">{t.catalog.signedOutText}</h1>
			<div className="hero__actions">
				<a ref={home} className="button button--primary" href="/">
					{t.nav.home}
				</a>
			</div>
		</div>
	);
}

export function Shell({
	children,
	perspective,
}: HeaderProps & { children: ReactNode }) {
	const { t } = useI18n();
	const [closed, setClosed] = useState(false);

	return (
		<>
			<a className="skip-link" href="#main">
				{t.nav.skip}
			</a>
			<Header perspective={closed ? undefined : perspective} />
			<main id="main" className={closed ? "hero sign-in-prompt" : undefined}>
				{closed ? <SignInPrompt /> : children}
			</main>
			{/* Keep the native form connected for the hosted redirect. Local logout returns 204. */}
			<Footer onSignOut={closed ? undefined : () => setClosed(true)} />
		</>
	);
}
