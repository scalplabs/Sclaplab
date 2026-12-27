// node dbg.js FILE : run a JS expression inside the scene page; images it returns go to l5/dbg_N.jpg, the rest is printed
const F=require('fs');const src=F.readFileSync(__dirname+'/shots.js','utf8');const code=F.readFileSync(process.argv[2],'utf8');
const open=new Function('require','__dirname','process',src.slice(0,src.indexOf('(async()=>{const [,,mode'))+';return open')(require,__dirname,process);
(async()=>{const {b,p}=await open();const r=await p.evaluate(code);[].concat(r).forEach((x,i)=>typeof x==='string'&&x.startsWith('data:')?F.writeFileSync('l5/dbg_'+i+'.jpg',Buffer.from(x.split(',')[1],'base64')):console.log(JSON.stringify(x)));await b.close()})();
