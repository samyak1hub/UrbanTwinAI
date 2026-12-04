const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ['--enable-unsafe-swiftshader']
  });

  try {
    for (const width of [1440, 1024, 768, 390, 320]) {
      const page = await browser.newPage({
        viewport: { width, height: 844 }
      });

      const errors = [];

      page.on('pageerror', error => {
        errors.push(error.message);
      });

      await page.goto(process.env.URBANTWINAI_BASE_URL || 'http://127.0.0.1:8081');

      await page.locator('#overview').waitFor({
        state: 'visible'
      });

      await page.waitForTimeout(2000);

      console.log(`\n===== VIEWPORT ${width}px =====`);

      for (const section of [
        'overview',
        'city-map',
        'analytics',
        'traffic',
        'mobility',
        'modules'
      ]) {
        await page.locator(`nav a[href="#${section}"]`).click();
        await page.locator(`#${section}`).waitFor({ state: 'visible' });
        assert.equal(new URL(page.url()).hash, `#${section}`);
        assert.equal(await page.locator('nav a[aria-current="page"]').getAttribute('href'), `#${section}`);

        await page.waitForTimeout(1500);

        const result = await page.evaluate(id => {
          const el = document.getElementById(id);
          const rect = el.getBoundingClientRect();

          return {
            viewport: window.innerWidth,
            documentWidth:
              document.documentElement.scrollWidth,
            sectionWidth: Math.round(rect.width),
            sectionRight: Math.round(rect.right),
            overflow:
              document.documentElement.scrollWidth >
              window.innerWidth + 1
          };
        }, section);

        console.log(section, JSON.stringify(result));

        assert.equal(
          result.overflow,
          false,
          `Horizontal overflow at ${width}px in ${section}`
        );
      }

      await page.locator('nav a[href="#overview"]').click();
      await page.locator('#overview').waitFor({ state: 'visible' });

      await page.waitForTimeout(1000);

      await page.screenshot({
        path: `responsive-${width}.png`
      });

      console.log("JavaScript errors:", errors);

      assert.equal(
        errors.length,
        0,
        `JavaScript errors at ${width}px`
      );

      await page.close();
    }

  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exit(1);
});
