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
      process.env.URBANTWINAI_BASE_URL || 'http://127.0.0.1:8081',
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

      assert.equal(new URL(page.url()).hash, `#${section}`);

      if (section === 'analytics') {
        const analytics = page.locator('#analytics');

        await analytics.locator('.analytics-metrics').waitFor({
          state: 'visible',
          timeout: 30000
        });

        const expectedMetrics = {
          'Mapped buildings': '2,789',
          'Height metadata coverage': '0.22%',
          'Default modelled height': '9 m',
          'OSM-tagged heights': '2'
        };

        const metrics = analytics.locator(
          '.analytics-metrics article'
        );

        assert.equal(await metrics.count(), 4);

        for (const [label, expected] of Object.entries(expectedMetrics)) {
          const metric = metrics.filter({
            has: page.locator('.metric-label').filter({
              hasText: label
            })
          });

          assert.equal(await metric.count(), 1);
          assert.equal(
            (await metric.locator('h2').innerText()).trim(),
            expected
          );

          console.log(`PASS: ${label} = ${expected}`);
        }

        const metadata = analytics.locator('.metadata-charts');

        await metadata.waitFor({ state: 'visible' });

        assert.match(
          await metadata.innerText(),
          /Height metadata distribution/
        );

        assert.match(
          await metadata.innerText(),
          /6 buildings with usable height-related\s+metadata/
        );

        assert.match(
          await metadata.innerText(),
          /Excludes default height estimates/
        );

        await metadata.locator('svg.recharts-surface').first().waitFor({
          state: 'visible',
          timeout: 30000
        });

        assert.match(await metadata.innerText(), /Floor-based estimate/);
        assert.match(await metadata.innerText(), /OSM height tag/);

        console.log('PASS: Height metadata chart and legend');

        const quality = analytics.locator('.quality-summary');

        assert.match(
          await quality.innerText(),
          /99\.78%\s+default height estimates/
        );

        assert.match(
          await quality.innerText(),
          /2,783\s+buildings use default height estimates/
        );

        assert.match(
          await quality.innerText(),
          /not independently verified measurements/
        );

        assert.match(
          await quality.innerText(),
          /The 3D city model is illustrative/
        );

        const expectedSources = {
          'estimated default': '2,783 (99.78%)',
          'OSM height tag': '2 (0.07%)',
          'estimated from OSM levels': '4 (0.14%)'
        };

        const rows = analytics.locator('.quality-row');

        assert.equal(await rows.count(), 3);

        for (const [source, expected] of Object.entries(expectedSources)) {
          const row = rows.filter({
            has: page.locator('span').filter({
              hasText: source
            })
          });

          assert.equal(await row.count(), 1);

          assert.equal(
            (await row.locator('strong').innerText()).trim(),
            expected
          );

          console.log(`PASS: ${source} = ${expected}`);
        }

        assert.match(
          await analytics.locator('.data-quality').innerText(),
          /Source: OpenStreetMap/
        );

        console.log('PASS: Dataset quality disclosures');
        console.log('PASS: Urban analytics regression assertions');
      }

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
