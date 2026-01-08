import { test, expect } from "@playwright/test";

test("home page loads", async ({ page }) => {
  await page.goto("http://localhost:3000/");
  await expect(page.getByText("Latest")).toBeVisible();
});

test("search page loads", async ({ page }) => {
  await page.goto("http://localhost:3000/search");
  await expect(page.getByPlaceholder("Search for topics, people, or outlets")).toBeVisible();
});
