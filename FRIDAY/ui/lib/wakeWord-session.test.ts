import assert from "node:assert/strict";
import test from "node:test";
import { getWakeArmedSnapshot, setWakeArmedPref, subscribeWakeArmed } from "./wakeWord.ts";

type FixtureWindow = { localStorage: unknown };

function withinWindow(fixture: FixtureWindow, run: () => void): void {
  const prior = Object.getOwnPropertyDescriptor(globalThis, "window");
  Object.defineProperty(globalThis, "window", { configurable: true, value: fixture });
  try {
    run();
  } finally {
    if (prior) Object.defineProperty(globalThis, "window", prior);
    else Reflect.deleteProperty(globalThis, "window");
  }
}

test("disarm is visible to subscribers even with read-only storage", () => {
  withinWindow({ localStorage: {
    getItem: () => "on",
    setItem: () => { throw new Error("fixture quota exceeded"); },
  }}, () => {
    assert.equal(getWakeArmedSnapshot(), true);
    const snapshots: boolean[] = [];
    const unsubscribe = subscribeWakeArmed(() => snapshots.push(getWakeArmedSnapshot()));
    try {
      setWakeArmedPref(false);
      assert.equal(getWakeArmedSnapshot(), false);
      assert.deepEqual(snapshots, [false]);
      setWakeArmedPref(true);
      assert.equal(getWakeArmedSnapshot(), true);
      assert.deepEqual(snapshots, [false, true]);
    } finally {
      unsubscribe();
    }
  });
});

test("an inaccessible storage object does not undo a disarm in this page", () => {
  withinWindow({ get localStorage() { throw new Error("fixture storage denied"); }}, () => {
    setWakeArmedPref(false);
    assert.equal(getWakeArmedSnapshot(), false);
  });
  assert.equal(getWakeArmedSnapshot(), false);
});

test("new page reads persisted off and can still store a new selection normally", () => {
  let value = "off";
  withinWindow({ localStorage: { getItem: () => value, setItem: (_key: string, next: string) => { value = next; } }}, () => {
    assert.equal(getWakeArmedSnapshot(), false);
    setWakeArmedPref(true);
    assert.equal(value, "on");
    assert.equal(getWakeArmedSnapshot(), true);
  });
});
