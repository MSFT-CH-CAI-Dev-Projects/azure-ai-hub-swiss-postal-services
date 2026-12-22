# What transfers from earlier demonstrators?

**English** · [Deutsch](reuse.de.md)

[Workshop 01](README.md) · Design review only. The comparison used project descriptions, selected implementation entry points and test names. It did not run prior deployments or establish permission to redistribute them. No customer code, names, assets, prompts, configuration or cases are needed.

| Pattern reviewed | Keep | Change or discard | Candidate and verdict |
| --- | --- | --- | --- |
| Disruption orchestration | An event timeline, human approval and visible handoffs between analysis and communication | Replace domain-specific dispatch and a cast of agents with one scenario controller, a constraint check and an editable briefing. Invalidate drafts when inputs change. | **#1 and #5: strongest narrative reuse.** The forecast and solver still need independent evaluation. |
| Telemetry investigation | Compare a selected run to a baseline, constrain analysis tools and attach measured values to a reviewable finding | Replace equipment models and visuals with aggregate sort events. Keep trusted measurements separate from model hypotheses. | **#7: strong technical fit, weaker need evidence.** Also use the baseline comparison in #1. |
| Multilingual support voice | Interruption, read-back, tool policy checks and structured handoff | One mock lookup only, no identity matching, production writes or retained calls. Avoid an avatar unless practice calls for it. | **#9: component, not a flagship.** Test whether it adds anything to #3. |
| Document discussion and review | Separate spoken answer from inspectable citations; reject stale edits and sources outside the retrieved set | Remove external document stores and saving. Use invented, versioned evidence and explicit approval. | **#2, #3 and #5: strong review pattern.** Document extraction and checking numeric fields are new work. |
| Adjacent industry hub template | Common catalog, decision and review conventions | An empty catalog provides no working scenario to port. | **Structure only.** |
| Public [healthcare workshop](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-hospitals-insurers/tree/main/workshops/2026-12-18-swiss-healthcare-ai-use-cases) and [catalog](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-hospitals-insurers/tree/main/use-cases) | Separate rough ideas from specs; compare evidence review, intake, capacity forecasts and role-play by workflow | Do not transfer sector rules, reviewer roles, priorities or assumptions about implementation maturity. | **#1–#3 and #10: structural analogies, not postal evidence.** |

**Keep the story short.** For operations, start with the late load, let a planner challenge an option, then reveal why it is no longer feasible. For document work, start with a contradiction and finish with a clean case where AI should ask nothing. In either story, show the baseline first, then the evidence behind the difference. A technical audience can inspect the same calculation or source without switching to a different demo.
