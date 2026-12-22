import { type Catalog, type Demo, Perspective } from "../src/catalog";

const demo = {
	id: "uc-901",
	titleKey: "uc-901.title",
	route: "/example",
	perspectives: [Perspective.service],
} satisfies Demo;

({ demos: [] }) satisfies Catalog;
({ demos: [demo] }) satisfies Catalog;

// @ts-expect-error The sign-in role is not a workflow perspective.
({ ...demo, perspectives: ["Presenter"] }) satisfies Demo;

// @ts-expect-error Public catalog entries must not contain identity fields.
({ ...demo, presenterId: "example" }) satisfies Demo;
