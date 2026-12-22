const FN=D.fn, labels=['Função molecular','Processo biológico','Componente celular','Função molecular','Processo biológico','Componente celular','Ortologia KEGG','Vias KEGG'];
let axis=4,scope='p',sel='',minrep=2,findterm='',family='',focusSet=null;
const locTitle=k=>k==='-'?'Sem categoria neste nível':(FN.pt[k]||FN.names[k]||k);
const linkout=(url,txt)=>'<a class="goid" rel="noopener noreferrer" target="_blank" href="'+url+'">'+esc(txt)+' ↗</a>';
const goid=k=>k==='-'?'':linkout(k.startsWith('GO:')?'https://www.ebi.ac.uk/QuickGO/term/'+k:'https://www.kegg.jp/entry/'+k,k);
const consensus=arr=>Array.from({length:8},(_,i)=>FN.r[arr[0]][i].filter(k=>arr.every(a=>FN.r[a][i].includes(k))));
function annotations(arr,multi=false){
 const v=multi?consensus(arr):FN.r[arr[0]];
 let out='<h3>'+(multi?'Anotações comuns aos candidatos':'Gene Ontology e KEGG')+'</h3>';
 if(multi)out+='<p>Interseção dos termos de todos os membros desta lista. Lacunas também podem indicar anotação incompleta.</p>';
 else out+='<p>'+esc(FN.species[v[10]])+(v[11]?' · EC '+esc(v[11]):'')+'</p>';
 for(let j of [0,1,2,6,7]){
   out+='<div class="terms"><b>'+labels[j]+'</b>'+(v[j].length?v[j].map(k=>'<div>'+goid(k)+' '+esc(locTitle(k))+'</div>').join(''):'<small>Sem '+(multi?'consenso':'anotação')+'</small>')+'</div>'
 }
 if(!multi&&v[8].length)out+='<p>Gene por '+esc(v[9])+' · '+v[8].map(goid).join(' ')+'</p>';
 return out
}
function jumpFunc(i,k,m,who='Planta',arr=null){
 axis=i;sel=k;scope=m;query='';findterm='';family='';focusSet=arr;
 if(page!=='funcoes'){nextOrg=who;location.hash='funcoes'}else{org=who;functionsView()}
}
function actbtn(data,lab,on=false){return '<button type="button" data-fn="'+data+'" aria-pressed="'+on+'" class="'+(on?'active':'')+'">'+lab+'</button>'}
function functionsView(){
 const plant=org==='Planta',multi=scope==='g',grouped=axis>=3&&axis<=5,idx=axis%3;
 let axes=[[3,'Função'],[4,'Processo'],[5,'Localização'],[7,'Vias KEGG'],[6,'Ortologia KO']];
 let people=multi?D.grupos.filter(r=>r[1]===org&&r[3]>1):D.proteinas.filter(r=>r[2]===org);
 let data=people.map(r=>{
    let ann=multi?consensus(r[13].split(', ')):FN.r[r[0]];
    let nums=multi?T.map((k,i)=>D.gdet[r[0]].slice(i*3,i*3+3).filter(x=>x>0).length):r.slice(12,15);
    return {key:r[0],title:r[multi?2:1],ann:ann[axis],nums,areas:r.slice(multi?10:4,multi?13:7),member:multi?r[3]:r[9]}
 });
 const bins=new Map();
 data.forEach(x=>{for(let k of x.ann.length?x.ann:['-']){if(!bins.has(k))bins.set(k,[]);bins.get(k).push(x)}});
 const groups=[...bins].sort((a,b)=>a[0]==='-'?1:b[0]==='-'?-1:b[1].length-a[1].length||a[0].localeCompare(b[0]));
 if(!bins.has(sel))sel=groups[0][0];
 const sets=[...new Set(groups.map(([k])=>FN.systems[k]).filter(Boolean))].sort();
 const isGO=axis<6;
 const goHint=['Atividade molecular anotada, como catálise ou transporte.','Conjunto de processos em que uma proteína pode participar.','Compartimento ou complexo anotado. A localização na raiz não foi medida.'];
 const lead=isGO?goHint[idx]:axis===6?'Proteínas reunidas pelo grupo de ortologia do gene de referência.':'Uma ligação ao mapa indica que o gene participa da anotação. Não comprova a atividade da via inteira.';
 const number=data.length-(bins.get('-')||[]).length;
 root.innerHTML=heading('Funções e vias biológicas',lead)+
 '<div class="options ftools"><div class="switch">'+axes.map(([i,t])=>actbtn('axis:'+i,t,i===axis||(isGO&&idx===i-3))).join('')+'</div><div class="switch">'+actbtn('org:Planta','Vegetais',plant)+actbtn('org:SmR1','SmR1',!plant)+'</div><div class="switch">'+actbtn('scope:p','Proteínas',!multi)+actbtn('scope:g','Grupos sem exclusivos',multi)+'</div></div>'+
 '<div class="funbar"><div><span class="accent">'+f(number)+' de '+f(data.length)+'</span> '+(multi?'grupos com consenso':'proteínas classificadas')+' · '+(isGO?grouped?'GO Slim':'GO específico':labels[axis])+'</div><div class="controls">'+actbtn('wheat','N na planta')+actbtn('nif','N em SmR1')+actbtn('categories','Resumo CSV ↓')+'</div></div>'+
 '<div class="labgrid"><section class="panel">'+box(labels[axis],multi?'Só entram os termos comuns a todos os candidatos.':'Uma proteína pode participar de várias categorias.',isGO?actbtn('depth',grouped?'Termos específicos':'Ver GO Slim'):'')+
 '<div class="options in"><input type="search" class="search" id="term" value="'+esc(findterm)+'" placeholder="Pesquisar termo ou código" aria-label="Pesquisar categoria">'+(axis===7?'<select id="families" aria-label="Sistema KEGG"><option value="">Todos os sistemas KEGG</option>'+sets.map(s=>'<option '+(family===s?'selected':'')+'>'+esc(s)+'</option>').join('')+'</select>':'')+'</div><div id="bins"></div></section>'+
 '<section class="panel" id="focus"></section></div><p>As colunas B, A e C contam amostras biológicas com pelo menos um peptídeo '+(multi?'do grupo. As listas podem compartilhar candidatos.':'exclusivo. As contagens incluem proteínas com identificação em uma única amostra.')+' A área normalizada está na ficha de cada linha.</p>'+
 '<p>Links de referência · '+linkout('https://geneontology.org/docs/go-subset-guide/','GO Slim')+' · '+linkout('https://www.kegg.jp/kegg/pathway.html','KEGG PATHWAY')+' · '+linkout('https://www.uniprot.org/','UniProt')+'</p>';
 const counts=v=>T.map((_,j)=>v.filter(x=>x.nums[j]>=minrep).length);
 function filters(){
   const options=groups.filter(([k])=>(!family||FN.systems[k]===family)&&fmt(k+' '+locTitle(k)+' '+(FN.names[k]||'')).includes(fmt(findterm.trim())));
   if(!options.some(x=>x[0]===sel))sel=options[0]?.[0]||'';
   const max=options[0]?.[1].length||1;
   $('#bins').innerHTML=options.map(([k,v])=>'<button class="termrow '+(k===sel?'picked':'')+'" data-cat="'+k+'"><span>'+esc(locTitle(k))+'<small>'+k+'</small></span><b>'+f(v.length)+'</b><i style="width:'+Math.min(100,100*v.length/max)+'%"></i></button>').join('')||empty;
   const current=$('#bins .picked');if(current)$('#bins').scrollTop=Math.max(0,current.offsetTop-62);
   detail()
 }
 function detail(){
   if(!sel){$('#focus').innerHTML=empty;return}
   const ar=bins.get(sel), c=counts(ar);
   $('#focus').innerHTML=box(esc(locTitle(sel)),goid(sel)+' '+esc(FN.systems[sel]||'')+' · '+f(ar.length)+(multi?' grupos':' proteínas'),button('csv','Lista CSV ↓'))+
   '<div class="options in"><small>Presença por tratamento</small><div class="switch">'+[2,1].map(n=>actbtn('min:'+n,'≥ '+n+' de 3',minrep===n)).join('')+'</div></div><div class="fstats">'+T.map((t,j)=>'<div class="'+t.toLowerCase()+'"><b>'+t+' · '+label[j]+'</b><strong>'+c[j]+'</strong><i style="width:'+100*c[j]/ar.length+'%"></i></div>').join('')+'</div>'+
   '<div class="options in">'+search(multi?'Grupo, nome ou acesso':'Acesso, nome, gene ou peptídeo')+'<small id="nShown"></small></div><div id="results"></div>';
   function detailRows(){
    const v=ar.filter(x=>multi?hit(G[x.key].join(' ')):matchProtein(x.key));
    const head=[multi?'Grupo':'Acesso','Proteína de referência',multi?'Membros':'Únicos','B','A','C'];
    csvHead=['Código','Categoria',...head,'B norm.','A norm.','C norm.'];
    csvRows=v.map(x=>[sel,locTitle(sel),x.key,x.title,x.member,...x.nums,...x.areas]);
    $('#nShown').textContent=f(v.length)+' registros';
    $('#results').innerHTML=v.length?tbl(head,v.map(x=>clickrow((multi?'g':'p')+x.key,idcell(x.key)+'<td class="name">'+esc(x.title)+'</td><td>'+x.member+'</td>'+columns(x.nums,n=>n+'/3'))).join('')):empty;labelRecords();
   }
   $('#query').oninput=e=>{query=e.target.value;detailRows()};detailRows()
 }
 $('#term').oninput=e=>{findterm=e.target.value;query='';filters()};
 if($('#families'))$('#families').onchange=e=>{family=e.target.value;query='';filters()};
 $('#bins').onclick=e=>{const target=e.target.closest('[data-cat]');if(!target)return;sel=target.dataset.cat;query='';$('#bins .picked')?.classList.remove('picked');target.classList.add('picked');detail();if(innerWidth<910)$('#focus').scrollIntoView({block:'start'})};
 root.querySelector('[data-fn="categories"]').onclick=()=>{
 const old=[csvHead,csvRows];csvHead=['Origem','Eixo','Código','Grupo','Total',...T.map(t=>t+' ≥ '+minrep+'/3')];csvRows=groups.map(([k,v])=>[org,labels[axis],k,locTitle(k),v.length,...counts(v)]);download();[csvHead,csvRows]=old};
 filters()
}
function insights(){
 let buttons=arr=>arr.map(([key,name])=>'<button data-open="'+key+'">'+name+' ↗</button>').join('');
 let card=(n,title,content,extra)=>'<section class="panel pad clue"><div class="eyebrow">'+n+'</div><h2>'+title+'</h2><p>'+content+'</p><div class="signals">'+extra+'</div></section>';
 root.innerHTML=heading('O que muda com a inoculação?','As pistas abaixo são exploratórias. Cada botão abre os dados que sustentam a hipótese.')+
 '<div class="copygrid">'+
 card('01  /  DESTINO DO N','A bactéria também pode usar o amônio','Junto com NifH, NifD e NifK, apareceram GlnA, GlnK e AmtB nas três amostras de C. As duas buscas coincidem em 13, 4 e 4 sequências exclusivas, respectivamente, para estas três últimas. O sinal é compatível com assimilação e controle do nitrogênio pela própria bactéria. A direção da troca com a raiz permanece em aberto.',buttons([['pD8J142','GlnA'],['pD8ITX3','GlnK'],['pD8ITX4','AmtB']])+actbtn('nif','Via de N'))+
 card('02  /  CARBOIDRATOS','A resposta da raiz também envolve carbono','Entre as 19 proteínas comparáveis do metabolismo de carboidratos, 12 foram mais abundantes em C que em A. Nas outras 168, foram 34. A mediana das razões em escala log₂, reconvertida, foi 1,67× no grupo. A direção persistiu com dois ou mais peptídeos únicos. O sinal não identifica a origem do carbono.',actbtn('sugar','Ver as 19')+buttons([['pQ7DLM1','β-glucanase'],['pA0A9R1JXA9','Glucanase']]))+
 card('03  /  ESTRESSE OXIDATIVO','Peroxidases seguem direções diferentes','Sem N e sem inoculação, 10 de 18 proteínas da resposta ao estresse oxidativo ficaram mais abundantes do que em B. Com a inoculação, uma peroxidase da parede caiu para 0,58× o valor de A e uma extracelular subiu para 1,49×. A abundância dessas proteínas não mede a concentração de peróxido.',actbtn('stress','Ver as 18')+buttons([['pA0A3B6B8R9','Parede'],['pA0ACM8PZS2','Extracelular']]))+
 card('04  /  RESERVA BACTERIANA','Carbono armazenado como PHB?','Nas três amostras de C apareceram PhaP1, proteína associada a grânulos, e proteínas ligadas à síntese de poli-hidroxibutirato. A sintase PhbC tem suporte mais fraco, com uma sequência exclusiva em duas amostras. O polímero não foi medido. '+linkout('https://pubmed.ncbi.nlm.nih.gov/26801330/','Estudo em raízes de trigo'),buttons([['pD8IQP1','PhaP1'],['pD8IVY4','PhbA'],['pD8J0D0','PhbB'],['pD8J0D1','PhbC']]))+
 card('05  /  PERFIS VEGETAIS','C tem características próprias','Entre as 187 proteínas comparadas, 19 foram mais abundantes em C do que em A e B, e 6 foram menores nos dois contrastes, com q < 0,05 em cada par. A posição global das amostras depende do modo de quantificação. Todas as medições de C vieram primeiro, o que limita a atribuição causal.',actbtn('above','19 maiores')+actbtn('below','6 menores'))+
 card('06  /  CONFIANÇA','Entenda a força do sinal','O enriquecimento de carboidratos em C/A e de estresse oxidativo em A/B teve q = 0,036 após 534 testes. Termos que compartilham proteínas não são evidências independentes. Com perfis completos, permutar as seis amostras de cada par dá p bilateral de 0,10 para a mediana de cada conjunto. Esse segundo teste considera as raízes como unidades e tem baixa resolução com n = 3.',actbtn('fisher','534 testes ↓')+actbtn('check','Validação'))+
 '</div><section class="panel below">'+box('Identificação nas duas buscas','Cada sequência deve coincidir no mesmo espectro. Os valores de C1, C2 e C4 contam sequências distintas.',actbtn('hits','139 espectros Nif ↓'))+'<div class="options in"><small>A busca com Triticeae revisadas e a ampliada usam os mesmos arquivos. A coincidência não equivale a uma repetição biológica independente.</small></div>'+
 tbl(['Acesso','Gene ou locus','Comuns','Espectros','C1','C2','C4','Espectros em A ou B'],D.bact.map(x=>clickrow('p'+x[0],idcell(x[0])+'<td class="left">'+x[1]+'</td>'+[4,3,5,6,7,8].map(i=>'<td>'+x[i]+'</td>').join(''))).join(''))+'</section>'
}
function evidenceList(what){
 let codes=what==='stress'?'GO:0006979':'GO:0005975';
 let title=what==='above'?'C acima de ambos':what==='below'?'C abaixo de ambos':locTitle(codes);
 let ids=['above','below'].includes(what)?D.patterns.filter(x=>x[2]===title).map(x=>x[0]):D.tests.find(x=>x[3]===codes&&x[2]===(what==='stress'?'BP':'Slim BP'))[13].split(', ');
 let rows=ids.map(a=>[a,prot[a][1],...['A / B','C / A','C / B'].flatMap(k=>{let x=D.contrastes.find(t=>t[0]===a&&t[2]===k);return [x[4],x[7]]})]);
 csvHead=['Acesso','Proteína','A/B','q A/B','C/A','q C/A','C/B','q C/B'];csvRows=rows;
 showDrawer(title,'<p>Razões de abundância entre tratamentos. Em destaque, razões com q &lt; 0,05 no modelo original.</p><div class="options">'+button('csv','Lista CSV ↓')+'</div>'+tbl(['Acesso','Proteína','A/B','C/A','C/B'],rows.map(x=>clickrow('p'+x[0],idcell(x[0])+'<td class="name">'+esc(x[1])+'</td>'+[2,4,6].map(i=>'<td class="'+(x[i+1]<.05?'accent':'')+'">'+f(x[i],2)+'</td>').join(''))).join('')))
}
document.addEventListener('click',e=>{
 let a=e.target.closest('[data-fn]');if(!a)return;let [op,v]=a.dataset.fn.split(':');
 if(op==='categories')return;
 if(op==='wheat'||op==='nif'){jumpFunc(7,'map00910',op==='nif'?'p':'g',op==='nif'?'SmR1':'Planta');return}
 if(['above','below','stress','sugar'].includes(op)){evidenceList(op);return}
 if(op==='hits'||op==='fisher'){
 csvHead=op==='hits'?Object.keys(D.hits[0]):['Par','Direção','Eixo','Código','Nome','Fundo','Alteradas','Categoria','Interseção','p','q BH','Mediana log2 FC','Alteradas na categoria','Todas na categoria'];
 csvRows=op==='hits'?D.hits.map(Object.values):D.tests;download();return}
 if(op==='check'){showDrawer('Validação computacional','<h2>Como conferir o estudo</h2><p>O pacote de validação acompanha a página na pasta do projeto. Compare o SHA-256 do arquivo e rode o verificador na pasta extraída.</p><h3>O que foi recontado</h3><p>18 medições, três filtros de identificação, exclusividade no FASTA, cobertura e áreas normalizadas, regiões do Venn, razões e ajuste de múltiplos testes.</p><h3>Nitrogenase</h3><p>Os picos de 181 espectros candidatos foram preservados. Nas duas buscas, 139 espectros atendem aos critérios de fragmentação e sinal isotópico, com 22 sequências exclusivas.</p><h3>Limite</h3><p>Concordância de cálculo não é validação biológica independente. Estes dados não medem o fluxo de nitrogênio nem a atividade da enzima.</p>');return}
 if(op==='axis')axis=+v;else if(op==='depth')axis=axis<3?axis+3:axis-3;else if(op==='org')org=v;else if(op==='scope')scope=v;else if(op==='min')minrep=+v;else return;
 if(op!=='min'){sel='';query='';findterm='';family=''}functionsView()
})

