import {chromium} from "playwright";
import path from "node:path";import fs from "node:fs/promises";import assert from "node:assert/strict";import {pathToFileURL} from "node:url";
const dir="docs/downloads/",dest=".cache/figuras/",url=pathToFileURL(path.resolve(dir+'../index.html')).href;
await fs.mkdir(dest,{recursive:true});
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined,args:['--disable-background-networking','--disable-extensions']});
const pc=await browser.newPage({viewport:{width:1430,height:932},acceptDownloads:true});pc.setDefaultTimeout(4200);
const errors=[];pc.on("pageerror",e=>{errors.push(e);console.log(e)});pc.on("request",r=>{if(r.url().startsWith("http"))errors.push(r.url())});
const click=s=>pc.locator(s).first().click(),grab=async n=>{await pc.waitForTimeout(415);await pc.screenshot({path:dest+n+'.png'});assert.equal(await pc.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)};
const nav=async s=>{
 const direct=pc.locator('#nav .navUnit>a[href="#'+s+'"]');
 if(await direct.isVisible())await direct.click();
 else if(await pc.locator('#allPages').isVisible()){await click('#allPages');await click('.siteIndex a[href="#'+s+'"]')}
 else {const item=pc.locator('.navList a[href="#'+s+'"]');await item.locator('../..').locator('button').click();await item.click()}
 await pc.waitForURL(url+'#'+s)
};
try{
await pc.goto(url);await pc.locator('#space').waitFor();await grab('pagina');await click('[data-act=rotate]');await click('[data-act=flat]');await click('[data-act=reset]');
await click('[data-reg="B+A+C"]');await pc.locator('#tot').waitFor();await grab('vennp');
for(const [k,x,y] of [['B',43,34],['A',56,59],['C',21,27],['B+A',46,56],['B+C',28,42],['A+C',22,31],['B+A+C',188,253]]){
 for(const [l,v] of [[2,x],[1,y]]){
 await click('[data-act="lim:'+l+'"]');await click('[data-reg="'+k+'"]');
 assert.equal(parseInt(await pc.locator('#tot').innerText()),v);
 }}
await click('[data-act="lim:2"]');const csv=pc.waitForEvent('download');await click('[data-act=csv]');const file=await csv;let data=await fs.readFile(await file.path(),'utf8');assert.equal(data.split('\r\n').length,189);
await nav('proteinas');await click('[data-act="org:SmR1"]');await pc.fill('#query','nifH');await click('[data-open="pD8IZK5"]');await grab('nif');await click('[data-act=close]');
await nav('grupos');await pc.selectOption('#kind','zero');assert.ok((await pc.locator('#tot').innerText()).includes('3.403'));await pc.fill('#query','T0698');await click('tr[data-open="gT0698"]');await grab('grupo');await click('[data-act=close]');await click('[data-act="mode:classes"]');await pc.fill('#query','A0A2X0S1W6');await click('tr[data-open="eE0075"]');await click('[data-act=close]');
const nrows=()=>pc.locator('#results tbody tr').count();
await nav('mapa');await grab('mapap');assert.equal(await nrows(),24);await click('[data-act="how:all"]');assert.equal(await nrows(),139);
await nav('pares');await grab('pares');await click('#sig');await click('[data-act=more]');assert.equal(await nrows(),77);await click('[data-act="pair:0"]');assert.equal(await nrows(),69);await click('[data-act="pair:2"]');assert.equal(await nrows(),56);
await nav('metodo');await click('#downloads');
for (const n of ['Proteomica_CD104.xlsx','Figuras_CD104.pdf','Mapa_completo.pdf','Venn_com_identidades.pdf']){const ev=pc.waitForEvent('download');await click('[data-act="file:'+n+'"]');const f=await ev;assert.equal((await fs.readFile(await f.path())).equals(await fs.readFile(dir+n)),true)}
await click('button[data-act=close]');
for (let [key,num] of [['planta','502'],['bacteria','285'],['pares','187'],['zero','3.403']]){
 await nav('inicio');await click('[data-act="metric:'+key+'"]');await pc.locator('#tot').waitFor();assert.ok((await pc.locator('#tot').innerText()).includes(num))
}
await pc.fill('#query','T0698');await click('tr[data-open="gT0698"]');await click('#drawer [data-open="eE0075"]');assert.ok((await pc.locator('#dTitle').innerText()).includes('E0075'));await click('[data-act=close]');
await nav('funcoes');await grab('bio');
for(const i of [3,4,5,6,7]){await click('[data-fn="axis:'+i+'"]');assert.ok(await pc.locator('#bins .termrow').count()>5)}
await click('[data-fn=wheat]');assert.equal(await nrows(),15);await grab('mapan');await click('[data-fn=nif]');assert.equal(await nrows(),4);
await click('tr[data-open="pD8IZK5"]');assert.ok((await pc.locator('#drawer').innerText()).includes("K02588"));await click('[data-act=close]');
await nav('sinais');await grab('descobertas');await click('[data-fn=sugar]');assert.equal(await pc.locator('#drawer tbody tr').count(),19);await click('[data-act=close]');
await click('[data-fn=stress]');assert.equal(await pc.locator('#drawer tbody tr').count(),18);await click('[data-act=close]');
await nav('cenas');await click('#play');await click('#restart');
await pc.selectOption('#speed','1.5');
assert.equal(await pc.locator('[data-scene]').count(),8);
for(let i=0;i<8;i++){
 await click('[data-scene="'+i+'"]');await pc.waitForTimeout(235);assert.ok(await pc.locator('#time').evaluate(e=>e.value>0));
 for(let j=0;j<3;j++){
  await pc.locator('#time').evaluate((e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))},j*1500+514);
  assert.equal(await pc.locator('[data-step="'+j+'"]').getAttribute('aria-pressed'),'true');
  assert.equal(await pc.locator('#play').textContent(),'Reproduzir');
  assert.ok(await pc.locator('#scTitle').textContent());
  assert.doesNotMatch(await pc.locator('.script').textContent(),/undefined|NaN/);
  if(i===0&&j===0)await grab('cinema');
  await pc.locator('.cinema').screenshot({path:dest+'cena'+i+'_'+j+'.png',animations:'disabled'});
  if(i===0&&j===0){await click('[data-profile]');assert.equal(await pc.locator('#drawer tbody tr').count(),11);await click('[data-act=close]')}
  if(i===4&&j===0){await click('[data-fer]');assert.equal(await pc.locator('#drawer tbody tr').count(),9);await click('[data-act=close]')}
  if(i===4&&j===2){await click('[data-lit]');assert.equal(await pc.locator('#drawer a').count(),9);await click('[data-act=close]')}
 }
}
await click('#readall');assert.equal(await pc.locator('#drawer .dbody h3').count(),24);await click('[data-act=close]');
await click('#advance');await click('[data-step="1"]');await click('#links [data-open="gT0349"]');await pc.waitForTimeout(160);const frozen=await pc.locator('#time').inputValue();
await pc.waitForTimeout(220);assert.equal(await pc.locator('#time').inputValue(),frozen);await click('[data-act=close]');
await pc.locator('#time').evaluate(e=>{e.value=4495;e.dispatchEvent(new Event('input'))});await click('#play');await pc.waitForTimeout(260);assert.equal(await pc.locator('[data-scene="1"]').getAttribute('aria-pressed'),'true');
await click('[data-scene="0"]');
await pc.setViewportSize({width:393,height:852});await nav('inicio');await grab('mobile');await click('[data-reg="B+C"]');await grab('mobilevenn');
for(const page of ['grupos','proteinas','pares','mapa','metodo','funcoes','sinais','cenas']){await nav(page);await grab('mobile'+page)}
assert.equal(errors.length,0);
console.log('OK: Venn em 14 seleções, cobertura, grupos, mapas, comparações, exportações, 24 etapas animadas, telas e arquivos offline');
} finally {await browser.close()}

