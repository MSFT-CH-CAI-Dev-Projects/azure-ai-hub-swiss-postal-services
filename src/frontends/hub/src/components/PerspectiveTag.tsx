import { Perspective } from "../catalog";
import { useI18n } from "../i18n/I18nProvider";
import { OperationsIcon, ServiceIcon } from "./Icons";

// Label, icon and accent together, so perspective never depends on color alone.
export function PerspectiveTag({ perspective }: { perspective: Perspective }) {
	const { t } = useI18n();
	return (
		<span className="tag" data-perspective={perspective}>
			{perspective === Perspective.operations ? (
				<OperationsIcon />
			) : (
				<ServiceIcon />
			)}
			{t.perspectives[perspective]}
		</span>
	);
}
