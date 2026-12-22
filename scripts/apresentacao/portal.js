'use strict';
const D=JSON.parse(document.querySelector('#data').textContent), $=s=>document.querySelector(s), root=$('#root'), drawer=$('#drawer');
const presets={inicio:'Visão geral',venn:'Venn',mapa:'Mapa de calor',proteinas:'Proteínas',grupos:'Grupos',funcoes:'GO e KEGG',pares:'Comparações',sinais:'Achados',cenas:'Cenários',metodo:'Método'};
const T=['B','A','C'],label=['Com N','Sem N','Sem N + SmR1'],colors=['#7db5ff','#f8b06b','#59dbc0'],samples=D.pca3.map(x=>x[0]),C=o=>Object.fromEntries(o.map(v=>[v[0],v]));
const prot=C(D.proteinas),G=C(D.grupos),E=C(D.classes),evid=C(D.evidencia),areas=C(D.intensidades),rel=C(D.relativas);
const allhm=D.relativas.filter(r=>prot[r[0]][2]==='Planta'&&r.slice(3).every(x=>x!=null)).map(r=>{let v=r.slice(3),m=v.reduce((s,x)=>s+x,0)/9,sd=Math.sqrt(v.reduce((s,x)=>s+(x-m)**2,0)/8);return [...r.slice(0,3),...v.map(x=>(x-m)/sd)]}).filter(r=>Number.isFinite(r[3]));
const classesPorAcesso=Object.fromEntries(D.classes.flatMap(e=>e[6].split(', ').map(a=>[a,e[0]])));const names={'B':'Somente B','A':'Somente A','C':'Somente C','B+A':'B e A, sem C','B+C':'B e C, sem A','A+C':'A e C, sem B','B+A+C':'Comuns aos três tratamentos',Fora:'Abaixo do critério'};
let nextOrg='Planta',page='inicio',region='B+A+C',lim=2,query='',org='Planta',mode='lista',kind='multi',how='24',pair=1,sig=false,tick=0,rowsLimit=75,shown=[],csvHead=[],csvRows=[];
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const f=(n,d=0)=>n==null?'—':n.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=n=>n==null?'—':f(n*100,1)+'%', qval=n=>n<.001?'<0,001':f(n,3);
const fmt=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const hit=(s)=>!query||fmt(s).includes(fmt(query.trim()));
const legend=()=>'<div class="legend">'+T.map((k,i)=>'<span class="'+k.toLowerCase()+'"><i class="dot"></i><b>'+k+'</b> '+label[i]+'</span>').join('')+'</div>';
const heading=(title,sub,leg=true)=>'<div class="heading"><div><div class="eyebrow">Triticum aestivum &nbsp; / &nbsp; CD104 &nbsp; / &nbsp; 21 dias</div><h1>'+title+'</h1><p>'+sub+'</p></div>'+(leg?legend():'')+'</div>';
const metric=(v,txt,to)=>{let tag=to?'button':'div';return '<'+tag+' class="metric"'+(to?' data-act="metric:'+to+'"':'')+'><strong>'+v+'</strong><span>'+txt+'</span></'+tag+'>'};
const box=(title,note,extra='')=>'<div class="top"><div><h2>'+title+'</h2><p>'+note+'</p></div>'+extra+'</div>';
const button=(act,label,cl='')=>'<button type="button" '+(act==='close'?'aria-label="Fechar" ':'')+'class="'+cl+'" data-act="'+act+'">'+label+'</button>';
const switches=(act,items,active)=>'<div class="switch">'+items.map(([key,text])=>button(act+':'+key,text,String(key)===String(active)?'active':'')).join('')+'</div>';
const search=(placeholder='Nome, acesso, gene ou peptídeo')=>'<input type="search" class="search" aria-label="Pesquisar" id="query" value="'+esc(query)+'" placeholder="'+placeholder+'">';
const tbl=(h,b,cl='')=>'<div class="tablebox"><table class="'+cl+'"><thead><tr>'+h.map((s,i)=>'<th class="'+(i<2?'left ':'')+(cl==='hm'&&i>1?s[0].toLowerCase():'')+'">'+s+'</th>').join('')+'</tr></thead><tbody>'+b+'</tbody></table></div>';
const idcell=a=>'<td class="left"><span class="id">'+esc(a)+'</span></td>';
const clickrow=(a,body)=>'<tr tabindex="0" data-open="'+a+'" aria-label="Detalhar '+a.slice(1)+'">'+body+'</tr>';
const empty='<div class="empty">Nenhum registro com esses critérios.</div>';
const orgsw=()=>switches('org',[['Planta','Planta'],['SmR1','SmR1'] ],org);
const columns=(vs,type=f)=>vs.map((v,i)=>'<td class="accent '+T[i].toLowerCase()+'">'+type(v)+'</td>').join('');
const tool=(e,s)=>{let h=$('#hint');if(!s){h.style.display='none';return}h.innerHTML=s;h.style.display='block';h.style.left=Math.max(6,Math.min(innerWidth-h.offsetWidth-10,e.clientX+14))+'px';h.style.top=Math.min(innerHeight-h.offsetHeight-12,e.clientY+17)+'px'};
function excel(x){return '"'+String(x??'').replaceAll('"','""')+'"'}
function save(url,fn){let a=document.createElement('a');a.href=url;a.download=fn;document.body.append(a);a.click();a.remove()}
function download(){let out=[csvHead,...csvRows].map(row=>row.map(x=>excel(typeof x==='number'?String(x).replace('.',','):x)).join(';')).join('\r\n');let url=URL.createObjectURL(new Blob(['\uFEFF',out],{type:'text/csv;charset=utf-8;'}));save(url,'CD104_'+page+(page==='venn'?'_'+region+'_'+lim+'de3':'')+'.csv');setTimeout(()=>URL.revokeObjectURL(url),4000)}
function showDrawer(title,content){
 drawer.innerHTML='<div class="dhead"><h3 id="dTitle">'+title+'</h3>'+button('close','×')+'</div><div class="dbody">'+content+'</div>';
 if(!drawer.open)drawer.showModal();drawer.scrollTop=0;document.body.style.overflow='hidden';
}
drawer.onclose=()=>{document.body.style.overflow='';if(!drawer.open)drawer.innerHTML=''};
function exportPanel(){
 let items=[['Proteomica_CD104.xlsx','Planilha de dados','16 abas com intensidades, peptídeos, Venn, grupos, Gene Ontology e KEGG.'],['Venn_com_identidades.pdf','Diagrama de Venn e identidades','Clique em cada número do diagrama para abrir os acessos daquela região.'],['Figuras_CD104.pdf','Figuras para apresentação','Venn, mapa de calor, componentes principais e três comparações em formato vetorial.'],['Mapa_completo.pdf','Mapa de calor completo','139 perfis vegetais com medições nas nove amostras.']];
 showDrawer('Materiais do estudo','<h2>Baixar dados e figuras</h2><p>Os arquivos estão incluídos na página e abrem sem conexão.</p>'+items.map(([file,t,n])=>button('file:'+file,'<b>'+t+' ↓</b><small>'+n+'</small>','dl')).join(''))
}
$('#downloads').onclick=exportPanel;
function venn(home=false){
 const v=D.venn['Planta'+lim],coords=[[140,139],[280,139],[210,258]],spots={B:[86,121],A:[334,121],C:[210,314],'B+A':[210,93],'B+C':[133,225],'A+C':[287,225],'B+A+C':[210,176]};
 let s='<div class="vbox"><svg viewBox="0 0 420 390" aria-label="Diagrama de Venn. Selecione uma região." id="vsvg"><defs>';
 T.forEach((k,j)=>s+='<radialGradient id="v'+k+'" cx="30%" cy="18%" r="85%"><stop stop-color="'+colors[j]+'" stop-opacity=".28"/><stop offset=".85" stop-color="'+colors[j]+'" stop-opacity=".09"/><stop offset="1" stop-color="'+colors[j]+'" stop-opacity=".19"/></radialGradient>');
 s+='</defs>';
 T.forEach((k,j)=>{let [x,y]=coords[j];s+='<circle cx="'+x+'" cy="'+y+'" r="119" fill="url(#v'+k+')" stroke="'+colors[j]+'" stroke-width="1.4"/>'});
 Object.entries(spots).forEach(([k,pt])=>{
  let [x,y]=pt;s+='<g class="vpart '+(!home&&region===k?'selected':'')+'" data-reg="'+k+'" transform="translate('+x+' '+y+')" text-anchor="middle" role="button" tabindex="0" aria-label="'+names[k]+', '+v[k]+' proteínas"><rect x="-33" y="-26" width="66" height="54" fill="transparent" rx="14"/><text y="-8" class="tag">'+k.replaceAll('+',' + ')+'</text><text y="17" class="num">'+v[k]+'</text></g>'
 });
 T.forEach((k,i)=>{let num=Object.keys(spots).filter(r=>r.includes(k)).reduce((a,r)=>a+v[r],0);s+='<text x="'+[82,338,210][i]+'" y="'+[17,17,388][i]+'" class="vlabel" text-anchor="middle" fill="'+colors[i]+'">'+k+'  ·  '+num+'</text>'});
 return s+'</svg></div>'
}
function vennPanel(home){
 return '<section class="panel vside">'+box(home?'Proteínas compartilhadas':'Detecções por região',lim===2?'404 proteínas vegetais em ≥ 2 de 3 réplicas.':'502 proteínas vegetais em ≥ 1 de 3 réplicas.',home?button('go:venn','Explorar ↗','bare'):'')+venn(home)+(home?'':'<div class="menu">'+button('outside',lim===2?'98 abaixo do critério':'0 abaixo do critério',region==='Fora'?'active':'')+(lim===2?button('vennpdf','Índice PDF ↓'):'')+'</div>')+(home?'':button('viewIDs','Ver identidades · '+f(D.venn['Planta'+lim][region]??(lim===2?98:0))+' ↓','vennID'))+'<div class="note">Selecione uma região para ver as identidades. A área dos círculos é esquemática.</div></section>'
}
function overview(){
 root.innerHTML=heading('Proteoma das raízes de trigo','Três tratamentos · Nove amostras biológicas · 18 medições · Referência ampliada')+
 '<div class="split"><section class="panel pca">'+box('Semelhança entre as raízes','PCA de 139 perfis · 86,1% da variação em três eixos','<div class="controls">'+button('rotate',reduce?'Girar':'Pausar')+button('flat','2D')+button('reset','Repor')+'</div>')+
 '<div class="space"><canvas id="space" tabindex="0" aria-label="PCA em 3D. Arraste para girar. Use setas para girar e espaço para pausar."></canvas></div><div class="pcafoot"><small id="axes">PC1 42,3% &nbsp; / &nbsp; PC2 31,2% &nbsp; / &nbsp; PC3 12,6%</small><small>Arraste para girar ou toque em uma amostra</small></div></section>'+vennPanel(true)+'</div>'+
 '<div class="nums">'+metric('502','Proteínas vegetais com peptídeo único','planta')+metric('285','Candidatas de SmR1 com peptídeo único','bacteria')+metric('187','Proteínas vegetais comparáveis','pares')+metric('3.403','Grupos vegetais sem identificação individual','zero')+'</div>'+
 '<div class="entrylinks"><a href="#funcoes">Explorar GO e KEGG ↗</a><a href="#sinais">Evidências e hipóteses ↗</a><a href="#cenas">Cenários animados ↗</a></div><section class="panel below">'+box('Mapa de calor','Prévia das proteínas com maior variação nos nove perfis.',button('go:mapa','Ver mapa completo ↗','bare'))+'<div style="height:16px"></div>'+heatTable(D.mapa.slice(0,6))+'</section><p>As seis medições de C ocorreram primeiro. A ordem de aquisição pode ter contribuído para a separação das amostras.</p>';
 plot3d()
}
function plot3d(){
 const cv=$('#space'),ctx=cv.getContext('2d'),btn=a=>$('[data-act="'+a+'"]');let w,h,turn=-.48,tilt=.34,auto=!reduce,flat=false,drag=null,stored=[],hover='',last=0;
 const resize=()=>{w=cv.clientWidth;h=cv.clientHeight;let px=Math.min(2,devicePixelRatio);cv.width=w*px;cv.height=h*px;ctx.setTransform(px,0,0,px,0,0);draw()};
 const point=(x,y,z)=>{let a=Math.cos(turn),b=Math.sin(turn),u=x*a-z*b,v=x*b+z*a,c=Math.cos(tilt),s=Math.sin(tilt),depth=v*c-y*s,scale=flat?1:1/(1+depth/40),unit=Math.min(w/14,h/12.6)*scale;return [w*.5+(u-.7)*unit,h*.50-(y*c+v*s)*unit,scale]};
 function ln(a,b,color,width=1){ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=width;ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke()}
 function draw(){
  ctx.clearRect(0,0,w,h);
  if(flat){
    for(let k=-5;k<=6;k++)ln(point(k,-5,0),point(k,5,0),k?'#203944':'#557381');
    for(let k=-5;k<=5;k++)ln(point(-5,k,0),point(6,k,0),k?'#203944':'#557381')
  }else{
    for(let i=-5;i<=6;i++)ln(point(i,-4.4,-4),point(i,-4.4,4),i?'#294854':'#4A707F',.8);
    for(let i=-4;i<=4;i++)ln(point(-5,-4.4,i),point(6,-4.4,i),i?'#294854':'#4A707F',.8);
    for(let z of [-4,4])for(let x of [-5,6])ln(point(x,-4.4,z),point(x,4.4,z),'#24414e',.6);
    for(let d=0;d<3;d++){let a=[0,0,0],b=[0,0,0];a[d]=[-5,-4.4,-4][d];b[d]=[6,4.4,4][d];ln(point(...a),point(...b),'#63869370',1)}
  }
  ctx.font='11px Menlo,monospace';ctx.fillStyle='#92a8b5';ctx.textAlign='center';
  let labels=[];
  [[6.5,0,0],[0,4.8,0],...[...(flat?[]:[[0,0,4.5]])]].forEach((p,i)=>{let [x,y]=point(...p);labels.push([x,y]);ctx.fillText('PC'+(i+1),x,y)});
  stored=D.pca3.map(([id,x,y,z])=>{let [u,v,s]=point(x,y,z);return {u,v,s,id,k:T.indexOf(id[0]),foot:point(x,-4.4,z)}}).sort((a,b)=>a.s-b.s);
  if(!flat)for(let p of stored){let col=colors[p.k];ctx.setLineDash([2,4]);ln([p.u,p.v],p.foot,col+'80',1);ctx.setLineDash([]);ctx.fillStyle=col+'5a';ctx.beginPath();ctx.ellipse(p.foot[0],p.foot[1],6,2.5,0,0,Math.PI*2);ctx.fill()}
  for(let p of stored){
   let {u:x,v:y,id,k,s}=p,r=(hover===id?11:7.8)*s,c=colors[k];
   let glow=ctx.createRadialGradient(x,y,0,x,y,r*3.9);glow.addColorStop(0,c+'60');glow.addColorStop(1,c+'00');ctx.fillStyle=glow;ctx.fillRect(x-4*r,y-4*r,r*8,r*8);
   let g=ctx.createRadialGradient(x-r*.34,y-r*.42,0,x,y,r*1.12);g.addColorStop(0,'#ffffff');g.addColorStop(.34,c);g.addColorStop(.73,c);g.addColorStop(1,'#14232a');ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill()
  }
  for(let p of stored){
   let {u:x,v:y,id,k,s}=p,dx=x>w*.5?1:-1;
   let cand=[[dx*24,-13],[dx*24,18],[-dx*24,-15],[-dx*24,20],[0,-30],[0,33],[dx*44,2],[-dx*46,3],[dx*31,-39],[dx*36,39]];
   let [a,b]=cand.find(([a,b])=>x+a>14&&x+a<w-14&&y+b>10&&y+b<h-9&&labels.every(([i,j])=>Math.abs(i-x-a)>31||Math.abs(j-y-b)>18)&&stored.every(t=>Math.hypot(t.u-x-a,t.v-y-b)>20))||[dx*25,-32];
   labels.push([x+a,y+b]);ln([x+a*.45,y+b*.45],[x+a*.72,y+b*.72],colors[k]+'99');ctx.font='bold 12px -apple-system,Arial';ctx.fillStyle=colors[k];ctx.fillText(id,x+a,y+b+4);p.label=[x+a,y+b]
  }
 }
 function render(t){if(!cv.isConnected)return;if(auto&&!drag&&!flat&&!hover&&!drawer.open&&!document.hidden&&t-last>32){turn+=.0024;last=t;draw()}tick=requestAnimationFrame(render)}
 function update(){btn('rotate').textContent=auto?'Pausar':'Girar';btn('flat').textContent=flat?'3D':'2D';btn('rotate').disabled=flat;$('#axes').textContent=flat?'PC1 42,3%   /   PC2 31,2%':'PC1 42,3%   /   PC2 31,2%   /   PC3 12,6%';$('.pca .top p').textContent=flat?'PCA de 139 perfis · 73,5% da variação em dois eixos':'PCA de 139 perfis · 86,1% da variação em três eixos';draw()}
 btn('rotate').onclick=()=>{auto=!auto;update()};btn('reset').onclick=()=>{turn=-.48;tilt=.34;flat=false;auto=false;update()};btn('flat').onclick=()=>{flat=!flat;turn=flat?0:-.48;tilt=flat?0:.34;auto=false;update()};
 const under=e=>{let r=cv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;return [...stored].reverse().find(p=>Math.hypot(x-p.u,y-p.v)<12||Math.hypot(x-p.label[0],y-p.label[1])<13)};
 cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,turn,tilt];tool(e)};
 cv.onpointermove=e=>{if(drag&&!flat){turn=drag[2]+(e.clientX-drag[0])*.008;tilt=Math.max(-.85,Math.min(.85,drag[3]+(e.clientY-drag[1])*.005));auto=false;update();return}let a=under(e);hover=a?.id||'';draw();tool(e,a?'<b>'+a.id+' · '+label[a.k]+'</b><br>Consultar as duas injeções':null)};
 cv.onpointerleave=e=>{hover='';tool(e)};cv.onpointerup=e=>{let p=under(e);if(drag&&p&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){tool(e);sample(p.id)}drag=null};cv.onpointercancel=()=>drag=null;
 cv.onkeydown=e=>{if(flat)return;if(e.key===' '){auto=!auto}else if(e.key.startsWith('Arrow')){auto=false;turn+=(e.key==='ArrowRight')*.1-(e.key==='ArrowLeft')*.1;tilt+=(e.key==='ArrowDown')*.05-(e.key==='ArrowUp')*.05}else return;e.preventDefault();update()};
 let ro=new ResizeObserver(()=>{if(cv.isConnected)resize();else ro.disconnect()});ro.observe(cv);resize();tick=requestAnimationFrame(render)
}
function sample(id){let r=D.pca3.find(k=>k[0]===id);showDrawer('Amostra '+id,'<h2>'+label[T.indexOf(id[0])]+'</h2><p>Uma réplica biológica, com duas medições técnicas.</p><div class="nums">'+r.slice(1).map((v,i)=>metric(f(v,2),'PC'+(i+1))).join('')+'</div><h3>Espectros de fragmentação</h3>'+tbl(['Injeção','Data','MS2','Aceitos'],D.raw[id].map(x=>'<tr><td class="left">'+x[0]+'</td><td class="left">'+x[3].slice(0,16).replace('T',' ')+'</td><td>'+f(x[1])+'</td><td>'+f(x[2])+'</td></tr>').join(''))+'<p>As contagens incluem todos os alvos que passaram pelos três filtros de identificação, antes da seleção por peptídeo único.</p>')}
function listView(){
 if(page==='venn'){
 root.innerHTML=heading('Interseções do Venn','Cada réplica conta quando há pelo menos um peptídeo exclusivo da proteína. Escolha o mínimo de réplicas por tratamento.')+
 '<div class="options">'+switches('lim',[[2,'Em 2 ou 3 réplicas'],[1,'Em 1 ou mais réplicas']],lim)+'<small>Apenas proteínas vegetais. Cada acesso entra em uma única região.</small></div><div class="split vennsplit">'+vennPanel(false)+'<section class="panel">'+box(names[region],'<span id="tot" aria-live="polite"></span>',button('csv','Lista CSV ↓'))+'<div class="options in">'+search()+'</div><div id="results"></div></section></div>';
 }else if(page==='proteinas'){
 root.innerHTML=heading('Proteínas e peptídeos','Selecione um acesso para ver a cobertura e as intensidades das nove amostras.')+
 '<div class="options">'+orgsw()+search()+button('csv','Exportar CSV ↓')+'</div><section class="panel">'+box('Intensidade normalizada','<span id="tot" aria-live="polite"></span> · Área em unidades arbitrárias. Um traço indica medida indisponível.')+'<div style="height:17px"></div><div id="results"></div></section><p>Os candidatos bacterianos são exploratórios. A confiança global da busca não equivale a uma validação específica da bactéria.</p>'
 }else if(page==='grupos'){
 root.innerHTML=heading('Grupos sem peptídeo único','Uma sequência compartilhada pode corresponder a várias proteínas. Selecione uma linha para conferir os candidatos.',false)+
 '<div class="options">'+switches('mode',[['lista','Grupos sem exclusivos'],['classes','Acessos indistinguíveis']],mode)+orgsw()+'</div>'+
 '<div class="panel">'+box(mode==='lista'?'Peptídeos com os mesmos acessos candidatos':'Mesmas sequências observadas em todo o estudo',mode==='lista'?'Os grupos podem se sobrepor. “Fora” conta os membros identificados por um peptídeo exclusivo em outro grupo.':'Cada acesso aparece em uma única classe. O nome exibido é um exemplo de anotação.',button('csv','Lista CSV ↓'))+
 '<div class="options in">'+search('Grupo, acesso, proteína ou sequência')+(mode==='lista'?'<select id="kind" aria-label="Evidência exclusiva">'+[['multi','Todos com múltiplos acessos'],['zero','Nenhum membro com exclusivo'],['other','Algum membro com exclusivo'],['isolado','Acesso isolado após conferir I/L']].map(([k,t])=>'<option value="'+k+'" '+(k===kind?'selected':'')+'>'+t+'</option>').join('')+'</select>':'')+'<small id="tot" aria-live="polite"></small></div><div id="results"></div></div><p>O acesso de exemplo não representa uma atribuição individual. Grupos e classes respondem a perguntas diferentes e não devem ser somados.</p>';
 if($('#kind'))$('#kind').onchange=e=>{kind=e.target.value;rowsLimit=75;refresh()}
 }else if(page==='mapa'){
 root.innerHTML=heading('Mapa de calor','Perfis com valores nas nove amostras. Cada linha é padronizada em relação à própria média.')+
 '<div class="options">'+switches('how',[['24','24 de maior variação'],['all','Todos os 139 perfis']],how)+search('Buscar proteína')+button('csv','Matriz CSV ↓')+'</div>'+
 '<section class="panel">'+box('Abundância relativa','<span id="tot" aria-live="polite"></span> · Selecione uma proteína para consultar suas intensidades.','<div class="keyline">−2 <i class="scale"></i> +2 desvios</div>')+'<div style="height:17px"></div><div id="results"></div><div class="note">Os tons azuis indicam valores menores e os alaranjados, maiores que a média da linha. A cor é limitada a ±2 e os valores de Z estão disponíveis na matriz.</div></section>'
 }else{
 root.innerHTML=heading('Comparações dos tratamentos','187 proteínas vegetais com abundância relativa em pelo menos duas amostras de cada condição.')+
 '<div class="options">'+switches('pair',[[0,'A / B · Retirada de N'],[1,'C / A · Inoculação'],[2,'C / B · Comparação com o controle']],pair)+button('csv','Exportar CSV ↓')+'</div><section class="panel"><div id="plot"></div>'+
 '<div class="options in">'+search()+'<label class="row"><input type="checkbox" id="sig" '+(sig?'checked':'')+'> Somente q &lt; 0,05</label><small id="tot" aria-live="polite"></small></div><div id="results"></div></section>';
 $('#sig').onchange=e=>{sig=e.target.checked;refresh()}
 }
 $('#query').oninput=e=>{query=e.target.value;rowsLimit=75;refresh()};refresh()
}
function refresh(){
 let rows=[],head=[],render;
 if(page==='proteinas'||page==='venn'){
 const pref=page==='venn';
 rows=D.proteinas.filter(r=>(pref?r[2]==='Planta'&&r[12-lim]===region:r[2]===org)&&matchProtein(r[0]));
 if(pref)rows.sort((a,b)=>a[1].localeCompare(b[1]));
 csvHead=['Acesso','Proteína','Origem','Gene','Intensidade B','Intensidade A','Intensidade C','Cobertura (%)','Peptídeos','Únicos','Região 2/3','Região 1/3','n B','n A','n C','Peptídeos exclusivos'];
 csvRows=rows.map(r=>[r[0],r[1],r[2],r[20],...r.slice(4,7),100*r[7],...r.slice(8,15),D.pep[r[0]].map(a=>a[0]).join(', ')]);
 head=pref?['Acesso','Proteína e gene','Únicos','B','A','C']:['Acesso','Proteína e gene','B norm.','A norm.','C norm.','Cobertura','Peptídeos','Únicos'];
 render=r=>clickrow('p'+r[0],idcell(r[0])+'<td class="name">'+esc(r[1])+'<br><small>'+esc(r[20]||r[3]||'')+'</small></td>'+(pref?'<td>'+r[9]+'</td>'+columns(r.slice(12,15),v=>v+'/3'):columns(r.slice(4,7),v=>f(v))+'<td>'+pct(r[7])+'</td><td>'+r[8]+'</td><td>'+r[9]+'</td>'))
 }else if(page==='grupos'){
 let cl=mode==='classes';
 rows=(cl?D.classes:D.grupos).filter(r=>r[1]===org&&(cl||(kind==='isolado'?r[3]===1:r[3]>1&&(kind==='multi'||(kind==='zero'?r[6]===0:r[6]>0))))&&(!query||hit(r.join(' ')+' '+(cl?'':D.gpeps[r[0]].map(p=>p[0]).join(' ')))));
 csvHead=cl?['Classe','Origem','Exemplo','Acessos','Peptídeos','Acesso de exemplo','Membros','Sequências I/L']:['Grupo','Origem','Nome','Acessos','Peptídeos','Únicos','Com exclusivo fora','Perfil','Representante','Cobertura (fração)','B norm.','A norm.','C norm.','Membros','Evidência externa'];
 csvRows=rows;
 head=cl?['Classe','Anotação de exemplo','Acessos','Peptídeos','Exemplo']:['Grupo','Anotação de referência','Acessos','Peptídeos','Únicos','Fora','B norm.','A norm.','C norm.'];
 render=r=>clickrow((cl?'e':'g')+r[0],idcell(r[0])+'<td class="name">'+esc(r[2])+'</td><td>'+r[3]+'</td><td>'+r[4]+'</td>'+(cl?'<td>'+r[5]+'</td>':'<td>0</td><td>'+r[6]+'</td>'+columns(r.slice(10,13),v=>f(v))))
 }else if(page==='mapa'){
 rows=(how==='24'?D.mapa:allhm).filter(r=>matchProtein(r[0]));
 csvHead=['Acesso','Grupo','Proteína',...samples];csvRows=rows
 }else{
 const data=D.contrastes.filter(x=>x[2]===['A / B','C / A','C / B'][pair]).sort((a,b)=>a[7]-b[7]);
 rows=data.filter(r=>(!sig||r[7]<.05)&&matchProtein(r[0]));volcano(data);
 csvRows=rows;csvHead=['Acesso','Proteína','Contraste','log2 FC','Razão','IC95 inferior','IC95 superior','q do par','q global','n B','n A','n C'];
 head=['Acesso','Proteína','Razão','IC 95% da razão','log2 FC','q do par','q global'];
 render=r=>clickrow('p'+r[0],idcell(r[0])+'<td class="name">'+esc(r[1])+'</td><td>'+f(r[4],2)+'</td><td>'+f(r[5],2)+' – '+f(r[6],2)+'</td><td>'+f(r[3],2)+'</td><td class="'+(r[7]<.05?'accent':'')+'">'+esc(qval(r[7]))+'</td><td>'+esc(qval(r[8]))+'</td>')
 }
 shown=rows;$('#tot').textContent=f(rows.length)+(page==='grupos'?' registros':rows.length===1?' proteína':' proteínas')+(page==='venn'?' · Peptídeos únicos no estudo e réplicas com identificação em B, A e C.':'');
 const n=page==='mapa'?200:rowsLimit;
 $('#results').innerHTML=!rows.length?empty:(page==='mapa'?heatTable(rows):tbl(head,rows.slice(0,n).map(render).join('')))+(rows.length>n?button('more','Mostrar mais · '+n+' de '+f(rows.length),'more'):'');labelRecords();
}
function matchProtein(a){return !query||hit([a,prot[a][1],prot[a][3],prot[a][20],prot[a][21],...D.pep[a].map(t=>t[0])].join(' '))}
function heatTable(rows){
 function cell(v){const end=v<0?[40,99,195]:[220,103,41],k=Math.min(1,Math.abs(v)/2);let rgb=[212,222,235].map((z,i)=>Math.round(z*(1-k)+end[i]*k));return '<td class="value"><div style="background:rgb('+rgb.join(',')+');color:'+(v< -1.18?'white':'#10212a')+'">'+f(v,2)+'</div></td>'}
 return visualTools('heat')+tbl(['Acesso','Proteína',...samples],rows.map(r=>clickrow('p'+r[0],idcell(r[0])+'<td class="name">'+esc(r[2])+'</td>'+r.slice(3).map(cell).join(''))).join(''),'hm')
}
function volcano(data){
 let lo=data.filter(r=>r[3]<0&&r[7]<.05).length,hi=data.filter(r=>r[3]>0&&r[7]<.05).length;
 const X=x=>500+x*143,Y=y=>326-59*y;
 let s='<svg role="img" aria-label="Gráfico de vulcão. Cada ponto abre uma proteína." viewBox="0 0 1000 390" style="font-size:13px;fill:#a0b3c1">';
 for(let y=0;y<=5;y++)s+='<path stroke="#283e4a" d="M70 '+Y(y)+'H930"/><text x="54" y="'+(Y(y)+4)+'">'+y+'</text>';
 for(let x=-3;x<=3;x++)s+='<text text-anchor="middle" x="'+X(x)+'" y="348">'+x+'</text>';
 s+='<text x="35" y="18">−log10(q)</text><text x="500" y="377" text-anchor="middle">log2 da razão</text><path d="M500 30V326 M70 '+Y(-Math.log10(.05))+'H930" stroke="#9cb7c5" stroke-dasharray="4 5"/><text x="935" y="'+Y(-Math.log10(.05))+'">0,05</text>';
 for(let r of [...data].reverse()){
 let color=r[7]<.05?(r[3]>0?'#ffa15e':'#74b7ff'):'#698493';
 s+='<circle data-open="p'+r[0]+'" data-info="'+esc(r[0]+' · '+r[1]+' / '+f(r[4],2)+'×')+'" cx="'+X(r[3])+'" cy="'+Y(-Math.log10(r[7]))+'" r="'+(r[7]<.05?5:3.4)+'" fill="'+color+'" opacity="'+(matchProtein(r[0])?'.9':'.14')+'"/>'
 }
 $('#plot').innerHTML=box('Abundância diferencial · '+data[0][2],'q ajustado entre todos os pares. Selecione um ponto para abrir os dados.','<div class="legend"><span style="color:var(--b)">'+lo+' menores</span><span style="color:var(--a)">'+hi+' maiores</span></div>')+visualTools('plot')+'<div class="plot">'+s+'</svg></div>'
}
function bars(vs){const max=Math.max(...vs.map(x=>x||0),1);return '<div class="bars">'+vs.map((v,i)=>'<section class="'+T[i].toLowerCase()+'"><small>'+T[i]+' · '+label[i]+'</small><div class="bar"><i style="width:'+100*(v||0)/max+'%"></i></div><b class="accent">'+f(v)+'</b></section>').join('')+'</div>'}
function showProtein(id){
 const p=prot[id],v=evid[id],a=areas[id];let sum=D.contrastes.filter(r=>r[0]===id);
 const track=D.pos[id].map(([x,y,u])=>'<i class="'+(u?'unique':'')+'" style="left:'+100*(x-1)/p[19]+'%;width:'+100*(y-x+1)/p[19]+'%"></i>').join('');
 const link='<a class="external" target="_blank" rel="noopener noreferrer" href="https://www.uniprot.org/uniprotkb/'+id+'/entry">'+id+' ↗</a>';
 let s='<h2>'+esc(p[1])+'</h2>'+link+'<p>'+[p[2]==='Planta'?'Origem vegetal':'Candidata de SmR1',p[20],p[3],p[19]+' resíduos'].filter(Boolean).join(' · ')+'</p>';
 s+='<div class="nums">'+metric(pct(p[7]),'Cobertura')+metric(p[8],'Peptídeos')+metric(p[9],'Únicos')+'</div><div class="track">'+track+'</div><small>Verde indica trechos exclusivos ('+pct(p[18])+'). Azul indica os demais trechos identificados.</small>';
 s+='<h3>Intensidade normalizada</h3>'+bars(p.slice(4,7))+'<small>Média geométrica das áreas disponíveis. O traço indica ausência de medida.</small>';
 s+='<h3>Identificação por tratamento</h3>'+tbl(['Grupo','Réplicas','Peptídeos','Únicos','Cobertura'],T.map((k,j)=>'<tr><td class="left">'+k+'</td><td class="left">'+v[2+4*j]+'/3</td><td>'+v[3+4*j]+'</td><td>'+v[4+4*j]+'</td><td>'+pct(v[5+4*j])+'</td></tr>').join(''));
 s+='<h3>Peptídeos exclusivos</h3><p>Os valores indicam o número de réplicas biológicas com a sequência.</p>'+tbl(['Sequência','B','A','C'],D.pep[id].map(x=>'<tr><td class="sequence left">'+esc(x[0])+'</td>'+columns(x.slice(1),v=>v+'/3')+'</tr>').join(''));
 const profile=allhm.find(r=>r[0]===id);
 s+='<h3>Áreas nas nove amostras</h3>'+tbl(['Amostra','Área normalizada','Únicos',...(profile?['Z']:[])],samples.map((b,i)=>'<tr><td class="left accent '+b[0].toLowerCase()+'">'+b+'</td><td class="left">'+f(a[i+2])+'</td><td>'+a[i+11]+'</td>'+(profile?'<td>'+f(profile[i+3],2)+'</td>':'')+'</tr>').join(''));
 if(profile)s+='<p>Z mostra quantos desvios-padrão a medida se afasta da média do perfil relativo.</p>';if(sum.length)s+='<h3>Comparações</h3>'+tbl(['Par','Razão','IC 95%','q ajustado'],sum.map(t=>'<tr><td class="left">'+t[2]+'</td><td class="left">'+f(t[4],2)+'</td><td>'+f(t[5],2)+' – '+f(t[6],2)+'</td><td>'+esc(qval(t[7]))+'</td></tr>').join(''));
 else s+='<p>Sem teste diferencial neste painel. Exige origem vegetal e perfil relativo em pelo menos duas amostras de cada condição.</p>';
 showDrawer('Proteína · '+id,s+annotations([id]))
}
function showGroup(id,cl){
 const g=cl?E[id]:G[id],accs=g[cl?6:13].split(', ');
 let s='<h2>'+esc(g[2])+'</h2><p>'+g[1]+' · Anotação de referência</p><div class="nums">'+metric(g[3],'Acessos')+metric(g[4],'Peptídeos')+metric(0,'Únicos no grupo')+'</div>';
 if(!cl)s+='<p>Cobertura de '+pct(g[9])+' na sequência de referência '+esc(g[8])+'.</p><h3>Intensidade normalizada do grupo</h3>'+bars(g.slice(10,13))+'<p>O sinal é compartilhado entre os candidatos. '+(g[6]?'Há evidência exclusiva fora deste grupo para '+g[6]+' membro(s).':'Nenhum dos candidatos tem sequência exclusiva no estudo.')+'</p>';
 if(!cl){const rs=D.gdet[id];s+='<h3>Peptídeos por réplica biológica</h3>'+tbl(['Tratamento','1ª amostra','2ª amostra','3ª amostra'],T.map((t,i)=>'<tr><td class="left">'+t+'</td>'+rs.slice(i*3,i*3+3).map((v,j)=>'<td style="text-align:right">'+samples[i*3+j]+' · '+v+'</td>').join('')+'</tr>').join(''))}s+='<h3>Acessos compatíveis</h3>'+tbl(['Acesso','Nome e gene',cl?'Único fora':'Evidência no estudo'],accs.map(a=>'<tr><td class="left"><a target="_blank" rel="noopener noreferrer" class="id" href="https://www.uniprot.org/uniprotkb/'+a+'/entry">'+a+' ↗</a></td><td class="name">'+esc(D.gnames[a][0])+'<br><small>'+esc(D.gnames[a][1])+'</small></td><td>'+(prot[a]?'<button class="bare" data-open="p'+a+'">Ver acesso</button>':!cl&&classesPorAcesso[a]?'<button class="bare" data-open="e'+classesPorAcesso[a]+'">Classe '+classesPorAcesso[a]+' ↗</button>':cl?'Não':'Sem exclusivo')+'</td></tr>').join(''));
 if(cl)s+='<h3>Sequências compatíveis em todo o estudo</h3><p class="sequence">'+esc(g[7])+'</p><p>Na comparação, I foi substituída por L.</p>';
 else s+='<h3>Peptídeos atribuídos ao grupo</h3><p>Réplicas biológicas com cada sequência.</p>'+tbl(['Sequência','B','A','C'],D.gpeps[id].map(x=>'<tr><td class="left sequence">'+esc(x[0])+'</td>'+columns(x.slice(1),v=>v+'/3')+'</tr>').join(''));
 showDrawer((cl?'Classe ':'Grupo ')+id,s+annotations(accs,true))
}

