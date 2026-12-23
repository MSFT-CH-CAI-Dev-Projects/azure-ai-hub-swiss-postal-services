import hero from "../assets/hero.jpg";
import { CatalogSection } from "../components/CatalogSection";
import { ChevronIcon } from "../components/Icons";
import { useI18n } from "../i18n/I18nProvider";

function Hero() {
	const { t } = useI18n();
	return (
		<section className="hero" aria-labelledby="hero-title">
			<div className="container">
				<p className="eyebrow rise">{t.hero.eyebrow}</p>
				<h1 id="hero-title" className="hero__title rise">
					{t.hero.headlineLead}{" "}
					<span className="two-tone__rest">{t.hero.headlineRest}</span>
				</h1>
				<p className="hero__lead rise rise--late">{t.hero.lead}</p>
				<div className="hero__actions rise rise--late">
					<a className="button button--primary" href="#demos">
						{t.hero.primary}
					</a>
					<a className="text-link" href="#how-it-works">
						{t.hero.secondary}
						<ChevronIcon />
					</a>
				</div>
				<figure className="hero__media rise rise--late">
					<img src={hero} width="1920" height="640" alt={t.hero.imageAlt} />
				</figure>
			</div>
		</section>
	);
}

function Statement() {
	const { t } = useI18n();
	return (
		<section className="section section--soft">
			<div className="container">
				<p className="statement">{t.statement}</p>
			</div>
		</section>
	);
}

function Steps() {
	const { t } = useI18n();
	return (
		<section
			id="how-it-works"
			className="section"
			aria-labelledby="steps-heading"
		>
			<div className="container">
				<h2 id="steps-heading" className="heading">
					{t.steps.heading}
				</h2>
				<ol className="steps">
					{t.steps.items.map((step, index) => (
						<li key={step.title} className="steps__item">
							<span className="steps__number" aria-hidden="true">
								{index + 1}
							</span>
							<h3 className="steps__title">{step.title}</h3>
							<p className="steps__text">{step.text}</p>
						</li>
					))}
				</ol>
			</div>
		</section>
	);
}

export function Landing() {
	return (
		<>
			<Hero />
			<Statement />
			<Steps />
			<CatalogSection />
		</>
	);
}
