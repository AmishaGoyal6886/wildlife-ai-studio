import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
const root=resolve('work/stress-final');const manifest=JSON.parse(await readFile(resolve(root,'protocol.json'),'utf8'));const origin=(await readFile('work/media102/endpoint.txt','utf8')).trim();
const output=resolve('outputs/WildlifeAI_V3/product/evaluation/final-stress-v1.2');for(const d of ['screenshots','predictions','exports'])await mkdir(resolve(output,d),{recursive:true});
const policy=await readFile('outputs/WildlifeAI_V3/product/backend/unified_policy.json');assert.equal(createHash('sha256').update(policy).digest('hex'),manifest.policy_sha256);
await writeFile(resolve(output,'protocol.json'),JSON.stringify(manifest,null,2));
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--autoplay-policy=no-user-gesture-required']});
const ctx=await browser.newContext({viewport:{width:1280,height:1000},acceptDownloads:true,httpCredentials:{...JSON.parse(await readFile('work/media102/viewer.json','utf8')),origin}});
let page=await ctx.newPage(), requests=0,lastStart=0;const pageErrors=[];
function hooks(p){p.on('pageerror',e=>pageErrors.push(e.message));p.on('request',r=>{if(new URL(r.url()).pathname==='/api/analyze')requests++})}hooks(page);
await page.goto(origin,{waitUntil:'domcontentloaded'});await page.getByRole('heading',{name:'Recording analyzer'}).waitFor();
const info=await page.evaluate(()=>fetch('/api/info').then(r=>r.json()));assert.equal(info.release,'1.2.0');
const report={origin,release:info.release,started:new Date().toISOString(),method:'Actual HTTPS browser file input and Analyze button; no direct inference HTTP client; no model tuning.',cases:[]};
for(const c of manifest.cases){
 const entry={id:c.id,filename:c.filename,exposure:c.exposure,category:c.category,expected_status:c.expected_status??200,checks:{},attempts:[]};const previousErrors=pageErrors.length;
 try{
  assert.equal(createHash('sha256').update(await readFile(c.file)).digest('hex'),c.sha256);
  if(await page.getByRole('button',{name:'Remove recording'}).count())await page.getByRole('button',{name:'Remove recording'}).click();
  assert.equal(await page.getByRole('button',{name:/Broad exploration|Specialized research/}).count(),0);assert.equal(await page.getByRole('button',{name:'Analyze recording'}).count(),1);entry.checks.automatic_only=true;
  await page.locator('input[type=file]').setInputFiles(c.file);
  if(c.expected_status===0){await page.getByRole('alert').waitFor();entry.status=0;entry.error_text=await page.getByRole('alert').innerText();entry.checks.correct_rejection=true;await page.screenshot({path:resolve(output,'screenshots',c.id+'.png'),fullPage:true});report.cases.push(entry);await writeFile(resolve(output,'browser-results.json'),JSON.stringify(report,null,2));continue}
  await new Promise(r=>setTimeout(r,Math.max(0,6100-(Date.now()-lastStart))));lastStart=Date.now();
  const before=requests;const pending=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/analyze'&&r.request().method()==='POST',{timeout:130000});const t=performance.now();await page.getByRole('button',{name:'Analyze recording'}).click();const response=await pending;
  entry.status=response.status();entry.attempts.push({status:entry.status});
  if(entry.status!==200){const detail=await response.json().catch(async()=>({detail:(await response.text()).slice(0,300)}));entry.error_text=detail.detail??JSON.stringify(detail);entry.analysis_seconds=(performance.now()-t)/1000;entry.checks.correct_rejection=entry.status===c.expected_status;await page.getByRole('alert').waitFor();await page.screenshot({path:resolve(output,'screenshots',c.id+'.png'),fullPage:true});if(!entry.checks.correct_rejection)entry.software_failure='Unexpected HTTP response';}
  else{
   const data=await response.json();entry.analysis_seconds=(performance.now()-t)/1000;delete data.playback_wav;await writeFile(resolve(output,'predictions',c.id+'.json'),JSON.stringify(data,null,2));
   await page.locator('.unified-overview').waitFor();const u=data.unified;assert.ok(u);assert.equal(requests,before+1);assert.equal(await page.locator('.advanced-analysis').getAttribute('open'),null);
   assert.equal(new Set(u.candidates.map(s=>s.scientific)).size,u.candidates.length);
   assert.deepEqual(u.historically_supported_alerts.map(s=>s.scientific).sort(),data.species_present.map(s=>s.scientific).sort());
   assert.equal(data.windows.length,Math.ceil(data.duration/5));assert.equal(u.windows.length,data.windows.length);
   for(let i=0;i<data.windows.length;i++){
    const w=data.windows[i];assert.equal(w.start,i*5);assert.ok(w.end>w.start&&w.end<=data.duration+1e-6);assert.equal(w.soundscape_scores.length,234);
    assert.deepEqual(u.windows[i].historically_supported_alerts.map(s=>s.scientific).sort(),w.detections.map(s=>s.scientific).sort());
   }
   entry.checks.fusion_structure=true;entry.checks.no_duplicate_taxa=true;entry.checks.historical_alert_parity=true;
   assert.equal(await page.locator('.timeline button').count(),data.windows.length);assert.equal(await page.locator('img.spectrogram').evaluate(e=>e.complete&&e.naturalWidth>0),true);entry.checks.spectrogram=true;
   await page.locator('.timeline button').first().click();await page.waitForFunction(()=>document.querySelector('audio').currentTime>.05);await page.locator('audio').evaluate(e=>e.pause());entry.checks.playback=true;
   const last=data.windows.length-1;await page.locator('.timeline button').nth(last).click();assert.equal(await page.locator('.timeline button').nth(last).getAttribute('aria-pressed'),'true');await page.locator('audio').evaluate(e=>e.pause());entry.checks.timeline=true;
   const count=requests;await page.locator('.advanced-analysis>summary').click();await page.getByRole('heading',{name:'Specialized recording rankings'}).waitFor();assert.equal(requests,count);await page.locator('.advanced-analysis>summary').click();entry.checks.advanced_no_reinference=true;
   if(Number(c.id)<=4||c.id==='20'){
    for(const type of ['JSON','CSV']){const d=page.waitForEvent('download');await page.getByRole('button',{name:type,exact:true}).click();await (await d).saveAs(resolve(output,'exports',c.id+'.'+type.toLowerCase()));}
    const downloaded=JSON.parse(await readFile(resolve(output,'exports',c.id+'.json'),'utf8'));assert.deepEqual(downloaded.unified,data.unified);entry.checks.exports_match=true;
   }
   await page.locator('.unified-overview').screenshot({path:resolve(output,'screenshots',c.id+'.png')});
   if(Number(c.id)<=4)await page.screenshot({path:resolve(output,'screenshots',c.id+'-full.png'),fullPage:true});
   entry.duration=data.duration;entry.windows=data.windows.length;entry.primary=u.primary?.scientific??null;entry.alerts=u.historically_supported_alerts.map(s=>({species:s.scientific,review:s.review_required}));entry.decision_coverage=u.decision_coverage;
   entry.checks.one_analysis_request=true;
  }
 }catch(error){entry.software_failure=String(error?.stack??error).slice(0,1500);try{await page.screenshot({path:resolve(output,'screenshots',c.id+'-error.png'),fullPage:true})}catch{};try{await page.close();page=await ctx.newPage();hooks(page);await page.goto(origin);await page.getByRole('heading',{name:'Recording analyzer'}).waitFor()}catch{}}
 entry.page_errors=pageErrors.slice(previousErrors);if(entry.page_errors.length)entry.software_failure??='Browser runtime error';report.cases.push(entry);await writeFile(resolve(output,'browser-results.json'),JSON.stringify(report,null,2));
 if(Number(c.id)%5===0||entry.software_failure)console.log(JSON.stringify({tested:report.cases.length,total:manifest.cases.length,last:c.id,status:entry.status,software_failure:entry.software_failure??null}));
}
report.finished=new Date().toISOString();report.requests=requests;report.all_page_errors=pageErrors;
await page.setViewportSize({width:390,height:844});report.mobile_no_overflow=await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);await page.screenshot({path:resolve(output,'screenshots/mobile.png'),fullPage:true});await writeFile(resolve(output,'browser-results.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({complete:report.cases.length,software_failures:report.cases.filter(c=>c.software_failure).map(c=>c.id),mobile:report.mobile_no_overflow}));await browser.close();
