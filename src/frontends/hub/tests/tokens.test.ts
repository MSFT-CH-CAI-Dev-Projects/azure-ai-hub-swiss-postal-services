import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const css = readFileSync("src/styles/tokens.css", "utf8");

function declarations(selector: string): Map<string, string> {
	const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
	const block = css.match(new RegExp(`${escaped}\\s*\\{([^}]*)\\}`))?.[1];
	if (!block) {
		throw new Error(`Missing token block for ${selector}`);
	}
	const entries = [...block.matchAll(/--([\w-]+):\s*([^;]+);/g)].map(
		(match) => {
			const name = match[1];
			const value = match[2];
			if (!name || !value) {
				throw new Error(`Invalid token declaration in ${selector}`);
			}
			return [name, value.trim()] as const;
		},
	);
	return new Map(entries);
}

function resolve(name: string, ...maps: Map<string, string>[]): string {
	for (const map of maps) {
		const value = map.get(name);
		if (value) {
			const alias = value.match(/^var\(--([\w-]+)\)$/);
			const target = alias?.[1];
			return target ? resolve(target, ...maps) : value;
		}
	}
	throw new Error(`Missing value for --${name}`);
}

function luminance(hex: string): number {
	const channels = hex
		.slice(1)
		.match(/.{2}/g)
		?.map((channel) => Number.parseInt(channel, 16) / 255);
	if (channels?.length !== 3) {
		throw new Error(`Expected a six-digit hex colour, got ${hex}`);
	}
	const linear = channels.map((channel) =>
		channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4,
	);
	const [red, green, blue] = linear;
	if (red === undefined || green === undefined || blue === undefined) {
		throw new Error(`Expected three colour channels, got ${hex}`);
	}
	return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

function contrast(foreground: string, background: string): number {
	const values = [luminance(foreground), luminance(background)].sort(
		(a, b) => b - a,
	);
	const [lighter, darker] = values;
	if (lighter === undefined || darker === undefined) {
		throw new Error("Expected two colours to calculate contrast");
	}
	return (lighter + 0.05) / (darker + 0.05);
}

describe("design token contrast", () => {
	const shared = declarations(":root");

	it.each([
		{ theme: "azure", selector: ':root[data-theme="azure"]' },
		{ theme: "postal", selector: ':root[data-theme="postal"]' },
	])(
		"meets WCAG AA text contrast in the $theme theme",
		({ theme, selector }) => {
			const themed = declarations(selector);
			const maps = [themed, shared];
			const surfaces = ["surface", "surface-soft", "surface-brand"];

			for (const foreground of [
				"ink",
				"ink-secondary",
				"ink-tertiary",
				"action-text",
			]) {
				for (const surface of surfaces) {
					const ratio = contrast(
						resolve(foreground, ...maps),
						resolve(surface, ...maps),
					);
					expect(
						ratio,
						`${theme}: --${foreground} on --${surface}`,
					).toBeGreaterThanOrEqual(4.5);
				}
			}

			expect(
				contrast(resolve("action-ink", ...maps), resolve("action", ...maps)),
				`${theme}: --action-ink on --action`,
			).toBeGreaterThanOrEqual(4.5);
			expect(
				contrast(
					resolve("ink-inverse", ...maps),
					resolve("surface-inverse", ...maps),
				),
				`${theme}: --ink-inverse on --surface-inverse`,
			).toBeGreaterThanOrEqual(4.5);
			for (const surface of surfaces) {
				expect(
					contrast(resolve("focus", ...maps), resolve(surface, ...maps)),
					`${theme}: --focus on --${surface}`,
				).toBeGreaterThanOrEqual(3);
			}
		},
	);

	it("meets AA contrast for the perspective labels", () => {
		for (const [accent, tint] of [
			["persp-a", "persp-a-tint"],
			["persp-b", "persp-b-tint"],
		] as const) {
			expect(
				contrast(resolve(accent, shared), resolve(tint, shared)),
				`--${accent} on --${tint}`,
			).toBeGreaterThanOrEqual(4.5);
		}
	});

	it.each([
		{ theme: "azure", selector: ':root[data-theme="azure"]' },
		{ theme: "postal", selector: ':root[data-theme="postal"]' },
	])(
		"meets AA contrast on selected perspective controls in $theme",
		({ selector }) => {
			const themed = declarations(selector);
			for (const accent of ["persp-a", "persp-b"]) {
				expect(
					contrast(
						resolve("ink-inverse", themed, shared),
						resolve(accent, shared),
					),
					`--ink-inverse on --${accent}`,
				).toBeGreaterThanOrEqual(4.5);
			}
		},
	);
});
