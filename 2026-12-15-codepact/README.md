# When a space hides a duplicate error code

[Engineering Lab](../README.md) · Developer tools · JavaScript and Rust · December 15, 2026

**A clean check can be misleading if the parser skipped an input.** CodePact helps developers review numeric error codes in Rust contracts. In the example below, two errors have the same number. A team relying on the original check would see no warning.

```rust
#[contracterror]
enum E {
    First = 42,
    # [allow(dead_code)]
    Second = 42,
}
```

## Trace the missing warning

The parser extracts each variant's name, value and line number. The analyzer looks for duplicate values in that list. The enum parser already allowed whitespace between `#` and `[`, but the variant parser expected them to touch. The space on line 4 caused the parser to omit `Second` before the analyzer ran.

The [change and regression test](https://github.com/BenIskander/codepact-core/commit/d511bb9af3d44a8bf497769840c49da1b1385dc5) apply the same whitespace rule to variants. Comment removal already preserves line breaks. The test checks both a space and a multiline comment, including the reported source locations.

| Check | [Original source](https://github.com/codepacct/codepact-core/tree/cce64977557d117e7b394c189cb4afb55886fc22) | [Patched fork](https://github.com/BenIskander/codepact-core/tree/codex/2026-12-15-spaced-variant-attributes) |
| --- | --- | --- |
| Names reaching the analyzer | First | First and Second |
| Duplicate warning | None | `duplicate-discriminant` on line 5 |
| Parser suite | 13 of 13 passed | 14 of 14 passed |
| [End-to-end check](verify.test.mjs) | Failed, no warning | Passed, correct warning and line |

## Reproduce the comparison

Install Git and Deno. This check used Deno 2.9.9 with Node test compatibility. In a disposable environment without personal files or credentials, start in a copy of this folder containing `verify.test.mjs`. Use a new checkout. The source and test need no package installation.

```sh
git clone --no-checkout https://github.com/BenIskander/codepact-core.git codepact-core
git -C codepact-core switch --detach cce64977557d117e7b394c189cb4afb55886fc22
```

Inspect the test files and their static imports before execution. Disconnect the environment from the network. Run this command once at each revision.

```sh
deno test --no-prompt --no-config --no-lock --no-remote --no-npm --cached-only --deny-read --deny-write --deny-env --deny-net --deny-import --deny-sys --deny-run --deny-ffi codepact-core/test/parse.test.js verify.test.mjs
```

The first run should fail only the end-to-end check. Switch to the fix and repeat the test command. All 15 checks should pass.

```sh
git -C codepact-core switch --detach d511bb9af3d44a8bf497769840c49da1b1385dc5
```

## Scope and next step

The result covers extraction and duplicate detection for these fixtures. A full Node 20/22 CI run and Rust compilation remain unverified. The next useful test would feed the same definitions through the command-line reporting path and compare its displayed line numbers.

[CodePact](https://github.com/codepacct/codepact-core) is credited under its [MIT license](LICENSE). The [patch](spaced-attributes.patch), regression test, comparison and write-up were AI-generated. A separate AI review covered the parser fix. The change is published on Ben Iskander's fork. No upstream submission or adoption is claimed.
