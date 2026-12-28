// S-DSP-12 for SL-17 (test plan 5.16): the energy on both ride screens and
// on the Summary.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { cleanup, render, screen as dom } from "@testing-library/svelte";
import { afterEach, describe, expect, it } from "vitest";
import App from "./App.svelte";
import type { CommandName, View } from "./types/protocol";

const GOLDEN = join(process.cwd(), "..", "testdata", "display");

function golden(name: string): View {
  return JSON.parse(readFileSync(join(GOLDEN, `${name}.view.json`), "utf-8")) as View;
}

function fakeLink(view: View): { view: View; plan: null; live: boolean; receivedAt: number;
  send: (name: CommandName, args?: Record<string, unknown>) => void } {
  return { view, plan: null, live: true, receivedAt: performance.now(), send: () => undefined };
}

function timesRow(): string {
  const row = document.querySelector(".times");
  expect(row).not.toBeNull();
  return row?.textContent ?? "";
}

afterEach(cleanup);

describe("S-DSP-12 energy", () => {
  it("shows the kcal so far between the ride time and the time to go", () => {
    render(App, { props: { link: fakeLink(golden("ride_erg")) } });
    expect(timesRow()).toMatch(/ridden\s*15\s*kcal\s*.*to go/);
  });

  it("shows the kcal on the resistance screen too", () => {
    render(App, { props: { link: fakeLink(golden("ride_resistance_block")) } });
    expect(timesRow()).toMatch(/\d+\s*kcal/);
  });

  it("shows the energy on the Summary next to the work", () => {
    render(App, { props: { link: fakeLink(golden("summary")) } });
    const cell = dom.getByText("Energy").parentElement;
    expect(cell?.textContent).toContain("257 kcal");
  });
});
