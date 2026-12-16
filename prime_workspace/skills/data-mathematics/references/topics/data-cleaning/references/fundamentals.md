# Data Cleaning Fundamentals

## Schema and profiling
Check column names, types, units, nullability, key uniqueness, category cardinality and schema drift. Compare actual schema with expected contract before transforming.

## Missingness
Distinguish MCAR, MAR and MNAR where possible. Missingness may itself carry information. Choose deletion, imputation or explicit missing category based on analysis purpose; record assumptions and add indicators when useful.

## Duplicates and keys
Define business keys and duplicate semantics. Exact row duplicates, repeated events and repeated entities are different cases. Never deduplicate solely because two rows look similar.

## Outliers and invalid values
Separate impossible/domain-invalid values from rare but valid observations. Investigate source, units, sensor saturation and data-entry errors before filtering or winsorizing.

## Transformations
Make parsing, timezone conversion, unit normalization, category mapping, joins and exclusions explicit. Record row counts before/after and validate join cardinality to avoid accidental row multiplication.

## Reproducibility
Keep raw input immutable; version transformation code and configuration. Validate output schema, constraints, row counts, distributions and encoding.
