---
name: ui-ux-design
description: Shape user journeys, information architecture, visual hierarchy, design systems and usability. Use for interface planning, redesigns and UX reviews.
---

# UI and UX Design

Own the decision about what users need to understand and do, and how the interface should guide them. This is design reasoning—not a license to redesign an existing product without regard for its users or constraints.

## Workflow
1. **Understand the task:** identify primary users, context, user goal, frequency, constraints and the most important action. Distinguish user needs from stakeholder assumptions.
2. **Map the journey:** describe entry point, user decisions, required information, actions, feedback and completion. Identify where users hesitate, fail or need recovery.
3. **Shape information architecture:** group content by user meaning, not internal team structure. Use labels users understand; keep navigation shallow enough for the task.
4. **Set hierarchy:** establish primary/secondary actions, visual grouping, typography roles, spacing rhythm, color meaning and content density. Make the next action obvious.
5. **Design states:** include empty, loading, error, success, disabled, selected, hover and keyboard-focus states where relevant. Define recovery, not just the happy path.
6. **Prototype and review:** evaluate task completion, clarity, consistency, accessibility and responsive behavior before adding decorative polish.

## Decision criteria
- Prefer recognition over recall; expose useful choices and context rather than making users remember hidden rules.
- Use progressive disclosure for complexity, but do not hide essential information or critical warnings.
- Use familiar patterns for common tasks; introduce novelty only when it improves comprehension.
- Make destructive or irreversible actions explicit and provide confirmation/recovery appropriate to their risk.
- Use color as one signal, never the only signal. Labels and status language must be clear.
- Treat mobile as a different layout and interaction context, not a shrunken desktop.

## UX review questions
- Can a first-time user identify the purpose and primary action quickly?
- Do labels match the user's language?
- Are navigation, hierarchy and page structure predictable?
- Does every control have a clear result and feedback?
- Can users recover from errors or mistaken actions?
- Are important states and edge cases represented?
- Does the design preserve content priority at narrow widths?

## Handoff
Provide a concise design specification: user goal, journey, information hierarchy, key components/states, responsive behavior and unresolved assumptions. Frontend Development implements it; Web Accessibility reviews inclusive operation. Do not prescribe a specific framework unless implementation constraints require it.

## Selective references
- `references/fundamentals.md` — deeper UX principles and design decisions.
