const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const base=process.env.URBANTWINAI_BASE_URL||'http://127.0.0.1:8081';
  assert.equal((await page.request.get(base+'/api/v1/energy/status')).status(),200);
  let fail=false;
  await page.route('**/api/v1/energy/scenario?*',async route=>{
   if(fail)return route.fulfill({status:503,body:'unavailable'});
   const cap=Number(new URL(route.request().url()).searchParams.get('capacity_kwp'));
   const rows=Array.from({length:24},(_,h)=>({interval_end_utc:'2026-12-04T'+String(h).padStart(2,'0')+':00:00Z',generation_kwh:cap/2,demand_kwh:3,surplus_kwh:0,deficit_kwh:0,self_consumed_kwh:0}));
   await route.fulfill({json:{balance:{rows,totals:{generation_kwh:cap*12},complete:true},weather:{retrieved_utc:'2026-12-04T00:00:00Z',temperature_2m:Array(24).fill(26),shortwave_radiation:Array(24).fill(500)},disclaimer:'Hypothetical test scenario'}});
  });
  await page.goto(base);
  await page.locator('a[href="#energy"]').click();
  const panel=page.locator('section#energy').filter({has:page.getByRole('heading',{name:'Energy intelligence',exact:true})});
  await panel.getByText('60.00 kWh',{exact:true}).waitFor();
  await panel.getByLabel('Solar capacity (kWp)').fill('10');
  await panel.getByRole('button',{name:'Run scenario'}).click();
  await panel.getByText('120.00 kWh',{exact:true}).waitFor();
  assert.equal(await panel.locator('.energy-hour').count(),24);
  await panel.screenshot({path:'06-energy-dashboard.png'});
  fail=true;
  await panel.getByRole('button',{name:'Run scenario'}).click();
  await panel.getByRole('alert').waitFor();
  fail=false;
  await panel.getByRole('button',{name:'Run scenario'}).click();
  await panel.getByText('120.00 kWh',{exact:true}).waitFor();
  console.log('PASS: energy dashboard controls, mocked scenario, failure and retry');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
