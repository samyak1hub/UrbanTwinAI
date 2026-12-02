const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch({
    headless: true
  });

  try {
    const page = await browser.newPage({
      viewport: {
        width: 1440,
        height: 900
      }
    });

    const scripts = new Set();
    const errors = [];
    const failedRequests = [];
    const apiErrors = [];

    page.on('request', request => {
      if (request.resourceType() === 'script') {
        scripts.add(request.url());
      }
    });

    page.on('pageerror', error => {
      errors.push(error.message);
    });

    page.on('requestfailed', request => {
      failedRequests.push({
        url: request.url(),
        error: request.failure()?.errorText
      });
    });

    page.on('response', response => {
      if (
        response.url().includes('/api/') &&
        response.status() >= 400
      ) {
        apiErrors.push({
          url: response.url(),
          status: response.status()
        });
      }
    });

    const response = await page.goto(
      'http://127.0.0.1:8081',
      { waitUntil: 'domcontentloaded' }
    );

    assert.equal(response.status(), 200);

    await page.locator('#overview').waitFor({
      state: 'visible',
      timeout: 30000
    });

    await page.waitForTimeout(3000);

    console.log("PASS: Dashboard loaded");
    console.log("Page title:", await page.title());

    const initialScripts = [...scripts];

    console.log("\n===== INITIAL SCRIPTS =====");
    console.log(initialScripts.join('\n'));

    console.log(
      "Initial Recharts loaded:",
      initialScripts.some(url => url.includes('BarChart-'))
    );

    console.log(
      "Initial MapLibre loaded:",
      initialScripts.some(url => url.includes('maplibre-gl-'))
    );

    await page.screenshot({
      path: '01-dashboard.png'
    });

    for (const section of [
      'analytics',
      'traffic',
      'mobility'
    ]) {
      console.log(`\n===== TESTING ${section} =====`);

      await page.locator(
        `a[href="#${section}"]`
      ).first().click();

      await page.locator(`#${section}`).waitFor({
        state: 'visible',
        timeout: 30000
      });

      await page.waitForTimeout(4000);

      console.log("Navigation target:", new URL(page.url()).hash);

      console.log(
        "Section content:",
        (await page.locator(`#${section}`).innerText())
          .slice(0, 350)
      );

      await page.screenshot({
        path: `02-${section}.png`
      });
    }

    await page.locator(
      '.predictive-traffic'
    ).waitFor({
      state: 'visible',
      timeout: 30000
    });

    console.log("\nPASS: AI forecasting section mounted");

    console.log("\n===== ALL LOADED SCRIPTS =====");
    console.log([...scripts].join('\n'));

    console.log("\n===== JAVASCRIPT ERRORS =====");
    console.log(JSON.stringify(errors, null, 2));

    console.log("\n===== API ERRORS =====");
    console.log(JSON.stringify(apiErrors, null, 2));

    console.log("\n===== FAILED NETWORK REQUESTS =====");
    console.log(JSON.stringify(failedRequests, null, 2));

    assert.equal(errors.length, 0);
    assert.equal(apiErrors.length, 0);

    console.log("\nPASS: Browser smoke test completed");

  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exit(1);
});
