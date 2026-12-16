import test from "node:test";
import assert from "node:assert/strict";
import { parseContractErrors } from "./codepact-core/src/parse.js";
import { analyze } from "./codepact-core/src/analyze.js";

test("both codes reach the analyzer and the duplicate points to line 5", () => {
  const source = [
    "#[contracterror]",
    "enum E {",
    "  First = 42,",
    "  # [allow(dead_code)]",
    "  Second = 42,",
    "}",
  ].join("\n");
  const parsed = parseContractErrors(source);
  const findings = analyze(parsed).map(({ rule, line }) => [rule, line]);
  assert.deepEqual(findings, [["duplicate-discriminant", 5]]);
  assert.deepEqual(parsed[0].variants.map(({ name }) => name), [
    "First",
    "Second",
  ]);
});
