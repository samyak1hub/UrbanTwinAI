const { chromium } = require('playwright');
const assert = require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const base=process.env.URBANTWINAI_BASE_URL||'http://127.0.0.1:8081';
  const status=await page.request.get(base+'/api/v1/flood/status');
  assert.equal(status.status(),200);
  const metadata=await status.json();
  assert.equal(metadata.available,2810);
  assert.equal(metadata.real_world_validated,false);
  await page.goto(base);
  await page.locator('a[href="#flood"]').click();
  const panel=page.locator('section#flood').filter({has:page.getByRole('heading',{name:'Flood intelligence laboratory'})});
  await panel.waitFor({timeout:30000});
  await panel.locator('[aria-live="polite"]').filter({hasText:'Residual runoff: 60.00 mm'}).waitFor({timeout:30000});
  await panel.locator('.leaflet-container').waitFor();
  const response=page.waitForResponse(r=>r.url().includes('/api/v1/flood/scenario?intensity_mm_h=0&')&&r.status()===200);
  await panel.locator('input[type=range]').first().fill('0');
  const dry=await (await response).json();
  assert.equal(dry.roads.length,2811);
  assert.ok(dry.roads.every(r=>r.score===0||r.score===null));
  await panel.locator('[aria-live="polite"]').filter({hasText:'Residual runoff: 0.00 mm'}).waitFor();
  const toggle=panel.getByRole('checkbox',{name:'Show mapped waterways'});
  await toggle.uncheck();
  assert.equal(await toggle.isChecked(),false);
  await toggle.check();
  assert.equal(await toggle.isChecked(),true);
  assert.equal(errors.length,0,errors.join('\n'));
  await page.screenshot({path:'05-flood-dashboard.png'});
  console.log('PASS: production flood API, scenario controls, dry scores, map and waterway toggle');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
