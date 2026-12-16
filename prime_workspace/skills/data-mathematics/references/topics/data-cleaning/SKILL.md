# Data Cleaning and Preparation

Make every transformation explicit, reversible where practical and measurable.

## Workflow
1. Preserve the source file and record its provenance, checksum/size and import settings.
2. Profile schema, row counts, types, nulls, duplicates, invalid values, ranges and category cardinality.
3. Define business/domain rules before removing or changing records.
4. Normalize types, encodings, dates, time zones and units explicitly.
5. Investigate duplicates using key and context; do not assume identical rows are always redundant.
6. Handle missingness according to its mechanism and analysis goal; retain missingness indicators when useful.
7. Treat outliers as candidates for investigation, not automatic deletion.
8. Record each transformation and count affected rows; compare before/after distributions.
9. Validate constraints and reopen the cleaned output to verify schema, encoding and content.

## Rules
- Never overwrite raw data.
- Do not replace missing values with zero unless zero is semantically correct.
- Do not silently coerce invalid values or drop rows.
- Preserve meaningful rare categories and outliers.
- Make cleaning deterministic and repeatable.

## Quality gate
Raw source preserved; transformations logged; row changes explained; units/types consistent; output passes schema and constraint checks.