function method(){
 const items=[
 ['Amostras e tratamentos','Raízes de trigo CD104 aos 21 dias, em meio sem sacarose. B recebeu nitrogênio. A e C ficaram sem nitrogênio no meio. Apenas C recebeu H. seropedicae SmR1. Há três réplicas biológicas independentes por tratamento e duas medições técnicas por réplica.'],
 ['O que comparar','A / B mostra a retirada de N. C / A compara a inoculação no meio sem N. C / B compara dois tratamentos em que mudam tanto a oferta de N quanto a inoculação. O conjunto não inclui plantas inoculadas com N.'],
 ['Origem e identificação','O painel usa a contraprova ampliada. A referência inclui proteínas revisadas de Triticeae, trigo Chinese Spring, SmR1 e contaminantes. As sequências completas idênticas foram agrupadas. A aba Revisado mantém a busca com o banco vegetal restrito. As duas buscas usam os mesmos 18 arquivos.'],
 ['Critério de um peptídeo único','A sequência deve ocorrer em apenas um acesso da referência ampliada sem redundâncias, considerando I e L indistinguíveis. Cargas e modificações não geram novos peptídeos. Aplicamos q ≤ 1% em espectro, peptídeo e conjunto de acessos. Isso não estabelece 1% de erro específico para a bactéria.'],
 ['Venn e cobertura','A região identifica os tratamentos que atingiram o mínimo de réplicas com ao menos um peptídeo exclusivo. Abaixo do critério não significa ausência. A cobertura conta a união das posições identificadas no acesso, inclusive as compartilhadas entre proteínas da mesma origem.'],
 ['Grupos sem exclusivos','Há 4.394 listas vegetais com vários candidatos e nenhum peptídeo único dentro da lista. Em 991 delas há identificação de algum membro por outra sequência. As 3.403 restantes não têm esse apoio. Os grupos se sobrepõem e não devem ser somados como proteínas. O filtro de acesso isolado permite revisar os casos ambíguos após equiparar I e L.'],
 ['Acessos indistinguíveis','O painel de classes reúne os acessos da busca que contêm exatamente as mesmas sequências observadas no estudo inteiro. No trigo são 2.475 classes com 9.775 acessos. A lista de um grupo considera só suas próprias sequências, portanto os totais podem diferir.'],
 ['Intensidade e área','A área monoisotópica foi integrada onde ocorreu a fragmentação, com tolerância de 5 ppm e verificação de M+1. O fator de correção por injeção foi obtido de peptídeos vegetais frequentes. Proteínas individuais usam apenas sequências exclusivas. Nos grupos, a área vem dos peptídeos atribuídos ao grupo.'],
 ['Réplicas e normalização','Após a correção, as medições técnicas foram combinadas pela média em log2 por forma e carga. Foram calculadas medianas por sequência e proteína, depois a média geométrica das réplicas disponíveis. Valores ausentes não receberam zero. A intensidade serve para comparar a mesma proteína entre tratamentos.'],
 ['Perfis relativos','Para limitar o efeito de peptídeos diferentes entre amostras, cada forma e carga com área em três ou mais amostras foi centrada pela mediana em log2. As medianas por sequência e acesso definem o perfil. As razões estimadas pelo modelo usam esses perfis e podem diferir da divisão simples das áreas.'],
 ['PCA e mapa de calor','A PCA utilizou os 139 perfis vegetais completos centrados, sem escalonamento. Cada ponto representa uma amostra biológica. Pontos próximos indicam perfis semelhantes nos componentes exibidos. O mapa usa o valor Z por proteína. A seleção de 24 linhas prioriza o desvio-padrão dos perfis antes da padronização, sem escolher pelo valor de q.'],
 ['Comparações estatísticas','O modelo de um fator com variância moderada incluiu 187 proteínas vegetais com perfil em duas ou três amostras de cada tratamento. O q global corrige 187 testes F. O q dos pares corrige os 561 testes de contraste pelo método de Benjamini–Hochberg. Os intervalos de 95% não têm ajuste simultâneo.'],
 ['Limitações experimentais','Todas as injeções de C precederam as demais. A ordem de aquisição pode influenciar as diferenças. A quantificação entre injeções apresentou discordância em alguns pares. Esta página mostra a verificação de área local. Identificar uma proteína não demonstra atividade de fixação nem transferência de N ao trigo.'],
 ['GO e KEGG','Os três eixos de Gene Ontology vieram do UniProt 2026_04. O resumo usa GO Slim plant e prokaryote com relações is_a e part_of dentro de cada eixo, na ontologia de 26/07/2026. A localização é uma anotação. Não houve medição subcelular. As vias KEGG usam a espécie da referência. Cinco dos 502 acessos vegetais são representados por sequências de cevada. Isso não identifica cevada nas raízes.'],['Enriquecimento exploratório','Teste exato de Fisher unilateral sobre as 187 proteínas vegetais comparáveis. 89 categorias de GO, GO Slim e KEGG com 5 a 182 membros, três contrastes e duas direções. Correção BH conjunta para os 534 testes. Proteínas, classes e termos podem ser correlacionados.'],['Rastreabilidade','A versão do UniProt foi 2026_04. O banco revisado foi reconstruído. A referência Chinese Spring pode diferir de CD104. Houve relato de exposição das raízes à luz ou de esverdeamento. As listas e os arquivos de apresentação estão disponíveis em Baixar dados.']
 ];
 root.innerHTML=heading('Como ler os dados','Critérios de inclusão, medidas e limites da comparação.')+'<div class="copygrid">'+items.map(([h,t])=>'<section class="panel pad"><h2>'+h+'</h2><p>'+t+'</p></section>').join('')+'</div>'
}
// Desktop and touch navigation share the same destinations and scientific grouping.
const sections=[
 ['inicio','Visão geral','Início',['inicio']],
 ['proteinas','Proteínas','Proteínas',['proteinas','grupos','funcoes']],
 ['pares','Comparações','Comparar',['pares','venn','mapa']],
 ['sinais','Interpretação','Achados',['sinais','cenas']],
 ['metodo','Método','Método',['metodo']]
];
const routeLabels={...presets,inicio:'Visão geral',proteinas:'Proteínas',grupos:'Grupos de proteínas',funcoes:'GO e KEGG',pares:'Contrastes',venn:'Diagrama de Venn',sinais:'Achados',cenas:'Cenários animados',metodo:'Método e critérios'};
function icon(key){
 const paths={
  inicio:'<rect x="3" y="3" width="7" height="8" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="3" y="15" width="7" height="6" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/>',
  proteinas:'<circle cx="6" cy="14" r="3"/><circle cx="12" cy="5" r="2.6"/><circle cx="18" cy="15" r="3.5"/><path d="m7.7 11.4 3-4.2m2.7.1 2.8 4.6M9 14.5h5.5"/>',
  pares:'<path d="M3 20h18M6 16v-6m6 6V4m6 12V7" stroke-width="2.3"/>',
  sinais:'<path d="m3 15 5-6 5 4 7-9M15 4h5v5M3 20h18"/>',
  metodo:'<rect x="5" y="4" width="14" height="17" rx="2"/><rect x="9" y="2" width="6" height="4" rx="1"/><path d="M9 11h6m-6 4h4"/>',
  all:'<path d="M8 5h13M8 12h13M8 19h13M3 5h.5M3 12h.5M3 19h.5"/>',
  chevron:'<path d="m6 9 6 6 6-6"/>'
 };
 return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'+paths[key]+'</svg>'
}
function navigation(){
 if(page==='inicio'||page==='metodo')delete document.body.dataset.section;else document.body.dataset.section=page;
 const group=sections.find(x=>x[3].includes(page));
 const item=(key,name)=>'<a href="#'+key+'"'+(page===key?' aria-current="page"':'')+'>'+name+'</a>';
 const nav=$('#nav');
 nav.innerHTML=sections.map(([k,t,short,children])=>'<div class="navUnit '+(group[0]===k?'current':'')+'" data-family="'+k+'"><a href="#'+k+'"'+(page===k?' aria-current="page"':'')+'>'+icon(k)+'<span class="wideLabel">'+t+'</span><span class="shortLabel">'+short+'</span></a>'+
 (children.length<2?'':'<button type="button" aria-label="Abrir submenu de '+t+'" aria-controls="sub-'+k+'" aria-expanded="false">'+icon('chevron')+'</button><div id="sub-'+k+'" class="navList">'+children.map(key=>item(key,routeLabels[key])).join('')+'</div>')+'</div>').join('')+
 '<button type="button" id="allPages" aria-haspopup="dialog" class="'+(page==='metodo'?'selected':'')+'">'+icon('all')+'Menu</button>';
 $('#allPages').onclick=()=>showDrawer('Navegar pelo estudo','<div class="siteIndex">'+sections.map(([k,t,short,children])=>'<section>'+(children.length>1?'<h3>'+t+'</h3>':'')+children.map(key=>item(key,routeLabels[key])).join('')+'</section>').join('')+$('.authorship').outerHTML+'</div>');
 root.querySelector('.heading')?.insertAdjacentHTML('afterend',group[3].length>1?'<div class="contextNav" role="navigation" aria-label="'+group[1]+'">'+group[3].map(key=>item(key,routeLabels[key])).join('')+'</div>':'');
}
function closeMenus(){
 for(const el of document.querySelectorAll('.navUnit button[aria-expanded="true"]'))el.setAttribute('aria-expanded','false');
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('.navUnit button'),open=btn?.getAttribute('aria-expanded')==='true';
 closeMenus();
 if(btn&&!open)btn.setAttribute('aria-expanded','true');
 const link=e.target.closest('a[href^="#"]');
 if(link&&link.hash==='#'+page){
  if(drawer.open)drawer.close();
  window.scrollTo({top:0,behavior:reduce?'instant':'smooth'})
 }
});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){
  const btn=$('.navUnit button[aria-expanded="true"]');
  if(btn){closeMenus();btn.focus()}
 }
});
document.addEventListener('focusin',e=>{if(!e.target.closest('.navUnit:has(button[aria-expanded=true])'))closeMenus()});
function visualTools(kind){
 const heat=kind==='heat';
 return '<div class="touchOnly"><span>'+(heat?'Nove amostras · valor Z':'Toque em um ponto')+'</span><button type="button" data-zoom="'+kind+'" aria-pressed="false">'+(heat?'Mostrar valores':'Ampliar gráfico')+'</button></div>'
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('[data-zoom]');
 if(!btn)return;
 const heat=btn.dataset.zoom==='heat';
 const area=btn.parentElement.nextElementSibling,expanded=area.classList.toggle(heat?'detailed':'zoomed');
 btn.setAttribute('aria-pressed',String(expanded));
 btn.textContent=heat?(expanded?'Ver todas':'Mostrar valores'):(expanded?'Ajustar gráfico':'Ampliar gráfico');
 btn.previousElementSibling.textContent=expanded?'Deslize para os lados':heat?'Nove amostras · valor Z':'Toque em um ponto';
 area.scrollLeft=(!heat&&expanded)?(area.scrollWidth-area.clientWidth)/2:0;
});
function labelRecords(){
 const table=$('#results table:not(.hm)');if(!table)return;
 table.classList.add('records');
 const headers=[...table.tHead.rows[0].cells].map(c=>c.textContent);
 for(const row of table.tBodies[0].rows)for(const cell of row.cells)cell.dataset.column=headers[cell.cellIndex]
}

