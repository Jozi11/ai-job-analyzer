# Labeling guidelines

Rules used to label `jobs.json`. They apply to every entry equally.

## Splits
- `dev` (ids 01-10): used to build and debug the rule-based parser.
- `test` (ids 11-30): written and labeled before running the parser; Test labels were written before the parser was first run on them. The git history cannot show this, because the test ads were committed afterwards. Test labels are not changed based on parser output. Only pure format errors (e.g. a wrong type) may be fixed.
- Ids 11-20 (English) and 21-30 (German) are translations of each other, so the test set holds 10 distinct ads in two languages.

## Title
- First line of the ad, without gender suffixes such as `(m/w/d)`.

## Skills
- Every tool, technology or method named as a requirement or as a plus counts. Required and nice-to-have are not distinguished.
- Canonical English names, identical across ads (e.g. `Statistics`, `CI/CD`, `REST APIs`, `A/B Testing`).
- Related tools are separate skills (`Git` and `GitLab`).
- Degrees and general soft skills are not labeled.

## Experience years
- Whole number. `3+ years` -> 3, a range `3-5 years` -> lower bound 3.
- Ad explicitly says no experience is required -> `0`.
- Ad says nothing about experience -> `null`.

## Known ambiguities
- Skills that appear only as a team or field name: `de-06` counts "im Bereich ML" as `Machine Learning`, `en-14` does not count "data science team". The labels were left as written; the parser's `Data Science` hit in `en-14` is therefore counted as an error.