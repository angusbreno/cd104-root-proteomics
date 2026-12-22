// Roteiro didático da CD104. Contagens, razões e listas vêm do mesmo conjunto do painel.
let scene=0;
function scenarios(){
 const b=C(D.bact),patterns=C(D.patterns), checks=D.checks;
 const count=(k)=>+b[k][4],rep=k=>b[k].slice(5,8).filter(x=>+x>0).length;
 const via=checks['11_grupos_vegetais_map00910'];
 const nifs=['D8IZK5','D8IZK4','D8IZK3'],seqN=nifs.reduce((s,k)=>s+count(k),0);
 const carb=D.tests.find(t=>t[3]==='GO:0005975'&&t[2]==='Slim BP'&&t[0]==='C_A'&&t[1]==='maior');
 const redox=D.tests.find(t=>t[3]==='GO:0006979'&&t[2]==='BP'&&t[0]==='A_B'&&t[1]==='maior');
 const up=D.patterns.filter(x=>x[2]==='C acima de ambos').length,down=D.patterns.filter(x=>x[2]==='C abaixo de ambos').length;
 const ratio=(a,i=5)=>f(2**Number(patterns[a][i]),2)+'×';
 const p=(id,title)=>'<button data-open="p'+id+'">'+title+' ↗</button>',g=(id,title)=>'<button data-open="g'+id+'">'+title+' ↗</button>';
 const sets=(id,title)=>'<button data-fn="'+id+'">'+title+' ↗</button>';
 const step=(nav,type,title,story,number,caption,links,art)=>({nav,type,title,story,number,caption,links,art});
 const summary=D.perfilC, selected=summary.rows;
 const pk=selected.find(r=>r.id==='T0349'),asp=selected.find(r=>r.id==='T2399');
 const hi=selected.filter(r=>r.direction===1).length,lo=selected.length-hi,perfect=selected.filter(r=>r.separated).length;
 const range=(row,i)=>{const nums=row.records.map(r=>r[i]);return f(Math.min(...nums),2)+'–'+f(Math.max(...nums),2)+'×'};
 const see='<button data-profile>Ver os '+selected.length+' conjuntos ↗</button>';
 const pdc=summary.fermentation.find(r=>r.id==='T2790');
 const litBtn='<button data-lit>Literatura ↗</button>',ferBtn='<button data-fer>Comparações ↗</button>';
 const story=[
 {name:'O achado',area:'Raiz · três quantificações',parts:[
 step('O padrão','Evidência','Um perfil próprio nas raízes inoculadas','Aos 21 dias, '+hi+' conjuntos de proteínas ficaram acima dos dois controles e '+lo+' abaixo. Dois dos mais bem sustentados ligam a resposta da raiz ao metabolismo do carbono e dos aminoácidos.',selected.length+' de '+summary.total,'Conjuntos com a mesma direção e q < 0,05 em C/A e C/B nas três quantificações das mesmas amostras. A ordem de medição pode influenciar o resultado.',see+litBtn,'discovery'),
 step('As nove amostras','Evidência','O padrão se repete nas três amostras de C','Para piruvato quinase e aspartato aminotransferase, até a menor abundância de C supera a maior dos seis controles nas três quantificações. Os pontos mostram a integração local.',range(pk,1)+' e '+range(asp,1),'Faixas de C/A entre métodos, respectivamente. Os peptídeos compartilhados identificam conjuntos de proteínas. A forma individual permanece incerta.',g('T0349','Piruvato quinase')+g('T2399','AspAT')+see,'individuals'),
 step('O que sugere','Hipótese','Carbono e nitrogênio podem ser redistribuídos juntos','A piruvato quinase participa da produção de piruvato e ATP. A aspartato aminotransferase transfere grupos amino entre moléculas. Uma resposta conjunta poderia alterar a produção de aminoácidos na raiz.','E o N novo?','Uma planta também pode redistribuir N já disponível. As abundâncias não medem a velocidade das reações ou a entrada de N atmosférico.',g('T0349','Piruvato quinase')+g('T2399','AspAT'),'bridge')]},
 {name:'N em SmR1',area:'Bactéria · condição C',parts:[
 step('Nitrogenase','Evidência','Três componentes da nitrogenase','NifH, NifD e NifK apareceram nas três amostras inoculadas. Contamos as sequências reconhecidas pelas duas buscas no mesmo espectro.',seqN+' sequências',D.hits.length+' espectros concordantes. A detecção dos componentes ainda deixa em aberto a atividade da enzima.',nifs.map((k,i)=>p(k,['NifH','NifD','NifK'][i])).join(''),'nif'),
 step('Assimilação','Evidência','A própria bactéria pode usar amônio','AmtB está associado ao transporte de amônio, GlnK à regulação e GlnA à incorporação de amônio em glutamina. Os três apareceram em C1, C2 e C4.',[count('D8ITX4'),count('D8ITX3'),count('D8J142')].join(' · '),'Peptídeos exclusivos concordantes de AmtB, GlnK e GlnA, respectivamente. Uma sequência pode aparecer em várias réplicas.',p('D8ITX4','AmtB')+p('D8ITX3','GlnK')+p('D8J142','GlnA'),'gln'),
 step('Retenção','Hipótese','O N poderia ficar em SmR1','Se a nitrogenase estiver ativa, parte do nitrogênio reduzido pode ser incorporada à biomassa da própria bactéria. GlnA também pode usar amônio de outras fontes.',rep('D8J142')+' de 3','Amostras inoculadas com GlnA nas duas buscas. Também é possível haver proteínas da nitrogenase sem fixação detectável.',p('D8J142','GlnA')+sets('nif','Via de N em SmR1'),'retain')]},
 {name:'N na raiz',area:'Planta · três tratamentos',parts:[
 step('N do meio','Evidência','A nitrito redutase distingue o controle','O grupo T4190 apareceu nas três amostras com N e ficou abaixo da detecção em A e C. Nesta comparação, as raízes inoculadas mantiveram o padrão observado sem N no meio.',via.length+' grupos','Na via KEGG do metabolismo de N, todos os candidatos de cada grupo compartilham a anotação. Os grupos podem se sobrepor.',g('T4190','Nitrito redutase')+sets('wheat','Ver os '+via.length+' grupos'),'nitrite'),
 step('Assimilação','Evidência','A raiz tem enzimas de assimilação','Os peptídeos apontam para glutamina sintetase (GS) e glutamato sintase (GOGAT). Essas enzimas participam da incorporação do amônio em aminoácidos.',G.T1949[3]+' e '+G.T0698[3]+' candidatos','Nos grupos de GS e GOGAT, os peptídeos são compartilhados. As formas individuais e a origem do N permanecem incertas.',g('T1949','GS vegetal')+g('T0698','GOGAT'),'gs'),
 step('Transferência','Hipótese','E se parte do N chegar à raiz?','A linha pontilhada ilustra uma transferência possível. A raiz também pode redistribuir N das reservas da semente. Os dois caminhos são compatíveis com as proteínas observadas.','¹⁵N₂','Um marcador isotópico poderia distinguir N de origem atmosférica do N já presente na planta, separando o sinal vegetal da biomassa bacteriana.',g('T2399','AspAT')+p('A0A3B5ZPT1','AlaAT'),'transfer')]},
 {name:'Carboidratos',area:'Planta · inoculação sem N',parts:[
 step('Resposta','Evidência','Mais enzimas ligadas a carboidratos','Entre as proteínas comparáveis do metabolismo de carboidratos, '+carb[8]+' ficaram mais abundantes em C do que em A. Nas outras '+(carb[5]-carb[7])+', foram '+(carb[6]-carb[8])+'.',carb[8]+' de '+carb[7],'Enriquecimento exploratório com q = '+f(+carb[10],3)+'. Uma mudança de abundância não mede a velocidade das reações.',sets('sugar','Ver as '+carb[7]+' proteínas'),'sugar'),
 step('Glucanases','Evidência','Duas glucanases chamam atenção','Na integração local, a razão C/A de Q7DLM1 foi '+ratio('Q7DLM1')+' e a de A0A9R1JXA9 foi '+ratio('A0A9R1JXA9')+'. A primeira teve valores em duas das três amostras de A e variou mais entre métodos.',ratio('A0A9R1JXA9'),'Razão C/A de A0A9R1JXA9. Há '+prot.A0A9R1JXA9[9]+' peptídeos exclusivos e medidas nas nove amostras.',p('Q7DLM1','Q7DLM1')+p('A0A9R1JXA9','A0A9R1JXA9'),'glycans'),
 step('Interpretação','Hipótese','Uma reorganização do carbono?','Ao omitir uma amostra por vez, a razão mediana C/A variou de 1,54 a 1,69. A raiz poderia estar mudando a mobilização de açúcares ou a renovação de componentes da parede.',f(2**(+carb[11]),2)+'×','Mediana dos log₂ de C/A reconvertida em razão. Com perfis completos, o teste bilateral de permutação da mediana deu p = 0,10.',sets('sugar','Dados do conjunto'),'carbon')]},
 {name:'Oxigênio',area:'Raiz e SmR1 · fermentação',parts:[
 step('Na raiz','Evidência','Há sinais ligados à fermentação','Em C, grupos de piruvato descarboxilase (PDC) e álcool desidrogenase (ADH) ficaram acima do controle com N. Em C/A, a direção se repetiu, mas a significância variou entre quantificações.',range(pdc,3),'Razão C/B da PDC nas três análises. Os dois grupos de ADH se sobrepõem e não contam como duas enzimas independentes.',g('T2790','PDC')+g('T2882','ADH')+ferBtn,'ferment'),
 step('Em SmR1','Evidência','A bactéria também tem desidrogenases','AdhA, uma álcool desidrogenase, e ExaC, uma acetaldeído desidrogenase, apareceram em C1, C2 e C4. O substrato efetivamente usado pela bactéria é desconhecido.',prot.D8J0S6[9]+' e '+prot.D8IS61[9]+' sequências','Peptídeos exclusivos de AdhA e ExaC na busca ampliada. Nesta etapa usamos a contagem de uma única busca.',p('D8J0S6','AdhA')+p('D8IS61','ExaC'),'adh'),
 step('Possível troca','Hipótese','E se o oxigênio for parte da história?','Em regiões com pouco O₂, a raiz poderia produzir etanol. Se liberado, ele poderia servir de fonte de carbono para SmR1. Outras fontes de carbono e outras respostas ao estresse continuam possíveis.','O₂ e etanol','Nenhum dos dois foi medido. É uma hipótese levantada em trabalhos com CD104, ainda sem demonstração da troca nestas raízes.',litBtn+ferBtn,'ethanol')]},
 {name:'Reserva de PHB',area:'Bactéria · condição C',parts:[
 step('Enzimas','Evidência','SmR1 tem proteínas ligadas à reserva de carbono','PhbA e PhbB apareceram nas três amostras inoculadas. Elas participam de etapas ligadas à formação de poli-hidroxibutirato, o PHB.',count('D8IVY4')+' e '+count('D8J0D0')+' sequências','Peptídeos exclusivos de PhbA e PhbB coincidentes nas duas buscas. As enzimas, por si só, não quantificam o polímero.',p('D8IVY4','PhbA')+p('D8J0D0','PhbB'),'phbAB'),
 step('Síntese','Evidência','O apoio para a sintase é mais limitado','A sintase PhbC foi detectada em C2 e C4 com a mesma sequência exclusiva. Já PhaP1, associada à superfície dos grânulos de PHB, foi detectada nas três amostras.',count('D8J0D1')+' peptídeo','PhbC em '+rep('D8J0D1')+' de 3 amostras. PhaP1 teve '+count('D8IQP1')+' sequências exclusivas concordantes nas duas buscas.',p('D8J0D1','PhbC')+p('D8IQP1','PhaP1'),'phbC'),
 step('Grânulos','Hipótese','A bactéria poderia armazenar carbono','Os grânulos representam uma possibilidade. O meio não recebeu sacarose, mas esses dados não permitem saber se o carbono usado pela bactéria veio da planta.',rep('D8IQP1')+' de 3','Amostras de C com PhaP1. A presença e o tamanho dos grânulos exigiriam uma medida independente de PHB.',p('D8IQP1','PhaP1')+p('D8J0D1','PhbC'),'phb')]},
 {name:'Peroxidases',area:'Planta · resposta oxidativa',parts:[
 step('Retirada de N','Evidência','A retirada de N e a resposta oxidativa','Em A, sem N e sem bactéria, '+redox[8]+' das '+redox[7]+' proteínas comparáveis anotadas em resposta ao estresse oxidativo ficaram mais abundantes que em B, com N.',redox[8]+' de '+redox[7],'Enriquecimento exploratório com q = '+f(+redox[10],3)+'. Nos perfis completos, o teste de permutação da mediana deu p = 0,10.',sets('stress','Ver as '+redox[7]+' proteínas'),'oxidative'),
 step('Inoculação','Evidência','Duas peroxidases, sentidos opostos','Com a inoculação, A0A3B6B8R9 caiu para '+ratio('A0A3B6B8R9')+' a abundância de A. A0ACM8PZS2 subiu para '+ratio('A0ACM8PZS2')+'. As duas razões C/A passaram pelo corte de q < 0,05.',ratio('A0A3B6B8R9')+' e '+ratio('A0ACM8PZS2'),'As anotações apontam para parede celular e região extracelular, respectivamente. A localização não foi medida nas raízes.',p('A0A3B6B8R9','Parede')+p('A0ACM8PZS2','Extracelular'),'wall'),
 step('Contexto','Hipótese','A resposta pode variar entre proteínas','Uma possibilidade é que a raiz ajuste o processamento de peróxido em diferentes regiões. As duas anotações celulares podem se sobrepor. Não sabemos se o estresse total aumentou ou diminuiu.','H₂O₂','O teor de peróxido e a atividade das peroxidases não foram medidos. O desenho mostra os ambientes anotados, sem definir a localização exata.',sets('stress','Ver evidências'),'peroxide')]},
 {name:'Perfil de C',area:'Planta · três tratamentos',parts:[
 step('Maior em C','Evidência','Algumas proteínas superam os dois controles','Cada ponto representa uma proteína vegetal. As destacadas ficaram mais abundantes em C tanto na comparação com A quanto com B. Uma delas é a alanina aminotransferase.',up+' de '+D.patterns.length,'Proteínas com q < 0,05 nos dois contrastes. A alanina aminotransferase A0A3B5ZPT1 teve uma sequência exclusiva.',sets('above','Ver as '+up)+p('A0A3B5ZPT1','AlaAT'),'above'),
 step('Menor em C','Evidência','Outras caem abaixo dos dois controles','As proteínas agora em destaque foram menos abundantes em C que em A e B. Entre elas está a proteína ribossômica P1. A contagem aqui considera acessos com peptídeo exclusivo.',down+' de '+D.patterns.length,'Proteínas com q < 0,05 nos dois contrastes. Isso não demonstra recuperação global do estado nutrido.',sets('below','Ver as '+down)+p('Q5I7K5','Ribossômica P1'),'below'),
 step('Síntese','Limite','Carbono e N mudam juntos?','Em C, os grupos de piruvato quinase e AspAT foram mais abundantes. A origem desse N permanece aberta. A ordem de medição é uma explicação alternativa para parte das diferenças.','6 primeiras','Todas as seis injeções de C precederam A e B. A ordem de aquisição pode contribuir para as diferenças atribuídas à inoculação.',sets('above','Maiores em C')+sets('below','Menores em C'),'order')]}
 ];
 const partSeconds=15,duration=partSeconds*3;
 let on=!reduce,t=0,speed=1,phase=-1,last=performance.now(),lastDraw=-1;
 const two=n=>String(n).padStart(2,'0');
 const guide=story.map((s,i)=>'<button type="button" data-scene="'+i+'"><small>'+two(i+1)+'</small>'+s.name+'</button>').join('');
 root.innerHTML='<div class="showcase">'+heading('Entre a raiz e a bactéria','Raízes de trigo CD104 · Reanálise dos mesmos dados da dissertação da UFPR (2021).')+
 '<div class="chapters" aria-label="Cenas">'+guide+'</div><section class="panel cinema"><div class="cinemaview">'+
 '<div class="showframe"><div class="sceneImage"><canvas id="bio" width="1600" height="920" role="img"></canvas></div><small class="sceneHint">Deslize a cena para os lados</small><div class="zoomScene"><button id="sceneZoom" aria-pressed="false">Ampliar cena</button><button id="scenePlay"></button></div></div>'+
 '<div class="script"><div id="stepcopy" aria-live="polite" aria-atomic="true"></div><div id="links"></div></div></div>'+
 '<div class="scenecontrol"><div class="parts"></div><div class="seek"><button id="play">Pausar</button><input aria-label="Posição na cena" type="range" id="time" min="0" max="'+duration*100+'" value="0"><span id="clock"></span>'+
 '<button id="restart" title="Voltar ao início desta cena">Reiniciar</button><select id="speed" aria-label="Velocidade"><option value="0.5">0,5×</option><option selected value="1">1×</option><option value="1.5">1,5×</option></select>'+
 '<button id="advance">Próxima cena →</button></div></div></section>'+
 '<div class="scenefoot"><p>Ilustrações sem escala. Os trajetos pontilhados indicam hipóteses. A ordem das cenas não indica probabilidade.</p><button class="bare" data-lit>Estudos relacionados ↗</button><button class="bare" id="readall">Ler o roteiro ↗</button></div>'+
 '<details class="cinerefs"><summary>Critérios e referências</summary><p>Amostras independentes em triplicata, com duas injeções por amostra. A primeira cena compara conjuntos de proteínas. A última compara acessos com ao menos um peptídeo exclusivo. A análise usa a referência ampliada. As raízes foram coletadas aos 21 dias. As etapas ilustradas não representam uma sequência temporal medida. Exceto na cena de oxigênio, as contagens bacterianas aqui exigem que as duas buscas tenham reconhecido a mesma sequência exclusiva no mesmo espectro. A ficha individual mostra o total da busca ampliada. Para os grupos vegetais, as sequências compartilhadas não distinguem os candidatos.</p><p>O enriquecimento compara a composição da lista de proteínas que aumentaram com a das demais proteínas testadas. A correção considera 534 testes. A permutação considera a mediana das diferenças de abundância e as 20 maneiras de dividir seis amostras em dois grupos de três. As duas análises exploratórias respondem a perguntas distintas.</p><p>'+
 [ ['https://pmc.ncbi.nlm.nih.gov/articles/PMC5812491/','Nitrogenase'],['https://pmc.ncbi.nlm.nih.gov/articles/PMC3023670/','GlnK e AmtB'],['https://pubmed.ncbi.nlm.nih.gov/34973427/','Assimilação de N'],['https://pmc.ncbi.nlm.nih.gov/articles/PMC3783465/','PHB em SmR1'],['https://pubmed.ncbi.nlm.nih.gov/26801330/','Raízes de trigo'] ].map(x=>linkout(...x)).join(' · ')+'</p></details></div>';
 const cn=$('#bio'),c=cn.getContext('2d'),W=800,H=460;
 c.scale(2,2);
 function updateStep(i){
  phase=i;
  const ch=story[scene],r=ch.parts[i],tone=r.type==='Hipótese'?'hypo':r.type==='Limite'?'limit':'obs';
  $('#stepcopy').innerHTML='<div class="cinestatus '+tone+'">'+r.type+'<span>'+ch.area+'</span></div><h2 id="scTitle">'+r.title+'</h2><p>'+r.story+'</p><div class="sceneproof"><b>'+r.number+'</b><p>'+r.caption+'</p></div>';
  $('#links').innerHTML=r.links;
  cn.setAttribute('aria-label',r.type+' · '+r.title+'. '+r.story+' '+r.number+'. '+r.caption);
  for(const el of root.querySelectorAll('[data-scene]'))el.setAttribute('aria-pressed',+el.dataset.scene===scene);
  for(const el of root.querySelectorAll('[data-step]'))el.setAttribute('aria-pressed',+el.dataset.step===i);
  $('#advance').textContent=scene===story.length-1?'Voltar à primeira':'Próxima cena →';
 }
 function render(){
  const i=Math.min(2,Math.floor(t/partSeconds));
  if(phase!==i)updateStep(i);
  $('#time').value=Math.round(t*100);$('#time').setAttribute('aria-valuetext',Math.floor(t)+' de '+duration+' segundos');
  $('#clock').textContent='0:'+two(Math.floor(t))+' / 0:'+duration;
  $('#scenePlay').textContent=$('#play').textContent=on?'Pausar':t>=duration?'Rever':'Reproduzir';
  paint(story[scene].parts[i].art,(t-i*partSeconds)/partSeconds);
 }
 function chapter(i,auto){
  scene=i;t=0;on=auto;phase=-1;
  $('.parts').innerHTML=story[i].parts.map((entry,j)=>'<button type="button" data-step="'+j+'">'+entry.nav+'</button>').join('');
  render()
 }
 function clock(now){
  if(!cn.isConnected)return;
  if(on&&!drawer.open&&!document.hidden){
   t+=Math.min(.12,(now-last)/1000)*speed;
   if(t>=duration){if(scene===story.length-1){on=false;t=duration}else chapter(scene+1,true)}
   if((now-lastDraw)>32||!on){render();lastDraw=now}
  }
  last=now;tick=requestAnimationFrame(clock)
 }
 $('#time').oninput=e=>{on=false;t=Number(e.target.value)/100;render()};
 $('#play').onclick=()=>{if(t>=duration)t=0;on=!on;render()};
 $('#scenePlay').onclick=()=>$('#play').click();
 $('#sceneZoom').onclick=e=>{
  const zoom=$('.showframe').classList.toggle('zoomed'),el=$('.sceneImage');
  e.currentTarget.setAttribute('aria-pressed',String(zoom));
  e.currentTarget.textContent=zoom?'Ajustar cena':'Ampliar cena';
  el.scrollLeft=0;
  if(zoom)el.scrollIntoView({block:'start',behavior:reduce?'instant':'smooth'})
 };
 $('#speed').onchange=e=>speed=+e.target.value;
 $('#restart').onclick=()=>chapter(scene,!reduce);
 $('#advance').onclick=()=>chapter((scene+1)%story.length,!reduce);
 $('.chapters').onclick=e=>{const el=e.target.closest('[data-scene]');if(el)chapter(+el.dataset.scene,!reduce)};
 $('.parts').onclick=e=>{const el=e.target.closest('[data-step]');if(el){t=+el.dataset.step*partSeconds;render()}};
 $('#readall').onclick=()=>showDrawer('Roteiro · CD104',story.map((s,i)=>'<h2>'+two(i+1)+' · '+s.name+'</h2>'+s.parts.map(r=>'<h3>'+r.title+'</h3><p><b>'+r.type+'.</b> '+r.story+'</p><p>'+r.number+' · '+r.caption+'</p>').join('')).join('<hr>'));

 function openProfile(){
  csvHead=['Grupo','Acessos','Descrição','Sentido de C','Método','C/A','q C/A','C/B','q C/B','Sequências quantificadas','Sem sobreposição',...summary.samples.map(k=>'log2 '+k)];
  csvRows=selected.flatMap(row=>row.records.map(r=>[row.id,row.accessions,row.name,row.direction>0?'Maior':'Menor',...r.slice(0,6),r[6]?'Sim':'Não',...r.slice(7)]));
  const comp=selected.slice().sort((a,b)=>b.direction-a.direction||b.records[0][5]-a.records[0][5]);
  showDrawer('O perfil das raízes inoculadas','<h2>'+hi+' acima e '+lo+' abaixo dos dois controles</h2><p>De '+summary.total+' conjuntos, '+selected.length+' mantiveram a direção nos dois contrastes em três quantificações, com q ajustado abaixo de 0,05 em cada uma. As faixas são o mínimo e o máximo entre três quantificações das mesmas raízes. As fichas detalham a identificação. O CSV apresenta as razões do modelo por conjunto, cada q e os nove valores log₂ relativos.</p><div class="options">'+button('csv','Dados por amostra ↓')+'</div>'+
   tbl(['Conjunto','Anotação','C/A','C/B'],comp.map(v=>clickrow(G[v.id]?'g'+v.id:'p'+v.accessions,'<td class="id">'+v.id+'</td><td class="name">'+esc(v.name.split(' / ')[0])+'</td><td>'+range(v,1)+'</td><td>'+range(v,3)+'</td>')).join(''))+
   '<h3>O que se repetiu?</h3><p>Em '+perfect+' conjuntos, todos os valores de C ficaram do mesmo lado dos seis controles, sem sobreposição nas três análises. Os '+selected.length+' mantiveram a direção ao retirar uma amostra por vez e ao ajustar uma tendência linear de horário.</p><h3>Limite da interpretação</h3><p>As injeções de C vieram primeiro. Essa seleção exploratória não dispõe de validação independente e não tem um FDR próprio. A análise por conjuntos aceita peptídeos compartilhados. Ela usa um universo diferente dos '+D.patterns.length+' acessos vegetais da última cena.</p>')
 }
 $('.showcase').addEventListener('click',e=>{if(e.target.closest('[data-profile]'))openProfile()});

 function openLiterature(){
  const source=(url,name,detail)=>'<h3>'+name+'</h3><p>'+detail+'</p><p>'+linkout(url,'Ler a fonte')+'</p>';
  showDrawer('O que a literatura acrescenta','<h2>O que pode explicar o perfil de C?</h2><p>Uma mudança na oferta de oxigênio e de carbono na interface raiz–bactéria também é compatível com os dados. Esta leitura dirigida separa o que já se investigou na CD104 de observações em outros sistemas.</p>'+
   source('https://acervodigital.ufpr.br/xmlui/bitstream/handle/1884/76553/R%20-%20D%20-%20ALESSANDRO%20AUGUSTO%20GONZALEZ.pdf?isAllowed=y&sequence=1','01 · A análise original da UFPR','Gonzalez (2021) descreve o mesmo desenho, com 21 dias de desenvolvimento, e discute glicólise, alanina, aspartato e glutamato. O estudo considera hipóxia como possibilidade. A equipe confirmou que a dissertação orientada por Marise Fonseca dos Santos e esta reanálise usam os mesmos RAW. O cruzamento dos dois controles nas três quantificações testa a consistência interna.')+
   source('https://brprot.com.br/wp-content/plugins/inscricoes/painel/emitir-resumo.php?id=NjZiZmI3ZDI%3D','02 · Outra análise da CD104','Nascimento e colaboradores destacaram a álcool desidrogenase bacteriana e propuseram o uso de etanol da raiz. É um resumo de congresso da mesma equipe. A observação de enzimas não identifica o substrato consumido.')+
   source('https://academic.oup.com/jxb/article-abstract/42/11/1437/612720','03 · O que ocorre sob pouco oxigênio?','Em outro experimento com trigo, a exposição a pouco oxigênio aumentou as atividades de PDC e ADH em regiões da raiz. Aqui medimos abundância de proteínas. Faltam medições de oxigênio, etanol e atividade para testar essa explicação.')+
   source('https://pubmed.ncbi.nlm.nih.gov/26801330/','04 · Bactéria associada ao trigo','Em outro ensaio de três dias, a bactéria aderida à raiz apresentou sinais de adaptação a pouco oxigênio, expressão de genes ligados à fixação e grânulos de PHB vistos por microscopia. Isso torna a hipótese plausível em trigo. Os grânulos da animação são ilustrativos.')+
   source('https://pubmed.ncbi.nlm.nih.gov/39809904/','05 · Uma explicação alternativa','Outro estudo em trigo, com a estirpe RAM10, relatou mudanças na comunidade de microrganismos e em metabólitos da raiz. A resposta da planta pode ter várias causas além da nutrição nitrogenada. O microbioma destas amostras não foi caracterizado.')+
   source('https://pmc.ncbi.nlm.nih.gov/articles/PMC9824467/','06 · Carbono e N em outro cereal','Em milho, um estudo que combinou diferentes medições associou a inoculação a alterações hormonais e a mudanças conjuntas no metabolismo do carbono e do nitrogênio. Ajuda a interpretar os dois conjuntos de enzimas da CD104. O resultado em milho não valida os efeitos específicos no trigo.')+
   source('https://pmc.ncbi.nlm.nih.gov/articles/PMC9133800/','07 · O teste que distinguiria os cenários','É preciso rastrear a origem do N. Uma avaliação de incorporação de ¹⁵N₂ no tecido da planta, distinguindo o sinal bacteriano, responderia a uma pergunta que a presença de NifH, NifD e NifK deixa em aberto.')+
   '<h3>Base bioquímica</h3><p>'+linkout('https://www.kegg.jp/entry/R00200','Piruvato quinase')+' · '+linkout('https://academic.oup.com/jxb/article/65/19/5527/2877427','Aspartato aminotransferase')+'</p>')
 }
 function openFerment(){
  csvHead=['Grupo','Acessos','Método','C/A','q C/A','C/B','q C/B'];
  csvRows=summary.fermentation.flatMap(v=>v.records.map(r=>[v.id,v.accessions,...r]));
  showDrawer('Proteínas ligadas à fermentação','<h2>O resultado depende do controle</h2><p>T2790 reúne sequências de PDC. T2882 e T2883 compartilham candidatos de ADH. Em C/B, todos passam pelo limite de q ajustado de 0,05. Em C/A, cada grupo tem ao menos uma estimativa acima desse limite. Os agrupamentos foram examinados após a leitura da literatura.</p><div class="options">'+button('csv','Baixar comparações ↓')+'</div>'+
  tbl(['Grupo','Método','C/A','q','C/B','q'],csvRows.map(([id,_,m,a,qa,b,qb])=>clickrow('g'+id,'<td class="id">'+id+'</td><td>'+m+'</td><td>'+f(a,2)+'</td><td>'+qval(qa)+'</td><td>'+f(b,2)+'</td><td>'+qval(qb)+'</td>')).join(''))+
  '<p>Essas comparações usam conjuntos de acessos com peptídeos compartilhados. Nenhuma delas mede a concentração de etanol.</p>')
 }
 $('.showcase').addEventListener('click',e=>{if(e.target.closest('[data-lit]'))openLiterature();if(e.target.closest('[data-fer]'))openFerment()});


 // Desenhos vetoriais com projeção em perspectiva de volumes esquemáticos.
 // O tempo da cena determina cada quadro, inclusive ao voltar pela barra.
 const mint='#72f1d5',blue='#8ec5ff',amber='#ffc087',rose='#ff99a8',lilac='#c2adff',white='#eaf8ff',fog='#a2bfce',dark='#0a1923';
 const TAU=2*Math.PI,cos=Math.cos,sin=Math.sin;
 const runs=Object.values(D.raw).flat().sort((a,b)=>a[3].localeCompare(b[3]));
 const labelAt=(msg,x,y,size=20,col=white,bold=550,align='center')=>{
  c.fillStyle=col;c.font=bold+' '+size+'px -apple-system,BlinkMacSystemFont,Arial,sans-serif';c.textAlign=align;c.textBaseline='middle';c.fillText(msg,x,y)
 };
 function box(x,y,w,h,r,fill,line,width=1){
  c.beginPath();c.roundRect(x,y,w,h,r);
  if(fill){c.fillStyle=fill;c.fill()}if(line){c.strokeStyle=line;c.lineWidth=width;c.stroke()}
 }
 function dot(x,y,r,col){c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=col;c.fill()}
 function stroke(col,width,pts){
  c.beginPath();c.moveTo(...pts[0]);for(const xy of pts.slice(1))c.lineTo(...xy);
  c.strokeStyle=col;c.lineWidth=width;c.lineCap='round';c.lineJoin='round';c.stroke()
 }
 function glow(x,y,r,col){
  const grad=c.createRadialGradient(x,y,0,x,y,r);
  grad.addColorStop(0,col);grad.addColorStop(1,col.slice(0,7)+'00');dot(x,y,r,grad)
 }
 const sprites=new Map();
 function pearl(x,y,r,col){
  if(!sprites.has(col)){
   let a=document.createElement('canvas');a.width=a.height=128;
   let ctx=a.getContext('2d'),grad=ctx.createRadialGradient(43,36,0,59,60,68);
   grad.addColorStop(0,'#ffffff');grad.addColorStop(.16,col);grad.addColorStop(.57,col);
   grad.addColorStop(.89,'#0c2331');grad.addColorStop(1,col);
   ctx.fillStyle=grad;ctx.beginPath();ctx.arc(64,64,63,0,TAU);ctx.fill();sprites.set(col,a)
  }
  c.drawImage(sprites.get(col),x-r,y-r,r*2,r*2)
 }
 function protein(x,y,r,col,seed=1){
  const beads=[],spin=t*.31+seed;
  glow(x,y,r*1.65,col+'33');
  for(let i=0;i<96;i++){
   const v=(i+.5)/48-1,h=Math.sqrt(1-v*v),a=2.399963*i;
   const rad=r*(.74+.13*sin(a*3+seed+v*6)+.09*cos(v*11+seed));
   const X=rad*h*cos(a+spin),Y=rad*v,Z=rad*h*sin(a+spin);
   const a0=.42*sin(seed+t*.2),yy=Y*cos(a0)-Z*sin(a0),zz=Y*sin(a0)+Z*cos(a0);
   const scale=1/(1-zz/(r*5));
   beads.push([zz,x+(X*.96+yy*.25)*scale,y+(.82*yy-X*.29)*scale,(.128+.048*sin(i*15+seed))*r*scale,i]);
  }
  beads.sort((a,b)=>a[0]-b[0]);
  c.save();for(const [z,x0,y0,rr,i] of beads){c.globalAlpha=.85+.15*z/r;pearl(x0,y0,rr,i%13===0?white:col)}c.restore()
 }
 function softPath(x,y,x2,y2,arc,col=mint){
  const loc=s=>[x+(x2-x)*s,y+(y2-y)*s+sin(s*Math.PI)*arc];
  c.save();c.setLineDash([4,10]);c.lineDashOffset=-t*10;
  stroke(col+'ad',2.5,Array.from({length:51},(_,i)=>loc(i/50)));c.restore();
  for(let i=0;i<3;i++)pearl(...loc((t*.18+i/3)%1),6,col)
 }
 function bug(x,y,w,rot=0,phb=false){
  c.save();c.translate(x,y+sin(t*1.3)*4);c.rotate(rot+.025*sin(t));c.scale(w/460,w/460);
  for(let i=0;i<3;i++)stroke(mint+'70',2.3,Array.from({length:70},(_,k)=>[200+k*2.7,12*i-10+sin(k*.13-t*2+i)*k*.35]));
  let m=c.createLinearGradient(0,-116,0,116);['#99f4db','#2a918a','#174b50','#0c313e','#1a6664','#509991'].forEach((color,i)=>m.addColorStop(i/5,color));
  box(-230,-111,460,222,111,m,mint,2);
  box(-222,-104,444,208,104,'#04253168','#96ece866',2);
  box(-213,-95,426,190,95,'#0425314a','#96ece872',1.8);
  for(let j=0;j<2;j++)stroke('#9df9fc52',3,Array.from({length:130},(_,i)=>[i*2.8-180,34*sin(.11*i+t+j*2)+25*cos(i*.2+j*2)]));
  for(let i=0;i<105;i++){
   const u=sin(i*31)*198,v=cos(i*7)*83*(1-Math.abs(u/400)**2);
   dot(u,v+sin(t*2+i)*4,i%4+1,i%2?'#9aebe044':'#aceeff33')
  }
  if(phb)for(const [a,b,r] of [[-130,20,38],[-61,-25,34],[15,32,19],[90,0,57],[161,12,13]]){
   glow(a,b,r*1.65,amber+'66');pearl(a,b+4*sin(t+a),r,amber)
  }
  c.restore()
 }
 function tissue(x,y,w,h){
  c.save();c.translate(x,y);let m=c.createLinearGradient(0,0,w,h);m.addColorStop(0,'#245955');m.addColorStop(1,'#0e2430');
  box(0,0,w,h,54,m,'#7dbfb5',5);box(11,11,w-22,h-22,48,null,'#4e8f85',6);box(19,19,w-38,h-38,42,null,'#92dab5',1);
  for(let i=0;i<35;i++)dot(38+(w-76)*Math.abs(sin(i*11)),28+(h-66)*Math.abs(cos(i*4))+4*sin(i+t),3,'#6ad8b94d');
  box(w*.38,h*.24,w*.51,h*.63,39,'#183f4980','#5aaca758',2);
  glow(w*.27,h*.46,54,lilac+'36');pearl(w*.27,h*.46,35,'#72a1be');
  for(const [a,b]of [[.31,.72],[.69,.19],[.17,.3]]){
   c.save();c.translate(a*w,b*h);c.rotate(2*a+t*.06);
   box(-24,-11,48,22,11,'#397767','#93d9ad',1.5);
   for(let i=-15;i<19;i+=7)stroke('#a8eca5a6',2,[[i,-5],[i+3,5]]);c.restore()
  }c.restore()
 }
 function glucan(x,y,n,scale,col){
  c.save();c.translate(x,y);c.scale(scale,scale);c.rotate(-.12);
  for(let j=0;j<n;j++){
   const v=j*59,h=16*sin(t+j*.8),tilt=.78+.2*cos(t+j);
   let pts=Array.from({length:7},(_,i)=>[v+22*cos(i*TAU/6),h+22*tilt*sin(i*TAU/6)]);
   if(j)stroke('#7399aa',5,[[v-37,16*sin(t+(j-1)*.8)],[v-22,h]]);
   stroke(col+'a8',5,pts);pts.slice(1).forEach(([a,b],k)=>pearl(a,b,7.5,k===4?rose:col))
  }c.restore()
 }
 function checkMark(x,y,yes,col){
  if(yes){dot(x,y,13,col);stroke(dark,3.2,[[x-6,y],[x-1,y+5],[x+7,y-5]])}
  else{dot(x,y,13,'#314a56');stroke(fog,3,[[x-5,y],[x+5,y]])}
 }
 const bg=c.createRadialGradient(360,170,0,370,195,446);
 bg.addColorStop(0,'#11313f');bg.addColorStop(.67,'#0b202c');bg.addColorStop(1,'#08151e');
 function base(head,tag,quant=false){
  c.fillStyle=bg;c.fillRect(0,0,W,H);
  if(!quant)for(let i=0;i<110;i++)dot((i*227.5+4*sin(i+t*.35))%800,58+(i*141.3+4*cos(i+t*.51))%334,1+(i%5)/2,i%2?'#87c3fd19':'#7be5cb20');
  labelAt(head,30,34,20,white,620,'left');labelAt(tag,770,34,17,fog,510,'right');
  stroke('#294653',1,[[30,61],[770,61]])
 }
 function bottom(msg,col=fog){
  stroke('#294653',1,[[30,397],[770,397]]);labelAt(msg,400,427,19,col,500)
 }
 function parts(head,ids,names,cols){
  base(head,'SmR1   /   C1 · C2 · C4');
  ids.forEach((id,i)=>{
   const x=400+(i-(ids.length-1)*.5)*(ids.length===3?240:320),color=cols[i];
   const y=186+sin(t*1.2+i)*3;
   protein(x,y,72,color,i+1);labelAt(names[i],x,94,26,color);
   labelAt(count(id)+' '+(count(id)===1?'sequência':'sequências'),x,277,22,white);
   ['C1','C2','C4'].forEach((name,j)=>{
    let a=x-59+j*59;labelAt(name,a,319,18,fog);
    checkMark(a,353,+b[id][j+5]>0,color)
   })
  });
  bottom('✓  Detectada nas duas buscas       –  Sem sequência concordante')
 }


 function paint(art,u){
  const bob=sin(t*1.45)*4;
  const is=(...names)=>names.includes(art);
  c.save();
  if(art==='discovery'){
   base('O que distingue as raízes de C?', '3 amostras por tratamento');
   glow(190,224,192,mint+'1c');glow(585,210,194,blue+'1d');
   protein(215,184+bob,101,mint,2);protein(584,184-bob,101,blue,5);
   labelAt('Piruvato quinase',215,304,24,mint);labelAt('Aspartato aminotransferase',584,304,23,blue);
   [pk,asp].forEach((r,i)=>{const x=i?584:215;
    labelAt('C/A   '+range(r,1),x,339,19,white);
    labelAt('C/B   '+range(r,3),x,367,19,white)
   });
   bottom('Abundância relativa   ·   Faixas entre as três quantificações')
  }else if(art==='individuals'){
   base('Abundância relativa em log₂','Uma marca por amostra',true);
   [pk,asp].forEach((r,i)=>{
    let x0=75+380*i;
    labelAt(i?'Aspartato aminotransferase':'Piruvato quinase',x0+137,98,21,i?blue:mint);
    let y=v=>288-v*134;
    for(const val of [-.5,0,.5,1]){stroke(val===0?'#507182':'#274654',1,[[x0-4,y(val)],[x0+285,y(val)]]);labelAt(f(val,1),x0-11,y(val),16,fog,400,'right')}
    r.records[0].slice(7).forEach((v,j)=>{
     let x=x0+15+j*31,co=colors[Math.floor(j/3)];
     if(j>5)glow(x,y(v),24,mint+'33');
     dot(x,y(v),8.5,co);labelAt(summary.samples[j],x,377,16,co,600)
    })
   });bottom('Zero indica o centro da escala de cada conjunto')
  }else if(art==='bridge'){
   base('Duas funções da raiz','Reações conhecidas');
   [[mint,'Piruvato quinase','Fosfoenolpiruvato + ADP','Piruvato + ATP','→'],[blue,'Aspartato aminotransferase','Oxaloacetato + glutamato','Aspartato + 2-oxoglutarato','⇄']].forEach(([col,a,b,d,e],j)=>{
    const x=211+378*j;labelAt(a,x,96,23,col);protein(x,187+(j?bob:-bob),69,col,2+3*j);
    labelAt(b,x,282,21);labelAt(e,x,315,31,col);labelAt(d,x,354,21)
   });bottom('A abundância das enzimas não revela o fluxo das reações')
  }else if(art==='nif'){
   parts('Componentes da nitrogenase',nifs,['NifH','NifD','NifK'],[blue,mint,lilac])
  }else if(art==='gln'){
   parts('Transporte, regulação e assimilação',['D8ITX4','D8ITX3','D8J142'],['AmtB','GlnK','GlnA'],[amber,blue,mint])
  }else if(art==='phbAB'||art==='phbC'){
   const first=art==='phbAB';parts('Proteínas relacionadas ao PHB',first?['D8IVY4','D8J0D0']:['D8J0D1','D8IQP1'],first?['PhbA','PhbB']:['PhbC','PhaP1'],[first?blue:amber,mint])
  }else if(art==='retain'){
   base('O N ficaria na própria bactéria?','Destino hipotético');bug(394,225,556,-.025);
   softPath(233,219,533,224,-41,blue);
   [[227,'NH₄⁺'],[396,'GlnA'],[552,'Glutamina']].forEach(([x,label],i)=>{
    if(i===1)protein(x,190,52,mint,4);else{pearl(x,198,21,blue);pearl(x+17,206,15,i?mint:white)}
    labelAt(label,x,262,23,white)
   });bottom('A origem do amônio permanece em aberto',amber)
  }else if(art==='nitrite'){
   base('Nitrito redutase   ·   T4190','Detecção por amostra',true);
   T.forEach((name,i)=>{
    const x=158+i*242;labelAt(name+'   '+[ 'Com N','Sem N','Sem N + SmR1'][i],x,111,22,colors[i]);
    box(x-106,143,212,162,20,colors[i]+'0c',colors[i]+'52');
    const vals=D.gdet.T4190.slice(3*i,3*i+3);
    vals.forEach((v,j)=>{let px=x-63+j*63;checkMark(px,200,!!v,colors[i]);labelAt(summary.samples[i*3+j],px,251,20,white)});
    labelAt(vals.filter(Boolean).length+' de 3',x,348,25,colors[i])
   });bottom('–  Sem detecção pelos critérios da busca')
  }else if(art==='gs'){
   base('Como o N entra em aminoácidos?','Enzimas vegetais');
   ['GS','GOGAT'].forEach((name,i)=>{
    let x=218+i*364;protein(x,170+(i?-bob:bob),84,i?blue:mint,4+i);labelAt(name,x,279,26,i?blue:mint);
    labelAt(i?'Glutamato sintase':'Glutamina sintetase',x,314,22);
    labelAt(i?'T0698  ·  '+G.T0698[3]+' candidatos':'T1949  ·  '+G.T1949[3]+' candidatos',x,354,20,fog)
   });bottom('As duas famílias também podem participar da reciclagem de N')
  }else if(is('transfer','ethanol')){
   const ethanol=art==='ethanol';
   base(ethanol?'O carbono passaria para SmR1?':'O N chegaria à planta?','Trajetos hipotéticos');
   tissue(501,104,253,254);bug(156,240,229,-.17);
   labelAt('SmR1',153,131,24,mint);labelAt('Célula da raiz',633,324,20,white);
   if(ethanol){
    softPath(622,224,209,247,-25,amber);
    labelAt('Etanol?',384,156,23,amber);labelAt('Pouco O₂?',383,298,23,blue)
   }else{
    softPath(207,241,621,248,25,blue);labelAt('N da bactéria?',382,306,20,blue);
    c.save();c.translate(347,126);c.rotate(-.38);c.scale(1.5,.85);pearl(0,0,27,amber);stroke('#64442b',3,[[-18,-6],[18,4]]);c.restore();
    softPath(383,132,627,205,-6,amber);labelAt('N da semente?',377,87,20,amber)
   }
   bottom(ethanol?'A fonte de carbono usada por SmR1 não foi rastreada':'As duas origens de N podem coexistir',amber)
  }else if(is('sugar','oxidative')){
   let sugar=art==='sugar',r=sugar?carb:redox,col=sugar?mint:amber;
   base(sugar?'Metabolismo de carboidratos':'Resposta ao estresse oxidativo',sugar?'C em relação a A':'A em relação a B',true);
   const n=+r[7],k=+r[8];
   for(let i=0;i<n;i++){
    const x=81+(i%10)*71,y=170+Math.floor(i/10)*93;
    if(i<k){glow(x,y,36,col+'26');pearl(x,y,23,col);labelAt('↑',x,y-1,25,dark,700)}
    else{dot(x,y,21,'#28424e');labelAt('·',x,y,30,fog)}
   }
   labelAt('↑  '+k+' de '+n+' com maior abundância',400,338,24,col);
   bottom('No restante das proteínas, '+(r[6]-k)+' de '+(r[5]-n)+' tiveram aumento com q < 0,05')
  }else if(is('glycans','wall')){
   const wall=art==='wall';
   base(wall?'Peroxidases da raiz':'Glucanases da raiz','Abundância em C/A');
   const ids=wall?['A0A3B6B8R9','A0ACM8PZS2']:['Q7DLM1','A0A9R1JXA9'];
   ids.forEach((id,i)=>{
    const x=209+382*i,col=+patterns[id][5]>0?mint:rose;
    if(!wall)glucan(x-116,180,6,.8,blue);
    else for(let j=0;j<4;j++)stroke('#71bebb42',5,Array.from({length:80},(_,k)=>[x-120+3*k,151+j*15+6*cos(k*.13+j+t)]));
    protein(x,167+(i?bob:-bob),73,i?lilac:blue,i+3);
    labelAt(id,x,268,22);labelAt((+patterns[id][5]>0?'↑ ':'↓ ')+ratio(id),x,311,31,col);
    labelAt(wall?(i?'Região extracelular':'Parede celular'):(i?'9 de 9 amostras':'2 de 3 amostras em A'),x,356,20,fog)
   });bottom(wall?'Locais sugeridos pelas anotações funcionais':'A intensidade foi integrada na própria injeção')
  }else if(art==='carbon'){
   base('Dois destinos possíveis do carbono','Modelo da raiz');
   glucan(105,163,6,.77,mint);glucan(108,213,6,.77,mint);glucan(111,263,6,.77,mint);
   softPath(380,185,533,140,-21,amber);softPath(380,210,533,283,29,blue);
   glucan(564,148,2,.97,amber);labelAt('Mobilização',611,195,22,amber);
   for(let j=0;j<4;j++)stroke(blue+'9a',6,Array.from({length:56},(_,k)=>[542+2.7*k,260+j*11+6*sin(k*.17+j+t)]));
   labelAt('Renovação da parede',610,342,21,blue);labelAt('Carboidratos',232,324,23,mint);
   bottom('Não medimos os açúcares liberados ou consumidos')
  }else if(art==='ferment'){
   base('Enzimas da fermentação','Razões entre tratamentos',true);
   labelAt('Conjunto',60,111,19,fog,550,'left');labelAt('C/A',390,111,20);labelAt('C/B',626,111,20);
   summary.fermentation.forEach((r,i)=>{
    const y=176+77*i;box(34,y-30,731,60,12,'#193541a0');
    labelAt((r.id==='T2790'?'PDC':'ADH')+'  ·  '+r.id,60,y,21,white,590,'left');
    labelAt(range(r,1),390,y,22,amber);labelAt(range(r,3),626,y,22,mint)
   });
   bottom('Somente C/B passou pelo corte de q < 0,05 nos três métodos')
  }else if(art==='adh'){
   base('Desidrogenases de SmR1','Busca ampliada');
   ['D8J0S6','D8IS61'].forEach((id,i)=>{
    let x=223+i*354;protein(x,171+(i?bob:-bob),88,i?amber:mint,3+i);labelAt(i?'ExaC':'AdhA',x,286,26,i?amber:mint);
    labelAt(prot[id][9]+' sequências exclusivas',x,330,21)
   });bottom('As duas foram identificadas em C1, C2 e C4')
  }else if(art==='phb'){
   base('Onde o carbono poderia ficar?','Modelo de SmR1');
   bug(401,226,506,-.1,true);labelAt('PHB?',668,96,23,amber);
   stroke(amber,2,[[662,115],[627,142],[517,197]]);
   bottom('Grânulos ilustrativos   ·   O polímero não foi medido',amber)
  }else if(art==='peroxide'){
   base('Onde o peróxido seria processado?','Hipótese na raiz');
   for(let j=0;j<12;j++)stroke('#41868266',8,Array.from({length:110},(_,k)=>[333+j*11+7*sin(k*.11+j),88+k*2.65]));
   labelAt('Parede celular',397,370,20,mint);
   protein(300,209+bob,83,mint,1);protein(518,236-bob,83,lilac,2);
   for(let i=0;i<6;i++){
    let x=116+i%2*554+12*cos(i*4+t),y=147+Math.floor(i/2)*81+9*sin(i*4+t);
    pearl(x-9,y,14,rose);pearl(x+9,y+5,14,rose);pearl(x+21,y-4,8,white);pearl(x-21,y+7,8,white)
   }
   labelAt('H₂O₂ ?',103,93,22,rose);labelAt('H₂O₂ ?',675,93,22,rose);
   bottom('Os dois ambientes anotados podem se sobrepor')
  }else if(is('above','below')){
   const greater=art==='above',col=greater?mint:rose;
   base(greater?up+' maiores em C':down+' menores em C','Cada ponto é uma proteína',true);
   let X=a=>366+120*a,Y=b=>219-b*70;
   box(X(greater?0:-2.3),Y(greater?2:0),greater?360:276,140,0,col+'10');
   for(let a=-2;a<=3;a++){
    stroke(a?'#25404c':'#a0bdc9',1,[[X(a),79],[X(a),359]]);labelAt(String(a),X(a),378,16,fog)
   }
   for(let a=-2;a<=2;a++){
    stroke(a?'#25404c':'#a0bdc9',1,[[90,Y(a)],[726,Y(a)]]);labelAt(String(a),70,Y(a),16,fog)
   }
   c.save();c.translate(30,224);c.rotate(-Math.PI/2);labelAt('log₂ (C/B)',0,0,18);c.restore();
   for(const high of [false,true])for(let row of D.patterns){
    if((row[2]===(greater?'C acima de ambos':'C abaixo de ambos'))!==high)continue;
    let x=X(+row[5]),y=Y(+row[7]);
    if(high)glow(x,y,14+sin(t*2)*2,col+'45');
    dot(x,y,high?6:3.8,high?col:'#8cb3c4a0')
   }
   bottom('log₂ (C/A)     ·     Zero corresponde a abundâncias iguais')
  }else if(art==='order'){
   base('Ordem das 18 injeções','25 a 29 de novembro de 2020',true);
   labelAt('Todas as injeções de C',163,108,20,mint);
   stroke(mint,2,[[50,148],[50,135],[277,135],[277,148]]);
   runs.forEach(([name],i)=>{
    const color=colors[T.indexOf(name[0])],x=62+39.6*i;
    if(i===Math.min(17,Math.floor(u*22)))glow(x,210,44,color+'56');
    box(x-16.5,169,33,83,10,color+'28',color);
    labelAt(name.slice(0,2),x,209,17,color);labelAt(i+1,x,279,16,fog)
   });
   labelAt('Sequência de aquisição   →',400,344,23,white);
   bottom('Uma mudança no instrumento poderia afetar C de modo diferente',amber)
  }
  c.restore()
 }
 chapter(scene,!reduce);tick=requestAnimationFrame(clock)
}

