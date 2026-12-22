const {chromium}=require('playwright');
const [,,out,fps,from,to]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+__dirname+'/teaser.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const F=+fps;for(let i=+from;i<+to;i++){await p.evaluate(t=>render(t),i/F);await p.screenshot({path:`${out}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();})();
