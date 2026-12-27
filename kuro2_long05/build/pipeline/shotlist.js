// node shotlist.js : writes l5/shots.json, the real start of every picture cut (some start before their line, two have no line)
const F=require('fs');const src=F.readFileSync(__dirname+'/shots.js','utf8');const open=new Function('require','__dirname','process',src.slice(0,src.indexOf('(async()=>{const [,,mode'))+';return open')(require,__dirname,process);
(async()=>{const {b,p}=await open();F.writeFileSync(__dirname+'/l5/shots.json',JSON.stringify(await p.evaluate('window.shotTable()')));await b.close()})();
