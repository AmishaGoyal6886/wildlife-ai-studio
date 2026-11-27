import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
const origin=process.env.APP_ORIGIN||'http://127.0.0.1:7862';const output=resolve('work/unified/browser-'+(origin.startsWith('https:')?'https':'local'));await mkdir(output,{recursive:true});
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--autoplay-policy=no-user-gesture-required']});
const context=await browser.newContext({viewport:{width:1280,height:1000},acceptDownloads:true,httpCredentials:origin.startsWith('https:')?{...JSON.parse(await readFile('work/media102/viewer.json','utf8')),origin}:undefined});
const page=await context.newPage();const errors=[];let analyses=0;page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(new URL(r.url()).pathname==='/api/analyze')analyses++});
await page.goto(origin);await page.getByRole('heading',{name:'Recording analyzer'}).waitFor();
assert.equal(await page.getByRole('button',{name:'Broad exploration',exact:false}).count(),0);assert.equal(await page.getByRole('button',{name:'Specialized research',exact:false}).count(),0);
const info=await page.evaluate(()=>fetch('/api/info').then(r=>r.json()));assert.equal(info.release,'1.2.0');
const report={origin,release:info.release,one_automatic_pipeline:true,cases:[],errors};
for(const [id,file,expected] of [['peafowl','work/unified/audio/Indian_Peafowl.ogg','Pavo cristatus'],['overlap','work/unified/audio/final-birds-overlap.wav','Turdus merula'],['speech','work/unified/audio/0_nicolas_0.wav',null],['silence','work/unified/audio/final-silence.wav',null],['mp3','work/unified/audio/XC1039628 - Scinax nasicus.mp3','Scinax nasicus'],['invalid','work/media102/invalid.wav',null]]){
 if(await page.getByRole('button',{name:'Remove recording'}).count())await page.getByRole('button',{name:'Remove recording'}).click();
 if(id==='peafowl'){await page.getByText('Optional recording context',{exact:true}).click();await page.getByLabel('Recording country (optional)').selectOption('IN')}
 else await page.getByLabel('Recording country (optional)').selectOption('');
 await page.locator('input[type=file]').setInputFiles(resolve(file));const pending=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/analyze'&&r.request().method()==='POST',{timeout:100000});await page.getByRole('button',{name:'Analyze recording'}).click();const response=await pending;
 if(id==='invalid'){assert.equal(response.status(),422);await page.getByRole('alert').waitFor();report.cases.push({id,status:422});continue}
 assert.equal(response.status(),200);const result=await response.json();const u=result.unified;assert.ok(u);assert.equal(u.primary?.scientific??null,expected);
 await page.locator('.unified-overview').waitFor();assert.equal(await page.locator('.advanced-analysis').getAttribute('open'),null);
 assert.equal(new Set(u.candidates.map(s=>s.scientific)).size,u.candidates.length);
 assert.equal(await page.locator('.timeline button').count(),result.windows.length);
 assert.equal(await page.locator('img.spectrogram').evaluate(e=>e.complete&&e.naturalWidth>0),true);
 await page.locator('.timeline button').first().click();await page.waitForFunction(()=>document.querySelector('audio').currentTime>.1);await page.locator('audio').evaluate(e=>e.pause());
 const count=analyses;await page.locator('.advanced-analysis>summary').click();await page.getByRole('heading',{name:'Specialized recording rankings'}).waitFor();assert.equal(analyses,count);await page.locator('.advanced-analysis>summary').click();
 if(id==='peafowl'){
  assert.equal(u.geography.country,'IN');await page.getByText('Country context: India',{exact:true}).waitFor();
  const d=page.waitForEvent('download');await page.getByRole('button',{name:'JSON',exact:true}).click();await (await d).saveAs(resolve(output,'result.json'));assert.ok(JSON.parse(await readFile(resolve(output,'result.json'),'utf8')).unified);
  const c=page.waitForEvent('download');await page.getByRole('button',{name:'CSV',exact:true}).click();await (await c).saveAs(resolve(output,'result.csv'));assert.match(await readFile(resolve(output,'result.csv'),'utf8'),/unified_primary/);
  await page.locator('.unified-overview').screenshot({path:resolve(output,'unified-peafowl.png')});
 }
 if(id==='overlap'){for(const species of ['Passer domesticus','Turdus merula'])assert.ok(u.candidates.slice(0,5).some(s=>s.scientific===species));await page.locator('.unified-overview').screenshot({path:resolve(output,'unified-overlap.png')})}
 report.cases.push({id,status:response.status(),primary:u.primary?.scientific??null,abstained:u.abstained,windows:result.windows.length,coverage:u.decision_coverage,playback:true,spectrogram:true,advanced_no_extra_inference:true});
}
await page.setViewportSize({width:390,height:844});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);await page.screenshot({path:resolve(output,'mobile.png'),fullPage:true});assert.deepEqual(errors,[]);await writeFile(resolve(output,'checks.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report));await browser.close();
