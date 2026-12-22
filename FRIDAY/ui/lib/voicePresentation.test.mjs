import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { test } from "node:test";
import ts from "typescript";

const require = createRequire(import.meta.url);
// Exercise the real components' returned JSX and onClick props without
// starting media, mounting WebGL or using a live device.
function load(relative, mocks = {}) {
  const text = readFileSync(new URL(relative, import.meta.url), "utf8");
  const { outputText } = ts.transpileModule(text, { compilerOptions: {
    module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.ReactJSX, esModuleInterop: true,
  }});
  const exports = {};
  new Function("require", "exports", outputText)((name) => name in mocks ? mocks[name] : require(name), exports);
  return exports;
}
const helper = load("./voicePresentation.ts");
const mocks = { "@/lib/voicePresentation": helper };
const { UltronOrb } = load("../components/ultron/UltronOrb.tsx", mocks);
const { Halo } = load("../components/stage/Halo.tsx", {
  ...mocks, react: { useState: (initial) => [initial, () => {}], useEffect: () => {} },
  "../reactbits/Orb": () => null,
});
for (const Component of [UltronOrb, Halo]) {
  test(Component.name + " text busy is not a voice call", () => {
    let calls = 0;
    const presentation = helper.voicePresentation("resting", true);
    const button = Component({ phase: presentation.visualPhase, voicePhase: "resting", onTap: () => calls++ });
    assert.equal(button.props["data-phase"], "thinking");
    assert.equal(button.props["aria-label"], "Start a voice call with FRIDAY");
    assert.equal(button.props.disabled, false);
    assert.equal(calls, 0);
    button.props.onClick();
    assert.equal(calls, 1);
  });
  test(Component.name + " active voice has no spurious start action", () => {
    for (const phase of ["opening", "listening", "thinking", "speaking"]) {
      const p = helper.voicePresentation(phase, true);
      const button = Component({ phase: p.visualPhase, voicePhase: phase, onTap: () => assert.fail("unexpected call") });
      assert.equal(button.props.disabled, true);
      assert.equal(button.props.onClick, undefined);
      assert.match(button.props["aria-label"], phase === "opening" ? /connecting/ : /in progress/);
      assert.equal(p.textPending, true);
    }
  });
  test(Component.name + " voice failure remains visible during text wait", () => {
    const p = helper.voicePresentation("down", true);
    const button = Component({ phase: p.visualPhase, voicePhase: "down", onTap: () => {} });
    assert.equal(button.props["data-phase"], "down");
    assert.equal(button.props.disabled, false);
    assert.match(button.props["aria-label"], /Start a voice call/);
  });
}
test("cancelled or settled text restores quiet presentation without ending voice", () => {
  assert.equal(helper.voicePresentation("resting", false).visualPhase, "resting");
  assert.equal(helper.voicePresentation("speaking", false).visualPhase, "speaking");
  assert.equal(helper.voicePresentation("speaking", false).callActive, true);
});
