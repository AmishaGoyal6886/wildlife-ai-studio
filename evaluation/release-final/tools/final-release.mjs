import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
const output=resolve('outputs/WildlifeAI_V3/product/evaluation/release-final');
await mkdir(resolve(output,'screenshots'),{recursive:true});await mkdir(resolve(output,'exports'),{recursive:true});
const origin=(await readFile('work/media102/endpoint.txt','utf8')).trim();
const b=await chromium.launch({channel:'msedge',headless:true,args:['--autoplay-policy=no-user-gesture-required']});
const report={origin,scope:'Final software/format/demo smoke checks; no training, tuning or repeat of the 43-case accuracy evaluation',formats:[],demos:[],errors:[]};
try { report.formats=JSON.parse(await readFile(resolve(output,'browser-formats.json'),'utf8')); } catch {}
const local=await b.newContext({viewport:{width:1280,height:900},acceptDownloads:true});const p=await local.newPage();p.on('pageerror',e=>report.errors.push(e.message));
async function analyze(page,label,save=false){
 const pending=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/analyze'&&r.request().method()==='POST',{timeout:130000});const start=Date.now();
 await page.getByRole('button',{name:'Analyze recording',exact:true}).click();const response=await pending;assert.equal(response.status(),200,label);const data=await response.json();
 await page.locator('.unified-overview').waitFor();assert.ok(data.unified);assert.equal(data.soundscape_classes.length,234);assert.equal(data.windows.length,Math.ceil(data.duration/5));
 assert.equal(await page.locator('img.spectrogram').evaluate(e=>e.complete&&e.naturalWidth>0),true);
 await page.locator('.timeline button').first().click();await page.waitForFunction(()=>document.querySelector('audio').currentTime>.05);await page.locator('audio').evaluate(e=>e.pause());
 if(save){
  for(const ext of ['JSON','CSV']){const wait=page.waitForEvent('download');await page.getByRole('button',{name:ext,exact:true}).click();await (await wait).saveAs(resolve(output,'exports',label+'.'+ext.toLowerCase()));}
  assert.deepEqual(JSON.parse(await readFile(resolve(output,'exports',label+'.json'),'utf8')).unified,data.unified);
  assert.ok((await readFile(resolve(output,'exports',label+'.csv'),'utf8')).includes('start'));
 }
 delete data.playback_wav;
 await writeFile(resolve(output,label+'.json'),JSON.stringify(data,null,2));
 return {label,status:200,seconds:(Date.now()-start)/1000,duration:data.duration,primary:data.unified.primary?.scientific??null,alerts:data.unified.historically_supported_alerts.map(x=>x.scientific),windows:data.windows.length,playback:true,spectrogram:true,export_checked:save};
}
await p.goto('http://127.0.0.1:7861');assert.equal((await p.evaluate(()=>fetch('/api/info').then(r=>r.json()))).release,'1.2.0');
for(const ext of ['wav','ogg','flac','mp3','m4a','aac','opus','wma','aiff','amr','mp4','webm','mpeg','mpg']){
 if(report.formats.some(x=>x.label==='format-'+ext))continue;
 if(await p.getByRole('button',{name:'Remove recording'}).count())await p.getByRole('button',{name:'Remove recording'}).click();
 await p.locator('input[type=file]').setInputFiles(resolve(ext==='mpeg'||ext==='mpg'?'work/finalize/clip.'+ext:'work/media102/clip.'+ext));
 report.formats.push(await analyze(p,'format-'+ext));
 await writeFile(resolve(output,'browser-formats.json'),JSON.stringify(report.formats,null,2));
}
await local.close();
const ctx=await b.newContext({viewport:{width:1280,height:900},recordVideo:{dir:resolve('work/finalize/video'),size:{width:1280,height:900}},acceptDownloads:true,httpCredentials:{...JSON.parse(await readFile('work/media102/viewer.json','utf8')),origin}});
const page=await ctx.newPage();page.on('pageerror',e=>report.errors.push(e.message));await page.goto(origin);await page.getByRole('heading',{name:'Recording analyzer'}).waitFor();
assert.equal(await page.getByRole('button',{name:/Broad exploration|Specialized research/}).count(),0);
await page.locator('summary').filter({hasText:'Search supported species'}).click();await page.getByRole('searchbox').fill('Pavo cristatus');await page.getByText('1 matches',{exact:true}).waitFor();assert.ok(await page.getByText('Pavo cristatus',{exact:true}).count());report.species_search=true;
await page.screenshot({path:resolve(output,'screenshots/species-search.png')});await page.locator('summary').filter({hasText:'Search supported species'}).click();
for(const [label,button] of [['nightjar','Indian Nightjar'],['chorus','Overlapping chorus'],['silence','Silence'],['unsupported','Unsupported test tone']]){
 await page.evaluate(()=>scrollTo(0,0));
 const details=page.locator('details').filter({has:page.locator('summary').filter({hasText:'Quick guide'})});
 if(await details.getAttribute('open')===null)await details.locator('summary').click();
 await page.getByRole('button',{name:button,exact:true}).click();await page.getByText('Loading example…',{exact:true}).waitFor({state:'hidden'});
 await details.locator('summary').click();
 await page.waitForTimeout(700);const result=await analyze(page,label,label==='nightjar');report.demos.push(result);
 if(label==='silence'){assert.equal(result.primary,null);assert.equal(result.alerts.length,0)}
 await page.locator('.unified-overview').scrollIntoViewIfNeeded();await page.screenshot({path:resolve(output,'screenshots',label+'.png')});await page.waitForTimeout(1900);
 if(label==='nightjar'){
   await page.locator('.advanced-analysis>summary').click();await page.locator('.advanced-analysis').scrollIntoViewIfNeeded();await page.waitForTimeout(1000);await page.locator('.advanced-analysis>summary').click();
   await page.getByRole('button',{name:'Remove recording'}).click();
   await page.locator('input[type=file]').setInputFiles(resolve('work/media102/overlapping-species.wav'));
   const overlap=await analyze(page,'annotated-overlap',true);assert.equal(overlap.alerts.length,4);report.demos.push({...overlap,scope:'Known development interval; private audio omitted from silent recording'});
   await page.locator('.unified-overview').scrollIntoViewIfNeeded();await page.screenshot({path:resolve(output,'screenshots/annotated-overlap.png')});await page.waitForTimeout(2400);
 }
}
const credits=await ctx.request.get(origin+'/demos/ATTRIBUTION.html');assert.equal(credits.status(),200);assert.ok((await credits.text()).includes('CC BY 2.5'));
await page.setViewportSize({width:390,height:844});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);report.mobile_no_overflow=true;
await page.screenshot({path:resolve(output,'screenshots/mobile.png'),fullPage:true});assert.deepEqual(report.errors,[]);
const video=page.video();await ctx.close();await video.saveAs(resolve('work/finalize/unified-demo.webm'));
await b.close();report.finished=new Date().toISOString();await writeFile(resolve(output,'browser-final.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({formats:report.formats.length,demos:report.demos.length,species_search:true,errors:report.errors,video:'work/finalize/unified-demo.webm'}));