function view(scroll=true){
 cancelAnimationFrame(tick);tool({});
 if(page==='inicio')overview();else if(page==='metodo')method();else if(page==='funcoes')functionsView();else if(page==='sinais')insights();else if(page==='cenas')scenarios();else listView();
 navigation();if(scroll)scrollTo(0,0)
}
function route(){
 page=location.hash.slice(1);if(!Object.hasOwn(presets,page))page='inicio';query='';rowsLimit=75;org=nextOrg;nextOrg='Planta';if(drawer.open)drawer.close();view()
}
function selectVenn(k){
 region=k;query='';rowsLimit=75;
 if(page!=='venn')location.hash='venn';else view(false)
}
function action(e){
 const el=e.target.closest('[data-open],[data-act],[data-reg]');
 if(!el)return;
 tool(e);
 if(el.dataset.open){let code=el.dataset.open;let id=code.slice(1);if(code[0]==='p')showProtein(id);else showGroup(id,code[0]==='e');return}
 if(el.dataset.reg){selectVenn(el.dataset.reg);return}
 let [op,val]=el.dataset.act.split(':');
 switch(op){
 case 'go':location.hash=val;return;case 'metric':if(val==='zero'){kind='zero';mode='lista';location.hash='grupos'}else if(val==='pares'){sig=false;location.hash='pares'}else{nextOrg=val==='bacteria'?'SmR1':'Planta';location.hash='proteinas'}return;
 case 'close':drawer.close();return;
 case 'file':case 'vennpdf':{let file=val||'Venn_com_identidades.pdf';let raw=atob(D.anexos[file]);let arr=new Uint8Array(raw.length);for(let i=0;i<arr.length;i++)arr[i]=raw.charCodeAt(i);let url=URL.createObjectURL(new Blob([arr],{type:file.endsWith('.pdf')?'application/pdf':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}));save(url,file);setTimeout(()=>URL.revokeObjectURL(url),10000);return}
 case 'csv':download();return;
 case 'viewIDs':$('.vennsplit .panel:last-child').scrollIntoView({behavior:reduce?'instant':'smooth',block:'start'});return;
 case 'outside':selectVenn('Fora');return;
 case 'how':how=val;break;
 case 'lim':lim=Number(val);if(region==='Fora'&&lim===1)region='B+A+C';break;
 case 'org':org=val;break;
 case 'pair':pair=Number(val);break;
 case 'mode':mode=val;break;
 case 'more':{let prev=$('#results .tablebox').scrollTop;rowsLimit+=100;refresh();$('#results .tablebox').scrollTop=prev;return}
 default:return
 }
 query='';rowsLimit=75;view(false)
}
document.addEventListener('click',e=>{
 if(e.target===drawer&&e.clientX<drawer.getBoundingClientRect().left){drawer.close();return}
 if(e.target.id==='vsvg'||e.target.closest('#vsvg circle')){
    const svg=$('#vsvg');let p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
    let k=[[140,139],[280,139],[210,258]].map(([x,y],i)=>Math.hypot(p.x-x,p.y-y)<=119?T[i]:'').filter(Boolean).join('+');
    if(k)selectVenn(k);return
 }
 action(e)
});
document.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)&&e.target.matches('tr[data-open],g[data-reg]')){e.preventDefault();action(e)}});
document.addEventListener('pointermove',e=>{if(e.target.hasAttribute('data-info'))tool(e,esc(e.target.dataset.info));else if(e.target.id!=='space')tool(e)});
/* adicionais */ addEventListener('hashchange',route);route();
