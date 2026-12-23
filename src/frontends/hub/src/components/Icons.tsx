import type { SVGProps } from "react";

function Icon(props: SVGProps<SVGSVGElement>) {
	return (
		<svg
			viewBox="0 0 16 16"
			fill="none"
			stroke="currentColor"
			strokeWidth="1.5"
			strokeLinecap="round"
			strokeLinejoin="round"
			aria-hidden="true"
			focusable="false"
			{...props}
		/>
	);
}

export function InfoIcon() {
	return (
		<Icon>
			<circle cx="8" cy="8" r="6.25" />
			<path d="M8 7.25v3.5" />
			<circle cx="8" cy="5" r="0.4" fill="currentColor" />
		</Icon>
	);
}

// Operations: connected stops on a parcel route.
export function OperationsIcon() {
	return (
		<Icon>
			<circle cx="3.5" cy="12" r="1.75" />
			<circle cx="8" cy="4" r="1.75" />
			<circle cx="12.5" cy="12" r="1.75" />
			<path d="M4.6 10.6 6.9 5.5M9.1 5.5l2.3 5.1" />
		</Icon>
	);
}

// Service: a document with a checked line.
export function ServiceIcon() {
	return (
		<Icon>
			<path d="M3.5 1.75h6l3 3v9.5h-9z" />
			<path d="M9.5 1.75v3h3" />
			<path d="m5.75 9.25 1.5 1.5 3-3" />
		</Icon>
	);
}

export function ChevronIcon() {
	return (
		<Icon width="16" height="16">
			<path d="m6 3.5 4.5 4.5L6 12.5" />
		</Icon>
	);
}

export function BrandMark() {
	return (
		<svg
			viewBox="0 0 28 28"
			aria-hidden="true"
			focusable="false"
			className="brand__mark"
		>
			<rect width="28" height="28" rx="8" fill="var(--signature)" />
			<path
				d="M6.5 19.5c4 0 4-9 8-9s3.5 6 7 6"
				fill="none"
				stroke="#fff"
				strokeWidth="2"
				strokeLinecap="round"
				strokeDasharray="0.1 4.2"
			/>
			<circle cx="21.5" cy="16.5" r="2.5" fill="#fff" />
		</svg>
	);
}
