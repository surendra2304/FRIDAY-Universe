import { strict as assert } from "node:assert";
import test from "node:test";
import { getThemeSnapshot, saveThemePref, setThemePref, subscribeTheme, type ThemeName } from "./theme.ts";

test("persisted theme writer ignores an unsupported value passed by an old client", () => {
  const writes: string[] = [];
  const storage = { getItem: () => "ultron", setItem: (_key: string, value: string) => { writes.push(value); } };
  saveThemePref(storage, "halo" as ThemeName);
  saveThemePref(storage, 123 as unknown as ThemeName);
  assert.deepEqual(writes, []);
  saveThemePref(storage, "ultron");
  assert.deepEqual(writes, ["ultron"]);
});

test("setter does not write or broadcast an unsupported theme", () => {
  const writes: string[] = [];
  let notifications = 0;
  const oldWindow = Object.getOwnPropertyDescriptor(globalThis, "window");
  Object.defineProperty(globalThis, "window", {
    configurable: true,
    value: {
      location: { search: "" },
      localStorage: { getItem: () => "ultron", setItem: (_key: string, value: string) => { writes.push(value); } },
    },
  });
  const unsubscribe = subscribeTheme(() => { notifications += 1; });
  try {
    setThemePref("halo" as ThemeName);
    assert.deepEqual(writes, []);
    assert.equal(notifications, 0);
    setThemePref("ultron");
    assert.deepEqual(writes, ["ultron"]);
    assert.equal(notifications, 1);
    assert.equal(getThemeSnapshot(), "ultron");
  } finally {
    unsubscribe();
    if (oldWindow) Object.defineProperty(globalThis, "window", oldWindow);
    else Reflect.deleteProperty(globalThis, "window");
  }
});
