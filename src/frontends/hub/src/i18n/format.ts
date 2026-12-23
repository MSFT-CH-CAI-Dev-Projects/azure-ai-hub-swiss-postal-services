import { type Language, LOCALES } from "./languages";

const ZONE = "Europe/Zurich";

export interface Formatters {
	/** dd.mm.yyyy in Swiss time, in every language. */
	date(value: Date | string | number): string;
	/** 24-hour hh:mm in Swiss time, in every language. */
	time(value: Date | string | number): string;
	dateTime(value: Date | string | number): string;
	number(value: number, options?: Intl.NumberFormatOptions): string;
	/** Amount in Swiss francs with the grouping of the selected language. */
	chf(value: number): string;
	percent(value: number): string;
}

const parts = new Intl.DateTimeFormat("en-GB", {
	timeZone: ZONE,
	day: "2-digit",
	month: "2-digit",
	year: "numeric",
	hour: "2-digit",
	minute: "2-digit",
	hourCycle: "h23",
});

function pick(value: Date | string | number) {
	const found = Object.fromEntries(
		parts.formatToParts(new Date(value)).map((part) => [part.type, part.value]),
	);
	return {
		date: `${found.day}.${found.month}.${found.year}`,
		time: `${found.hour}:${found.minute}`,
	};
}

export function createFormatters(language: Language): Formatters {
	const locale = LOCALES[language];
	return {
		date: (value) => pick(value).date,
		time: (value) => pick(value).time,
		dateTime: (value) => {
			const { date, time } = pick(value);
			return `${date} ${time}`;
		},
		number: (value, options) =>
			new Intl.NumberFormat(locale, options).format(value),
		chf: (value) =>
			new Intl.NumberFormat(locale, {
				style: "currency",
				currency: "CHF",
			}).format(value),
		percent: (value) =>
			new Intl.NumberFormat(locale, { style: "percent" }).format(value),
	};
}
