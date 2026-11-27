import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
const origin=process.env.APP_ORIGIN || 'http://127.0.0.1:7862';
const output=resolve('work/exploration/browser-'+(origin.startsWith('https:')?'https':'local'));
await mkdir(output,{recursive:true});
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--autoplay-policy=no-user-gesture-required']});
const ctx=await browser.newContext({viewport:{width:1280,height:1000},acceptDownloads:true,httpCredentials:origin.startsWith('https:')?{...JSON.parse(await readFile('work/media102/viewer.json','utf8')),origin}:undefined});
const page=await ctx.newPage();let requests=0;const errors=[];
page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(r.url().endsWith('/api/analyze'))requests++});
await page.goto(origin);await page.getByRole('heading',{name:'Recording analyzer'}).waitFor();
await page.locator('.coverage summary').click();await page.getByRole('searchbox').fill('Indian Peafowl');
await page.locator('.coverage-list').getByText('Indian Peafowl',{exact:true}).waitFor();
assert.match(await page.locator('.coverage-list').innerText(),/9791/);
const report={origin,taxonomy_search:true,cases:[],errors};
for(const [id,file] of [['external','work/exploration/audio/Turdus_merula_2.ogg'],['overlap','work/media102/overlapping-species.wav'],['silence','work/media102/silence.wav'],['mp3','work/media102/labeled.mp3']]){
 if(await page.getByRole('button',{name:'Remove recording'}).count())await page.getByRole('button',{name:'Remove recording'}).click();
 await page.getByRole('button',{name:'Broad exploration',exact:false}).click();
 await page.locator('input[type=file]').setInputFiles(resolve(file));
 const pending=page.waitForResponse(r=>r.url().endsWith('/api/analyze')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Analyze recording'}).click();const response=await pending;assert.equal(response.status(),200);
 const data=await response.json();await page.getByRole('heading',{name:'Recording results'}).waitFor();
 assert.ok(data.exploration);assert.equal(data.exploration.taxonomy.output_count,14795);
 assert.equal(await page.locator('img.spectrogram').evaluate(e=>e.complete&&e.naturalWidth>0),true);
 const count=requests;
 await page.getByRole('button',{name:'Specialized research',exact:false}).click();
 await page.getByRole('heading',{name:/threshold alerts/}).waitFor();
 await page.getByRole('button',{name:'Broad exploration',exact:false}).click();assert.equal(requests,count);
 await page.locator('.timeline button').first().click();
 await page.waitForFunction(()=>document.querySelector('audio').currentTime>0.1);await page.locator('audio').evaluate(e=>e.pause());
 if(id==='silence'){assert.equal(data.exploration.candidates.length,0);await page.getByRole('heading',{name:'No audible signal'}).waitFor()}
 if(id==='external'){
  const jp=page.waitForEvent('download');await page.getByRole('button',{name:'JSON',exact:true}).click();const j=await jp;await j.saveAs(resolve(output,'results.json'));
  const parsed=JSON.parse(await readFile(resolve(output,'results.json'),'utf8'));assert.equal(parsed.exploration.status,'exploratory_not_validated_alerts');
  const cp=page.waitForEvent('download');await page.getByRole('button',{name:'CSV',exact:true}).click();const c=await cp;await c.saveAs(resolve(output,'results.csv'));assert.match(await readFile(resolve(output,'results.csv'),'utf8'),/native_logit_uncalibrated/);
  await page.getByLabel('Optional country context').selectOption('FR');
  await page.getByText(/ranked candidates have recorded occurrences/).waitFor({timeout:65000});
  report.country_disclosure=await page.locator('.exploration .notice').last().innerText();
  await page.getByLabel('Optional country context').selectOption('');
  await page.locator('.exploration').screenshot({path:resolve(output,'broad-results.png')});
 }
 report.cases.push({id,windows:data.windows.length,native_top:data.exploration.candidates[0]?.scientific??null,threshold_alerts:data.species_present.length,mode_switch_reinference:false,playback:true,spectrogram:true});
}
await page.setViewportSize({width:390,height:844});
assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
await page.screenshot({path:resolve(output,'mobile.png'),fullPage:true});
assert.deepEqual(errors,[]);await writeFile(resolve(output,'checks.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({origin,cases:report.cases,errors}));await browser.close();
