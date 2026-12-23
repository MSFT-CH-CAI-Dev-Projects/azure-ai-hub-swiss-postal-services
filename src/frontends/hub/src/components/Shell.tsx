import { type ReactNode, useEffect, useState } from "react";
import { useI18n } from "../i18n/I18nProvider";
import { LanguageSwitcher, ThemeSwitch } from "./Controls";
import { BrandMark, InfoIcon } from "./Icons";

function Header() {
	const { t } = useI18n();
	const [scrolled, setScrolled] = useState(false);

	useEffect(() => {
		const update = () => setScrolled(window.scrollY > 8);
		update();
		window.addEventListener("scroll", update, { passive: true });
		return () => window.removeEventListener("scroll", update);
	}, []);

	return (
		<header className="site-header" data-scrolled={scrolled}>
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
				<div className="site-header__controls">
					<LanguageSwitcher />
					<ThemeSwitch />
				</div>
			</div>
		</header>
	);
}

function Footer() {
	const { t } = useI18n();
	return (
		<footer className="site-footer on-inverse">
			<div className="container site-footer__inner">
				<div className="site-footer__text">
					<p>{t.notice.disclaimer}</p>
					<p>{t.footer.independent}</p>
				</div>
				<form method="post" action="/auth/logout">
					<button type="submit" className="button button--inverse">
						{t.footer.signOut}
					</button>
				</form>
			</div>
		</footer>
	);
}

export function Shell({ children }: { children: ReactNode }) {
	const { t } = useI18n();
	return (
		<>
			<a className="skip-link" href="#main">
				{t.nav.skip}
			</a>
			<Header />
			<main id="main">{children}</main>
			<Footer />
		</>
	);
}
