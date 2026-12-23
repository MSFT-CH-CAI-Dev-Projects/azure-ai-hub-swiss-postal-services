# Shared review example

[`review.json`](review.json) is a hand-written component fixture, not a released demo. The case code, transfer time and invoice total are invented. The four translations describe the same inputs; no records, model responses or production documents were used.

| Perspective | Proposed check | Evidence |
| --- | --- | --- |
| `operations` | A parcel planner reviews the planned transfer. | The transfer time, stored in UTC and displayed in Swiss time. |
| `service` | A clearance specialist reviews the invoice total. | The amount in CHF. In the missing-evidence variant there is no invoice amount, finding or action to accept. |

The [review component tests](../../../src/frontends/hub/tests/review.test.tsx) import this file directly. They simulate a review in memory. The application and release image do not load the fixture, and there is no preview route.
