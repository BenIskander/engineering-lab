# CodePact now keeps variants behind spaced Rust attributes

[Original source](https://github.com/codepacct/codepact-core/tree/cce64977557d117e7b394c189cb4afb55886fc22) · [Patch and regression test](spaced-attributes.patch) · [MIT license](LICENSE)

CodePact checks numeric error codes in Rust enums. An attribute such as `# [allow(dead_code)]` used to hide the next variant from the analyzer. When both variants had the same code, that omission hid the duplicate.

```rust
#[contracterror]
enum E {
    First = 42,
    # [allow(dead_code)]
    Second = 42,
}
```

The parser already allowed whitespace between the marker and opening bracket for enum attributes. The change applies the same rule to variant attributes. Existing comment cleanup replaces comments with spaces and preserves line breaks, so the same fix works across comments and newlines.

| Observation | Original | Patched |
| --- | --- | --- |
| Variants in the example | First | First and Second |
| Duplicate finding | None | `duplicate-discriminant` on line 5 |
| Parser tests | All 13 existing cases passed | All 14 cases passed |

The added test asserts names, values and line numbers for both a space and a multiline comment gap. Validation used Deno 2.9.9 with Node test compatibility and runtime permissions denied. A separate analyzer probe passed. Deno lint and Git whitespace checks passed. An independent AI reviewer found no blockers. The scope was the parser and this analyzer behavior. Full Node 20/22 CI and compilation of Rust fixtures were outside this check.

OpenAI Codex generated the [fix and regression test](https://github.com/HabibSheeblaawy/codepact-core/commit/d511bb9af3d44a8bf497769840c49da1b1385dc5) on 2026-12-15. The change is available on [the public fork](https://github.com/HabibSheeblaawy/codepact-core/tree/codex/2026-12-15-spaced-variant-attributes).
