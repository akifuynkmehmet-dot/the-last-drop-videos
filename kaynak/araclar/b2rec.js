const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1280}});
await p.goto('file:///home/user/the-last-drop/bolum2.html#rec');const TL=await p.evaluate('TIMELINE');fs.writeFileSync(process.env.S+'/tl2.json',JSON.stringify(TL));const F=24;
for(let i=0;i<TL.total*F;i++){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.93)},i/F);
fs.writeFileSync(`${process.env.S}/b2f/f${String(i).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));}await b.close();})();
