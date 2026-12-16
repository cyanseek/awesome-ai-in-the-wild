// Optional maintainer task. Render original summaries, never fetch third-party media.
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const {chromium} = require("playwright-core");
const QR = require("qrcode");
const {PNG} = require("pngjs");
const decode = require("jsqr");
const root = path.join(__dirname, "..");
const dir = path.join(root,"docs","share");
const cases = JSON.parse(fs.readFileSync(path.join(root,"data","cases.json"),"utf8"));
const mark = fs.readFileSync(path.join(root,"docs","mark.svg"),"base64");
const base = "https://cyanseek.github.io/awesome-ai-in-the-wild/";
const html = s => s.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const classes = {report:["Self-report","用户自述"],demo:["Creator demo","作者演示"], mixed:["Mixed results","有反例"], study:["Study","研究记录"], benchmark:["Benchmark","多题评测"]};
const css = `
*{box-sizing:border-box}body{margin:0;font:30px/1.38 "Segoe UI",Arial,"Microsoft YaHei","Noto Sans CJK SC",sans-serif;background:#faf9f5;color:#131d30}
body{border-top:11px solid #244bdf;width:1200px;height:630px;padding:38px 56px 40px;display:flex;flex-direction:column}
header,main,.logo,footer{display:flex;align-items:center;justify-content:space-between;gap:16px}
header{font-size:26px;color:#43516a}
.logo{font-weight:790;font-size:33px;letter-spacing:-1.2px;color:#131d30}
main{flex:1;gap:30px}
article{width:855px}
.models{font-weight:660;line-height:1.4;color:#244bdf;font-size:25px}
h1{margin:12px 0 17px;font-size:56px;font-weight:760;line-height:1.14;letter-spacing:-.039em;text-wrap:balance}
:lang(zh) h1{letter-spacing:-.02em;line-height:1.24}
p{margin:0;color:#3b4658}
strong{color:#152037}
aside{text-align:center;font-size:19px;font-weight:645;color:#2740b6;width:188px}
aside img{display:block;margin:0 auto 8px;border-radius:14px;box-shadow:0 0 0 1px #d5dae4}
footer{border-top:1px solid #cdd1d4;padding-top:17px;font-size:21px;color:#465677}
footer b{font-weight:680;color:#151f33}footer span{font-size:20px}
`;
async function main(){
 const browser=await chromium.launch(process.env.CHROME_PATH ?
   {executablePath:process.env.CHROME_PATH,headless:true} : {channel:"chrome",headless:true});
 const index={};
 try{
  const page=await browser.newPage({viewport:{width:1200,height:630}});
  await page.route(/^https?:/,route=>route.abort());
  for(const lang of ["en","zh"]){
   const t=(a,b)=>lang==="en"?a:b;
   const out = path.join(dir,lang);
   fs.mkdirSync(out,{recursive:true});
   const list=cases.map(c=>{
    const s=t(c,c.zh);
    return {id:c.id,url:"case/"+c.id+"/",name:s.input,text:s.result,models:c.models.join(" · "),kind:t(...classes[c.kind]),creator:c.creator};
   });
   list.push({id:"robots",url:"robots/",name:t("5/5 on paper. 2/5 on obstacles.","捡纸团 5/5，跨障碍 2/5。"),
    text:t("Same model, same humanoid platform. **860 scored records** with original clips of successes and misses across 9 models and 18 robot tasks.","同一款模型，同一款人形机器人。按 **860 条计分记录**复算，逐项对照 9 款模型的 18 项任务，附成功和失败录像。"),
    models:"GPT-6.3 Astra · CurrentDojo",kind:t("Real robots","真机实测"),creator:"Current Robotics"});
   list.push({id:"compare",url:"compare/",name:t("Opus moved the apple 5/5. Loaded the toaster 0/10.","Opus 搬苹果 5/5，放面包 0/10。"),
    text:t("Astra finished **2/5** apple goals and **4/5** toaster trials. Goals can include retries. Watch both the successes and the misses.","Astra 搬苹果完成 **2/5** 个目标，放面包成功 **4/5** 次。搬苹果允许多次尝试。两项都有成功和失败录像。"),
    models:"GPT-6.3 Astra · Claude Opus 5.5",kind:t("Model comparison","同题对比"),creator:"Current Robotics"});
   list.push({id:"pairs",url:"robots/pairs/",name:t("Who stood the bottle up more often?","谁让瓶子站起来的次数更多？"),
    text:t("Claude averaged **70%** progress and finished **2/5**. Gemini averaged **60%** and finished **3/5**. The leader changes in 13 of 344 comparisons.","Claude 平均进度 **70%**，立起 **2/5** 次。Gemini 平均进度 **60%**，立起 **3/5** 次。344 组真机对比里，有 13 组换个指标就换了赢家。"),
    models:"Claude Fable 5.2 · Gemini 4 Neon",kind:t("Real robots","真机实测"),creator:"Current Robotics"});
   list.push({...list.find(c=>c.id==="cup-video"),id:"index",url:""});
   for(const r of list){
    const href=base+t("","zh/")+r.url;
    const code=await QR.toDataURL(href,{margin:4,width:184,errorCorrectionLevel:"M",color:{dark:"#111b30"}});
    const content=html(r.text).replace(/\*\*(.+?)\*\*/g,"<strong>$1</strong>");
    const label=t("Source","来源");
    await page.setContent(`<!doctype html><html lang="${lang}"><meta charset="utf-8"><style>${css}</style>
     <body><header><div class="logo"><img width="49" height="49" alt="" src="data:image/svg+xml;base64,${mark}">AI in the Wild</div><span>${html(r.kind)}</span></header>
     <main><article><div class="models">${html(r.models)}</div><h1>${html(r.name)}</h1><p>${content}</p></article>
     <aside><img src="${code}" width="184" height="184">${t("Scan for sources","扫码看原始出处")}</aside></main>
     <footer><b>${label} · ${html(r.creator)}</b><span>github.com/cyanseek/awesome-ai-in-the-wild</span></footer></body></html>`);
    const valid=await page.evaluate(async()=>{
     await document.fonts.ready;
     const item=document.querySelector('article'),title=item.querySelector('h1');
     for(let px=56;px>38&&item.offsetHeight>386;px-=2)title.style.fontSize=(px-2)+'px';
     for(let px=30;px>24&&item.offsetHeight>386;px--)item.style.fontSize=(px-1)+'px';
     return item.offsetHeight<=390 && document.body.scrollWidth<=1200 && document.querySelector("footer").getBoundingClientRect().bottom<=612;
    });
    if(!valid)throw new Error("Card overflow: "+r.id);
    const file=path.join(out,r.id+".png");
    const buf=await page.screenshot({path:file});
    const png=PNG.sync.read(buf);
    const qr=decode(png.data,png.width,png.height,{inversionAttempts:"dontInvert"});
    if(!qr || qr.data!==href)throw new Error("QR mismatch: "+href);
    const sha=s=>crypto.createHash("sha256").update(s).digest("hex");
    index[lang+"/"+r.id]={href,sha256:sha(buf),source:sha([r.name,r.text,r.models,r.creator].join("\n"))};
   }
   console.log(lang,list.length,"preview cards rendered and decoded");
  }
  fs.writeFileSync(path.join(dir,"manifest.json"),JSON.stringify(index,null,2)+"\n");
 } finally{await browser.close();}
}
main().catch(err=>{console.error(err);process.exitCode=1});
