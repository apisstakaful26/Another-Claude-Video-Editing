// Guna: node render.js data/<fail>.json
// Hasil: output/<nama_fail>.pdf + output/<nama_fail>_m1.jpg, _m2.jpg
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
  const dataFile=process.argv[2]; if(!dataFile){console.error('Guna: node render.js data/<fail>.json');process.exit(1);}
  const Q=JSON.parse(fs.readFileSync(dataFile,'utf8'));
  const name=Q.namaFail||path.basename(dataFile,'.json');
  const out=path.join(__dirname,'output'); fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});
  await p.addInitScript(q=>{window.Q=q;},Q);
  await p.goto('file://'+path.join(__dirname,'template.html'));
  await p.pdf({path:path.join(out,name+'.pdf'),format:'A4',printBackground:true});
  const s=await p.$$('section.page');
  for(let i=0;i<s.length;i++) await s[i].screenshot({path:path.join(out,`${name}_m${i+1}.jpg`),type:'jpeg',quality:90});
  await b.close(); console.log('Siap:',path.join(out,name+'.pdf'));
})();
