# Engineering Lab

[Ben Iskander](https://github.com/BenIskander) · Construction technology, data quality and developer tools

A drawing can appear to be missing because a page has no readable label. A code checker can miss a duplicate because a parser skipped a line. In both cases, the useful question is **what evidence would change the decision?**

Each study here includes the inputs, the code, a check you can repeat and the limits of the result.

## Construction technology

### [Drawing Register Check](drawing-register/README.md)

A coordinator preparing a drawing issue can compare a register with a delivery inventory before requesting replacement sheets. The review connects each exception to its page and shows where the evidence is incomplete.

[Read the seven-page review](drawing-register/SAMPLE.md) · [Run the Python and SQLite prototype](drawing-register/check.py) · [Inspect nine tests](drawing-register/test_check.py)

The example uses synthetic data. One sheet matches, two pages claim the same sheet, and the reviewer has to identify page 7 before deciding whether A-103 is missing.

## Open-source research

### [A duplicate error code that disappeared during parsing](2026-12-15-codepact/README.md)

CodePact checks Rust error definitions. A space inside an attribute caused the checker to overlook one definition. A small parser change restores the duplicate warning and points to the second occurrence on line 5.

[Review the fork commit](https://github.com/BenIskander/codepact-core/commit/d511bb9af3d44a8bf497769840c49da1b1385dc5) · [Compare both revisions](2026-12-15-codepact/verify.test.mjs) · [Download the patch](2026-12-15-codepact/spaced-attributes.patch)

## Run a study

Choose the folder that matches your question. Each README lists its dependencies, commands, expected results, limitations and next test. There is no shared service to install. The drawing review runs locally with Python. The parser study uses Git and Deno with the source pinned to two revisions.

For short explanations of programming mistakes and how to test them, see [Fork Diary](https://github.com/BenIskander/fork-diary).

## Credits and use

The studies include AI-generated code, tests and documentation. Each identifies its source and validation scope. CodePact's [MIT notice](2026-12-15-codepact/LICENSE) accompanies its patch. No repository-wide license applies to the original material. [Open a project issue](https://github.com/BenIskander/engineering-lab/issues) to discuss use cases, reproduction results or collaboration. Keep client details and project files private.
