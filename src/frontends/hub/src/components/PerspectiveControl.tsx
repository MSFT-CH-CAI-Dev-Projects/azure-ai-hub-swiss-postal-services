import { Perspective } from "../catalog";
import { useI18n } from "../i18n/I18nProvider";
import { OperationsIcon, ServiceIcon } from "./Icons";

function PerspectiveIcon({ perspective }: { perspective: Perspective }) {
	return perspective === Perspective.operations ? (
		<OperationsIcon />
	) : (
		<ServiceIcon />
	);
}

export type PerspectiveSelection = { value: Perspective } & (
	| { perspectives: readonly [Perspective]; onChange?: never }
	| {
			perspectives: readonly Perspective[];
			onChange: (perspective: Perspective) => void;
	  }
);

export function PerspectiveControl({
	perspectives,
	value,
	onChange,
}: PerspectiveSelection) {
	const { t } = useI18n();

	if (perspectives.length === 0 || !perspectives.includes(value)) {
		throw new Error(
			"PerspectiveControl needs a selected available perspective",
		);
	}

	if (perspectives.length === 1) {
		return (
			<div className="perspective-indicator" data-perspective={value}>
				<PerspectiveIcon perspective={value} />
				<span>{t.perspectives[value]}</span>
			</div>
		);
	}

	return (
		<fieldset className="perspective-switch" data-perspective={value}>
			<legend className="visually-hidden">{t.perspectiveControl.switch}</legend>
			{perspectives.map((perspective) => (
				<button
					key={perspective}
					type="button"
					aria-pressed={perspective === value}
					onClick={() => onChange?.(perspective)}
				>
					<PerspectiveIcon perspective={perspective} />
					<span>{t.perspectives[perspective]}</span>
				</button>
			))}
		</fieldset>
	);
}
