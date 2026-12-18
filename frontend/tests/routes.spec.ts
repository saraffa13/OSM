import { test, expect } from "@playwright/test";
test("Packaged map, API and interactive docs work without external requests", async ({ page, baseURL }) => {
  test.skip(!process.env.JAUNT_URL, "Requires the production build");
  await page.route("**/*", route =>
    new URL(route.request().url()).origin === baseURL ? route.continue() : route.abort()
  );
  await page.goto("/");
  await expect(page.getByText("34.24 m", { exact: true })).toBeVisible();
  await expect.poll(() => page.locator(".leaflet-image-layer").evaluate(
    el => (el as HTMLImageElement).naturalWidth
  )).toBeGreaterThan(0);
  await page.goto("/api/docs");
  await expect(page.locator(".swagger-ui")).toContainText("/api/route");
});
test("Compare the same GPS reading, reverse and exclude steps", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByText("34.24 m", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: /Standard 2D/ }).click();
  await expect(
    page.getByText("Continue along the High Line for 19 m."),
  ).toBeVisible();
  await page.getByRole("button", { name: /Elevation-aware/ }).click();
  await page.getByRole("button", { name: "Reverse route" }).click();
  await expect(page.getByText("Take the stairs down.")).toBeVisible();
  await page.getByText("Avoid stairs").click();
  await expect(page.getByText("Take the elevator.")).toBeVisible();
  await page.getByRole("button", { name: "Zoom in" }).click();
  await page.getByRole("button", { name: "Fit routes" }).click();
});
test("Test the presets and resolve ambiguity on mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const pick = page.locator("select").first();
  for (const [id, distance] of [
    ["1", "62.75 m"],
    ["2", "61.88 m"],
    ["3", "1821.64 m"],
  ]) {
    await pick.selectOption(id);
    await expect(page.locator(".cards button").last()).toContainText(distance);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
  }
  await pick.selectOption("4");
  await expect(page.getByRole("alert")).toContainText("Several surfaces");
  await page.locator("select").last().selectOption("street");
  await expect(page.getByText("Take the stairs up.")).toBeVisible();
  await expect(page.locator(".leaflet-image-layer")).toBeVisible();
});
