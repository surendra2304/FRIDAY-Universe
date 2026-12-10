/* Theme selection for the FRIDAY stage — TASK-WEB-003 (2026-11-17),
 * amended 2026-11-17 (Halo removal): ULTRON is the only theme.
 *
 * One theme ships in this app:
 *   "ultron" — the command-dashboard theme the owner picked on
 *              2026-11-17 (components/ultron/UltronStage.tsx). DEFAULT
 *              and sole theme.
 *
 * The previous theme, "halo", was removed from the app the same day
 * on the owner's clarification: "keep aside" meant the Halo website
 * stored aside in workspace storage
 * (~/workspace/design-candidates/halo-website-aside/), not kept
 * selectable in the live site. A "halo" value arriving via a link
 * or a persisted preference no longer resolves — it falls through
 * to the default like any other unrecognised value.
 *
 * Pure and import-free, in the style of lib/wakeWord.ts: the resolver
 * is testable with plain Node (lib/theme.test.ts) and nothing touches
 * the DOM except through the storage/window guards noted per function.
 *
 * Resolution order (first hit wins):
 *   1. the ?theme= query parameter (a link can carry the choice)
 *   2. the persisted preference (localStorage "friday.theme")
 *   3. the default, "ultron"
 * An unrecognised value never resolves — it falls through to the next
 * source, so a typo'd link still lands on the default theme. */

export type ThemeName = "ultron";

export const THEMES: readonly ThemeName[] = ["ultron"];

export const DEFAULT_THEME: ThemeName = "ultron";

export const THEME_STORAGE_KEY = "friday.theme";

/** The value as a ThemeName, or null when it names no shipped theme. */
export function parseTheme(value?: string | null): ThemeName | null {
  if (typeof value !== "string" || !value) return null;
  const v = value.trim().toLowerCase();
  return (THEMES as readonly string[]).includes(v) ? (v as ThemeName) : null;
}

/** Resolve the active theme from the two explicit sources. */
export function resolveTheme(queryValue?: string | null, storedValue?: string | null): ThemeName {
  return parseTheme(queryValue) ?? parseTheme(storedValue) ?? DEFAULT_THEME;
}

/* — The persisted preference ————————————————————————————————————————
   Read through useSyncExternalStore in components/ThemeRoot.tsx:
   getThemeSnapshot is the snapshot, subscribeTheme the subscription,
   and setThemePref the only writer (it persists, then notifies). */

export interface ThemeStorageLike {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
}

export function loadThemePref(storage: ThemeStorageLike): ThemeName | null {
  try {
    return parseTheme(storage.getItem(THEME_STORAGE_KEY));
  } catch {
    return null;
  }
}

export function saveThemePref(storage: ThemeStorageLike, theme: ThemeName): void {
  const supported = parseTheme(theme);
  if (!supported) return;
  try {
    storage.setItem(THEME_STORAGE_KEY, supported);
  } catch {
    /* private mode / storage disabled — the preference simply won't persist */
  }
}

let themeListeners: Array<() => void> = [];

export function subscribeTheme(callback: () => void): () => void {
  themeListeners = [...themeListeners, callback];
  return () => {
    themeListeners = themeListeners.filter((l) => l !== callback);
  };
}

export function getThemeSnapshot(): ThemeName {
  if (typeof window === "undefined") return DEFAULT_THEME;
  const query = new URLSearchParams(window.location.search).get("theme");
  return resolveTheme(query, loadThemePref(window.localStorage));
}

export function setThemePref(theme: ThemeName): void {
  const supported = parseTheme(theme);
  if (!supported) return;
  if (typeof window !== "undefined") saveThemePref(window.localStorage, supported);
  for (const listener of themeListeners) listener();
}
