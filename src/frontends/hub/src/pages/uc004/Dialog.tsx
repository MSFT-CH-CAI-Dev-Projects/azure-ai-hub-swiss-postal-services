import { type ReactNode, useEffect, useId, useRef } from "react";
import { useI18n } from "../../i18n/I18nProvider";

export function Dialog({
	title,
	onClose,
	children,
}: {
	title: string;
	onClose: () => void;
	children: ReactNode;
}) {
	const { t } = useI18n();
	const ref = useRef<HTMLDialogElement>(null);
	const id = useId();
	useEffect(() => {
		ref.current?.showModal();
	}, []);
	return (
		<dialog
			className="uc-dialog"
			ref={ref}
			aria-labelledby={id}
			onClose={onClose}
		>
			<header>
				<div>
					<h2 id={id}>{title}</h2>
					<p>
						{t.perspectives.service} · {t.uc004.role} · {t.notice.synthetic}
					</p>
				</div>
				<button
					type="button"
					className="button button--outline"
					onClick={() => ref.current?.close()}
				>
					{t.uc004.close}
				</button>
			</header>
			{children}
		</dialog>
	);
}
