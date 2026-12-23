import React from "react";
import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { Grid, cash, Load, AppCtx } from "./components/ui";
import { can } from "./config";
describe("workspace", () => {
  it("respects INR grouping", () =>
    expect(cash("1000000")).toContain("10,00,000"));
  it("respects roles", () => {
    expect(can("Employee", "ledger")).toBe(false);
    expect(can("Accountant", "expenses", true)).toBe(true);
  });
  it("renders empty records", () => {
    render(<Grid rows={[]} />);
    expect(screen.getByText("No records yet")).toBeTruthy();
  });
  it("renders pending requests", () => {
    render(<Load state={{ isPending: true }}>{() => null}</Load>);
    expect(screen.getByLabelText("Loading")).toBeTruthy();
  });
  it("escapes records", () => {
    render(
      <AppCtx.Provider value={{}}>
        <Grid rows={[{ name: "<b>example</b>" }]} />
      </AppCtx.Provider>,
    );
    expect(screen.getByText("<b>example</b>")).toBeTruthy();
  });
});
import { pricing } from "./Records";
it("matches invoice rounding in minor units", () => {
  expect(
    pricing([{ product: { price: "100.00", tax: "10" }, qty: 2 }], "20", "12"),
  ).toEqual([20000n, 1800n, 21000n]);
});
