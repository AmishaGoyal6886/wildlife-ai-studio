import {chromium} from 'playwright-core';import assert from 'node:assert/strict';import {writeFile} from 'node:fs/promises';
const url='https://github.com/Tarang06go/Tarang06go/raw/refs/heads/main/wildlife-ai-studio/unified-v1.2.mp4';
const b=await chromium.launch({channel:'msedge',headless:true});const p=await b.newPage({viewport:{width:1280,height:1000}});
try{
 await p.setContent(`<title>Wildlife AI Studio — recorded demonstration</title><style>body{background:#f4f5ed;color:#214a38;font:18px system-ui;margin:28px}video{width:1100px;max-width:100%}</style><h1>Wildlife AI Studio · Recorded demonstration</h1><p>Actual dashboard capture · silent video · independent of the temporary tunnel</p><video controls muted src="${url}"></video>`);
 await p.waitForFunction(()=>document.querySelector('video').readyState>=2,{},{timeout:45000});
 await p.locator('video').evaluate(v=>v.play());await p.waitForFunction(()=>document.querySelector('video').currentTime>.5);
 const info=await p.locator('video').evaluate(v=>({duration:v.duration,width:v.videoWidth,height:v.videoHeight,playback_time:v.currentTime}));assert.equal(info.width,1280);assert.ok(info.duration>40);
 await p.locator('video').evaluate(v=>{v.currentTime=8;v.pause()});await p.waitForTimeout(300);
 await p.screenshot({path:'outputs/WildlifeAI_V3/product/evaluation/release-final/screenshots/public-demo-playback.png'});
 await writeFile('outputs/WildlifeAI_V3/product/evaluation/release-final/public-demo.json',JSON.stringify({url,anonymous_browser_playback:true,independent_of_tunnel:true,...info},null,2));console.log(JSON.stringify(info));
}finally{await b.close()}
