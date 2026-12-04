# Execution plan protocol

Developer execution plans here are separate from the product's Launch Planner records. Before substantial implementation, create `docs/plans/active/<task-name>.md`; use [the bootstrap plan](completed/repository-context-bootstrap.md) as a worked example, keeping all section headings below. Small low-impact edits can document reasoning/checks in their handoff without a new plan.

Required frontmatter: status (active/completed), owner (unknown if unassigned), created and last_updated (YYYY-MM-DD), related_areas (repository-relative path list).

Required level-two sections: Objective; Background; Current Behaviour; Desired Behaviour; Scope; Out of Scope; Relevant Context; Constraints; Assumptions; Open Questions; Proposed Approach; Milestones; Progress Log; Decisions; Files Changed; Validation; Discoveries; Risks; Remaining Work; Completion Criteria; Final Outcome.

Keep progress/findings/validation current during work. Separate observations, assumptions and proposed decisions. Record commands actually executed and limitations. For each material decision record choice, reason, alternatives and consequences. Do not mark completion based only on files written.

When observable completion criteria pass, record the final outcome and limits, check milestones, set status: completed and move the plan to completed/. Fix incoming links and update [active work](active/README.md). Any truly unfinished context task stays active with the next concrete action. Backlog ideas do not become active plans without a selected objective.

An ADR belongs under docs/architecture/decisions when a meaningful architectural choice has evidence. Use Status, Date, Context, Decision, Rationale, Alternatives Considered, Consequences and Related Areas; explicitly mark unknown original rationale. This bootstrap makes no retrospective accepted architecture decisions.
