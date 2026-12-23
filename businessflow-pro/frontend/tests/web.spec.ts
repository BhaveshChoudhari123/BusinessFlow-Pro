import { test, expect, Page } from "@playwright/test";
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
const access = () =>
  readFileSync(process.env.DEMO_PATH || "../backend/demo-access.txt", "utf8")
    .trim()
    .split("\n")
    .map((line) => line.trim().split(/\s+/));
async function login(page: Page, index = 0) {
  const [email, password] = access()[index];
  await page.goto("/");
  await page.locator("[name=email]").fill(email);
  await page.locator("[name=password]").fill(password);
  const start = Date.now();
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByText("Recent orders", { exact: true })).toBeVisible();
  console.log("Sign in through dashboard in ms", Date.now() - start);
}
test("registration and first sale from an empty workspace", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByText("Create account").click();
  await page.locator("[name=name]").fill("Browser test");
  await page.locator("[name=company]").fill("New workspace");
  await page.locator("[name=email]").fill(randomUUID() + "@example.org");
  await page.locator("[name=password]").fill(randomUUID());
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByText("Recent orders")).toBeVisible();
  const dialog = page.getByRole("dialog");
  const save = async () => {
    await dialog.getByRole("button", { name: "Save", exact: true }).click();
    await expect(dialog).toBeHidden();
  };
  await page.getByRole("link", { name: "Customers", exact: true }).click();
  await page.getByRole("button", { name: "New customer" }).click();
  await dialog.getByLabel("Name *", { exact: true }).fill("Sample Buyer");
  await save();
  await expect(page.getByText("Sample Buyer")).toBeVisible();
  await page.getByRole("link", { name: "Inventory", exact: true }).click();
  await page.getByText("New product").click();
  for (const [label, value] of [
    ["Name", "Desk lamp"],
    ["SKU", "D-1"],
    ["Category", "Lighting"],
    ["Selling price", "100"],
    ["Unit cost", "60"],
    ["Stock", "10"],
  ]) {
    await dialog.getByLabel(label + " *", { exact: true }).fill(value);
  }
  await save();
  await expect(page.getByText("Desk lamp")).toBeVisible();
  await page.getByRole("link", { name: "Orders", exact: true }).click();
  await page.getByText("New order").click();
  await dialog
    .locator("select")
    .first()
    .selectOption({ label: "Sample Buyer" });
  await dialog.locator(".item select").selectOption({ index: 1 });
  await save();
  await expect(page.getByText("Sample Buyer")).toBeVisible();
  for (const status of [
    "Confirmed",
    "Processing",
    "Packed",
    "Shipped",
    "Delivered",
  ]) {
    await page.locator("tbody tr").first().click();
    await dialog.getByText("Move to " + status).click();
    await dialog.getByRole("button", { name: "Confirm", exact: true }).click();
    await expect(
      page.locator("tbody").getByText(status, { exact: true }),
    ).toBeVisible();
  }
  await page.getByRole("link", { name: "Invoices" }).click();
  await page.getByRole("cell", { name: /^INV-/ }).first().click();
  await dialog.getByText("Record payment").click();
  await expect(dialog.getByLabel("Amount *", { exact: true })).toHaveValue(
    "100.00",
  );
  await dialog.getByLabel("Transaction reference *").fill("BROWSER");
  await save();
  await expect(
    page.locator("tbody").getByText("Paid", { exact: true }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Dashboard" }).click();
  await expect(page.locator(".stat").first()).toContainText("₹100");
  await page.reload();
  await expect(page.locator(".stat").first()).toContainText("₹100");
});
test("admin navigation, charts, search, pagination, theme and date controls", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (r) => {
    if (r.status() >= 400) errors.push(r.url() + " " + r.status());
  });
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await login(page);
  await expect(page.locator(".recharts-pie-sector").first()).toBeVisible();
  await page.getByTitle("Switch theme").click();
  await expect(page.locator("html")).toHaveClass(/dark/);
  await page.reload();
  await expect(page.locator("html")).toHaveClass(/dark/);
  await page.getByRole("button", { name: "Last 30 days" }).click();
  await page.getByRole("button", { name: "Last 7 days" }).click();
  await page.getByRole("button", { name: "Global search" }).click();
  await page.getByPlaceholder("Search pages and records").fill("Customers");
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "Customers" })
    .click();
  await page.getByRole("button", { name: "Next", exact: true }).click();
  await expect(page.getByText(/Page 2 of/)).toBeVisible();
  await page.getByPlaceholder("Search customers").fill("NEVER_EXISTS");
  await expect(page.getByText("No records yet")).toBeVisible();
  const links = await page.locator("nav a").allTextContents();
  for (const label of links) {
    await page.getByRole("link", { name: label, exact: true }).click();
    await page.waitForLoadState("networkidle");
    await expect(page.locator("main h1")).toBeVisible();
    await expect(page.getByText("Unable to show this view.")).toHaveCount(0);
  }
  expect(errors).toEqual([]);
});
test("employee mobile view blocks financial navigation", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page, 3);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.getByLabel("Open navigation").click();
  await expect(page.getByRole("link", { name: "Payments" })).toHaveCount(0);
  await page.getByRole("link", { name: "Tasks" }).click();
  await expect(page.getByText("Call customer about dispatch")).toBeVisible();
});
test("network failure provides retry", async ({ page }) => {
  await page.route("**/api/v1/auth/session", (r) => r.abort());
  await page.goto("/");
  await expect(page.getByText("Try again")).toBeVisible();
  await page.unroute("**/api/v1/auth/session");
  await page.getByText("Try again").click();
  await expect(page.getByText("Welcome back")).toBeVisible();
});

test("settlement import to investigation, private notes and recovery", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByText("Create account").click();
  await page.locator("[name=name]").fill("Review test");
  await page.locator("[name=company]").fill("Review workspace");
  await page.locator("[name=email]").fill(randomUUID() + "@example.org");
  await page.locator("[name=password]").fill(randomUUID());
  await page.getByRole("button", { name: "Create account" }).click();
  await page.getByRole("link", { name: "Import center" }).click();
  for (const [k, n] of [
    ["expected", "3"],
    ["bank", "2"],
  ]) {
    await page.getByLabel("File type").selectOption(k);
    await page
      .locator("input[type=file]")
      .setInputFiles("../sample_data/csv/example_" + k + ".csv");
    await page.getByText("Preview and validate").click();
    await expect(page.getByText(n + " valid · 0 failed")).toBeVisible();
    await page.getByText("Import valid rows").click();
    await expect(page.getByText(n + " imported · 0 failed")).toBeVisible();
  }
  await page
    .getByRole("link", { name: "Revenue leakage", exact: true })
    .click();
  await expect(page.locator(".stat, .cards").first()).toContainText("₹80,000");
  await page.getByText("DEMO-COD", { exact: true }).click();
  const d = page.getByRole("dialog");
  await d.getByLabel("New recovery").fill("10000");
  await d.getByLabel("Note", { exact: true }).fill("Test case evidence");
  await d.getByRole("button", { name: "Save" }).click();
  await expect(page.locator(".cards")).toContainText("₹70,000");
  await page.getByText("Case notes").click();
  await expect(d.getByText("Test case evidence")).toBeVisible();
});
