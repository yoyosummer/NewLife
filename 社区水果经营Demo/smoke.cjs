const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 const p=await b.newPage({viewport:{width:1366,height:768}});
 p.setDefaultTimeout(2200);
 const errs=[];
 p.on('pageerror',e=>{errs.push(e);console.log(e)});
 const run=async path=>{for(const a of path.split('|'))await p.locator('[data-a="'+a+'"]:visible').last().click()};
 const shot=async n=>{if(process.env.SHOTS){await p.waitForTimeout(390);await p.screenshot({path:'/private/tmp/nc-'+n+'.png'})}};
 const check=async expected=>{
 const actual=await p.evaluate(()=>[s.stage,s.cash,profit(),value()]);
 console.log(actual);assert.deepEqual(actual,expected)};
 await p.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{
  const css=document.createElement('style');
  css.textContent='*{animation:none!important;transition:none!important}#pop{display:none!important}';
  document.head.append(css);
 }));
 await p.goto(pathToFileURL(__dirname+'/index.html').href);
 await shot('start');await run('ask|reserve');await shot('market');
 await run('crate|pay|give|open|begin');await shot('sell');await run('serve|fast');
 await check(['break',8200,2700,2500]);await p.reload();await check(['break',8200,2700,2500]);
 await run('price 0 -1|price 0 -1|next|fast|finish');await shot('home');await check(['home',11400,3900,500]);
 await run('sleep');await check(['street',11400,0,500]);
 await run('menu|reset|restart 0|jobs|bag|wrong|carry|delivered');await check(['delivered',300,300,0]);
 await run('small|smallDone');await check(['home',500,500,0]);
 await run('reset|restart 80|ask|reserve|pay|give|finish');await check(['home',9600,1600,0]);
 await run('reset|restart 80|market|cart 0 1|cart 1 1|pay|cut');await check(['prep',7300,0,700]);
 await run('open|begin|fast|finish');await check(['home',7700,-125,175]);
 await run('reset|restart 80|ask|reserve|crate|inspect|look 0|look 2|look 2|close|haggle|pay|give|open|begin|fast|next|fast|finish');
 await check(['home',9800,3600,1800]);await run('sleep');await check(['street',9800,0,900]);
 await run('market|pay|open|begin|prices|price 0 -1|close|stop|finish');
 await check(['home',9000,-800,900]);
 await p.setViewportSize({width:390,height:844});await run('reset|restart 80');await shot('mobile');
 await run('market|cart 2 1|pay|finish|cold 2|sleep');await check(['street',7200,0,800]);
 await p.setViewportSize({width:1280,height:720});
 await run('menu|reset|restart 80|market|cart 0 1|cart 0 1|pay|open|begin');
 await p.locator('input').fill('99');await run('fast|next|fast|finish');
 await check(['home',6600,-800,600]);
 await run('reset|restart 80|ask|reserve|crate|pay|give|open|begin|fast|next|fast|finish');
 await check(['home',9200,3200,2000]);await run('sleep');await check(['street',9200,0,1000]);
 assert.deepEqual(errs,[]);
 }finally{await b.close()}
})()
