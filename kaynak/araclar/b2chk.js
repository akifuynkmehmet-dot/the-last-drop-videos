const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1280}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('file:///home/user/the-last-drop/'+process.env.F+'#rec');
console.log(JSON.stringify(await p.evaluate('TIMELINE.scenes')));for(const t of process.argv.slice(2).map(Number)){await p.evaluate(t=>render(t),t);await p.locator('canvas').screenshot({path:`${process.env.S}/b2/f${t}.png`});}console.log(errs);await b.close();})();
