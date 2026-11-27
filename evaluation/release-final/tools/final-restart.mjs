import {chromium} from 'playwright-core';import assert from 'node:assert/strict';import {readFile,writeFile} from 'node:fs/promises';import {resolve} from 'node:path';
const origin=(await readFile('work/media102/endpoint.txt','utf8')).trim(),dir=resolve('outputs/WildlifeAI_V3/product/evaluation/release-final');
const b=await chromium.launch({channel:'msedge',headless:true});
const ctx=await b.newContext({httpCredentials:{...JSON.parse(await readFile('work/media102/viewer.json','utf8')),origin}});const p=await ctx.newPage();
await p.goto(origin);await p.getByRole('heading',{name:'Recording analyzer'}).waitFor();await p.locator('input[type=file]').setInputFiles(resolve('outputs/WildlifeAI_V3/product/frontend/public/demos/indian-nightjar.ogg'));
const next=p.waitForResponse(r=>new URL(r.url()).pathname==='/api/analyze'&&r.request().method()==='POST',{timeout:130000});await p.getByRole('button',{name:'Analyze recording',exact:true}).click();const response=await next;assert.equal(response.status(),200);const result=await response.json();const previous=JSON.parse(await readFile(resolve(dir,'nightjar.json'),'utf8'));
for(const key of ['primary','unified','exploration','recording_alternatives','species_present','windows'])assert.deepEqual(result[key],previous[key],key);
await p.locator('.unified-overview').waitFor();await p.locator('.unified-overview').screenshot({path:resolve(dir,'screenshots/restart.png')});
const blocked={};for(const path of ['/model/thresholds.npy','/perch/perch_v2.onnx','/demos/../../model-manifest.json']){blocked[path]=(await ctx.request.get(origin+path)).status();assert.equal(blocked[path],404)}
const anonymous=await b.newContext();const unauthorized=(await anonymous.request.get(origin+'/demos/indian-nightjar.ogg')).status();assert.equal(unauthorized,401);
await writeFile(resolve(dir,'restart.json'),JSON.stringify({origin,status:200,comparison:'Exact match on original and unified predictions, rankings, alerts and all windows after Docker restart',private_paths:blocked,anonymous_demo_status:unauthorized},null,2));await b.close();console.log('Restart predictions identical; HTTPS authentication and private-path restrictions verified.');
