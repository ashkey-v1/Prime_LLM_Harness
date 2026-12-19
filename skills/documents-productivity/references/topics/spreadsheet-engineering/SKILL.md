# Spreadsheet Engineering

Make formulas inspectable, inputs distinguishable and critical outputs independently verifiable.

## Workflow
1. Inspect workbook sheets, dimensions, formulas, hidden rows/columns, named ranges, merged cells, external links and data validation.
2. Preserve the original workbook; create a working copy.
3. Separate raw inputs, transformations/calculations and outputs.
4. Use explicit units, consistent formula patterns, named ranges and validation rules where useful.
5. Check formulas for relative/absolute reference errors, range omissions, circular references and inconsistent fill.
6. Recalculate with a compatible spreadsheet engine where possible; cached values may be stale.
7. Independently recompute critical totals, ratios and sample formulas.
8. Inspect error cells, conditional formatting, charts, filters, print areas and page layout.
9. Reopen final workbook and verify formulas, values, sheet count, formatting and external references.

## Rules
- Never overwrite formulas accidentally.
- Do not trust cached formula results without recalculation/verification.
- Do not hide unexplained sheets, rows or columns.
- Preserve source data and document assumptions.

## Quality gate
Inputs/formulas distinct; key formulas checked; no broken references; critical outputs verified; workbook opens and renders correctly.
