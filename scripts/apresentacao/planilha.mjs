import fs from "node:fs/promises";
import {Workbook,SpreadsheetFile} from "@oai/artifact-tool";
const base="resultados/apresentacao/",out="docs/downloads/";
const d=JSON.parse(await fs.readFile(base+"ampliado_final.json","utf8"));
const ref=JSON.parse(await fs.readFile(base+"sage_final.json","utf8"));
const group=JSON.parse(await fs.readFile(base+"ampliado_grupos.json","utf8"));
const wb=Workbook.create(), font="Helvetica Neue", navy="#203B50",colors=["#1A5F9E","#9B4E12","#036B61"],pale=["#EAF3FC","#FFF2E2","#E3F5F0"];
const letters=n=>n>26?letters(Math.floor((n-1)/26))+String.fromCharCode(65+(n-1)%26):String.fromCharCode(64+n);
const samples=["B1","B3","B4","A1","A3","A4","C1","C2","C4"];
const formats={area:'#,##0',count:'#,##0',cov:'0.0%',log:'0.00;-0.00;0.00',dec:'0.00',q:'0.00E+00'};
const meta=[];
function make(tab,title,sub,h,widths,rows,form={},settings={}){
 const s=wb.worksheets.add(tab),last=rows.length+6,col=letters(h.length+1);
 if (widths.length!==h.length||rows.some(r=>r.length!==h.length))throw Error(tab+" dimensão");
 const R=(r)=>s.getRange(r), block=(i,j)=>R(letters(i+2)+"7:"+letters(j+2)+last);
 s.showGridLines=false;
 const std=R("A2:"+col+last);std.format.font={name:font,size:10,color:"#182E3E"};std.format.verticalAlignment='center';
 R("A2").format.columnWidth=2.83203125;
 widths.forEach((w,i)=>R(letters(i+2)+"6").format.columnWidth=w);
 R("B2").values=[[title]];R("B2").format.font={name:font,size:14,bold:true,color:navy};
 R("B2:"+col+"2").format.borders={bottom:{style:"thin",color:"#8AADC4"}};
 R("B2").format.rowHeight=23;R("B3").values=[[tab]];R("B3").format.font={name:font,size:10,bold:true,color:"#336B87"};
 R("B5").values=[[sub]];R("B5").format.font={name:font,size:10,italic:true,color:"#485D70"};
 R("B5").format.rowHeight=18;R("A6").values=[["x"]];R("A6").format.font={name:font,size:10,color:"#CBDAE4"};
 const hd=R("B6:"+col+"6"); hd.values=[h];const body=R("B7:"+col+last);body.values=rows;
 body.format.rowHeight=14;body.format.horizontalAlignment="left";
 if(!settings.noTable){
  const table=s.tables.add("B6:"+col+last,true,"Dados"+(meta.length+1));
  table.style="TableStyleLight1";table.showFilterButton=true;
 }
 hd.format.fill="#F2F2F2";hd.format.font={name:font,size:10,bold:true,color:navy};
 hd.format.horizontalAlignment="center";hd.format.rowHeight=14;
 for(const [key,type] of Object.entries(form)){
    const [a,b]=key.split("-").map(Number);const rng=block(a,b??a);
    rng.setNumberFormat(formats[type]);rng.format.horizontalAlignment='right';
 }
 if(settings.caps)for(const j of settings.caps){
  const range=block(j,j);range.format.font={name:font,size:10,bold:true,color:navy};
 }
 for (const start of settings.bands??[]){
  for(let k=0;k<3;k++){
    const step=settings.step??1;const j=start+k*step;
    const g=block(j,j+step-1);g.format.fill=pale[k];g.format.font={name:font,size:10,bold:true,color:colors[k]};
  }
 }
 if(settings.cov!==undefined){
  const x=block(settings.cov,settings.cov);
  x.format.fill="#F1F6F8";x.format.font={name:font,size:10,bold:true,color:navy};
 }
 if(settings.wr!==undefined){
  const j=settings.wr; const threshold=widths[j]-8;
  for(let i=0;i<rows.length;i++){
    const v=rows[i][j]||"";
    if(v.length<=threshold)continue;
    const cell=R(letters(j+2)+(i+7));cell.format.wrapText=true;cell.format.rowHeight=14*Math.ceil(v.length/threshold)+2;
  }
 }
 if(settings.type==="mapa"){
  const g=block(3,11);
  g.conditionalFormats.add("colorScale",{colors:["#76B2D6","#FCFAF5","#EB9367"],thresholds:[{type:'num',value:-2},{type:'num',value:0},{type:'num',value:2}]});
 }
 if(settings.long){
   for(const j of settings.long){
    block(j,j).format.wrapText=true;
    const threshold=Math.floor(widths[j]*.85);
    for(let i=0;i<rows.length;i++){
      if((rows[i][j]||'').length<=threshold)continue;
      const ht=Math.min(400,Math.max(...[settings.wr,...settings.long].map(k=>Math.ceil((rows[i][k]||'').length/(widths[k]*.82))))*14+6);
      R(letters(j+2)+(i+7)).format.rowHeight=ht;
    }
   }
 }
 if(settings.type==="teste")block(7,7).conditionalFormats.add("cellIs",{operator:"lessThan",formula:0.05,format:{fill:"#DCF1EA",font:{color:"#116253",bold:true}}});
 if(settings.type==="venn"){
  for(let i=1;i<rows.length;i++)if(rows[i][0]!==rows[i-1][0])R("B"+(i+7)+":"+col+(i+7)).format.borders={top:{style:'thin',color:'#7196AC'}};
 }
 if(!settings.noTable){s.freezePanes.freezeRows(6);s.freezePanes.freezeColumns(settings.freeze??2)}
 s.tabColor=settings.color??"#336B87";
 meta.push({tab,col,last,freeze:settings.noTable?0:(settings.freeze??2),role:settings.role??"input",range:"A1:"+col+Math.min(last,settings.type==="mapa"?30:13)});
 console.log(tab,last);
 return s;
}
const head=["Acesso","Proteína de referência","Origem","Família","B norm.","A norm.","C norm.","Cobertura","Peptídeos","Únicos","Venn 2/3","Venn 1/3","B n ID","A n ID","C n ID","B n área","A n área","C n área","Cob. únicos","Resíduos","Gene","Grupo"];
const widths=[18,55,14,16,17,17,17,16,15,13,16,16,13,13,13,14,14,14,18,15,20,14];
const pro=(key,title,note,rows)=>make(key,title,note,head,widths,rows,{"4-6":"area",7:"cov","8-9":"count","12-17":"count",18:"cov",19:"count"},{bands:[4],caps:[0,9],cov:7,wr:1,color:navy,freeze:2});
pro("Proteínas","Proteínas com peptídeo único em raízes de trigo CD104","Referência ampliada. B com N, A sem N e C sem N com SmR1. Intensidades normalizadas em unidades de área. Célula vazia indica ausência de medida.",d.proteinas);
make("Venn","Identidades nas regiões do diagrama de Venn","Proteínas vegetais. Filtre pela região de 2/3 ou de 1/3 amostras biológicas. Fora indica que a detecção não se repetiu em nenhum tratamento.",
["Região 2/3","Região 1/3","Acesso","Proteína de referência","Gene","Únicos","B n ID","A n ID","C n ID","Cobertura","B norm.","A norm.","C norm."],
[18,18,18,62,21,13,13,13,13,17,17,17,17],d.identidades,{5:"count","6-8":"count",9:"cov","10-12":"area"},{caps:[0,2],bands:[10],cov:9,wr:3,type:"venn",freeze:4,color:"#08796F",role:"output"});
make("Intensidades","Intensidade normalizada por amostra biológica","Área em unidades arbitrárias, calculada com peptídeos exclusivos. As nove colunas à direita contam os peptídeos únicos por amostra.",
["Acesso","Grupo",...samples,...samples.map(x=>x+" únicos")],[18,13,...Array(18).fill(17)],d.intensidades,{"2-10":"area","11-19":"count"},{bands:[2],step:3,caps:[0],freeze:3});
make("Evidências","Cobertura e peptídeos por tratamento","n ID conta réplicas com pelo menos uma sequência exclusiva. A cobertura inclui posições de todos os peptídeos atribuídos ao acesso.",
["Acesso","Grupo",...["B","A","C"].flatMap(k=>["n ID","peptídeos","únicos","cobertura"].map(s=>k+" "+s))],[18,13,...Array(3).fill([14,18,15,19]).flat()],d.evidencia,{"2-4":"count",5:"cov","6-8":"count",9:"cov","10-12":"count",13:"cov"},{bands:[2],step:4,caps:[0],freeze:3});
make("Peptídeos","Sequências exclusivas por acesso","Cada sequência conta uma vez por acesso. n indica as réplicas com identificação. A última coluna substitui I por L para conferir a exclusividade.",
["Acesso","Grupo","Sequência observada","Origem","B n ID","A n ID","C n ID","Espectros","Sequência com I = L"],[18,14,46,14,13,13,13,16,46],d.sequencias,{"4-7":"count"},{bands:[4],caps:[0],freeze:3});
make("Mapa de calor","As 24 proteínas vegetais de maior variação entre amostras","Z por proteína entre as nove amostras, a partir do perfil relativo em log2. Azul indica valores abaixo da média e laranja, acima.",
["Acesso","Grupo","Proteína de referência",...samples],[18,14,58,...Array(9).fill(11)],d.mapa,{"3-11":"log"},{type:"mapa",wr:2,caps:[0],freeze:3,role:"output",color:"#08796F"});
make("Perfis","Abundância relativa por amostra","Perfis em log2 centrados por forma e carga. Comparam a mesma proteína entre amostras. Valores em branco não foram imputados.",
["Acesso","Grupo","Proteína de referência",...samples],[18,14,58,...Array(9).fill(11)],d.relativas,{"3-11":"log"},{wr:2,caps:[0],bands:[3],step:3,freeze:3});
make("Contrastes","Comparações entre os três tratamentos","A razão divide o primeiro tratamento pelo segundo. Os limites de 95% usam a mesma escala. q do par inclui a correção conjunta dos três contrastes.",
["Acesso","Proteína de referência","Razão de","log2 FC","Razão","IC 95% inf.","IC 95% sup.","q do par","q global","n B","n A","n C"],[18,58,17,15,14,18,18,16,16,11,11,11],d.contrastes,{3:"log","4-6":"dec","7-8":"q","9-11":"count"},{wr:1,caps:[0,4],type:"teste",freeze:2,role:"output"});
pro("Revisado","Banco de Triticeae revisadas com SmR1 completa","Busca separada. A exclusividade também foi conferida contra a referência ampliada. As áreas foram normalizadas dentro desta busca.",ref.proteinas);
make("Sem exclusivos","Conjuntos sem peptídeo único","Cada linha reúne os acessos atribuídos ao mesmo conjunto de peptídeos. A coluna Fora conta os membros com evidência exclusiva em outro conjunto.",
["Grupo","Origem","Proteína de referência","Acessos","Peptídeos","Únicos","Fora","Perfil observado","Representante","Cobertura","B norm.","A norm.","C norm.","Acessos compatíveis","Com exclusivo fora"],
[15,14,54,15,16,14,12,23,20,16,17,17,17,96,90],group.grupos,{"3-6":"count",9:"cov","10-12":"area"},
{wr:2,long:[13,14],caps:[0,5],bands:[10],cov:9,freeze:3,color:"#805917"});
make("Indistinguíveis","Acessos com conjuntos idênticos de peptídeos observados","Cada classe agrupa acessos indistinguíveis no estudo inteiro. A lista de sequências usa L no lugar de I. Uma classe pode ter membros em vários grupos.",
["Classe","Origem","Proteína de exemplo","Acessos","Peptídeos","Exemplo","Acessos compatíveis","Sequências observadas com I = L"],
[15,14,54,15,16,18,84,94],group.classes,{"3-4":"count"},{wr:2,long:[6,7],caps:[0,3],freeze:3,color:"#805917"});
const [individual,summary,links,consensus]=JSON.parse(await fs.readFile("resultados/funcional/excel.json","utf8"));
const tabFunc="#006F62";
make("Funções","Classificação funcional das proteínas com peptídeo único","GO Slim por organismo e vias KEGG. Os grupos podem se sobrepor. O organismo indicado é o da referência. Consulte os termos específicos em Termos.",
["Acesso","Proteína","Origem","Espécie da referência","Função molecular","Processo biológico","Componente celular","Genes KEGG","KO","Vias KEGG","Vínculo KEGG","GO função","GO processo","GO componente"],
[18,44,14,33,44,52,43,25,16,64,21,33,33,34],individual,{},{caps:[0],wr:1,long:[1,3,4,5,6,7,9,11,12,13],freeze:3,color:tabFunc});
make("Categorias","Funções, processos, componentes e vias por tratamento","Acessos conta o estudo inteiro. B, A e C exigem presença em pelo menos duas das três amostras por tratamento. Um acesso pode ocorrer em várias linhas.",
["Origem","Eixo","Código","Categoria","Acessos","B","A","C","Nos três","Sistema KEGG"],
[16,16,20,65,15,12,12,12,15,52],summary,{"4-8":"count"},{caps:[2,4],wr:3,bands:[5],freeze:4,color:tabFunc});
make("Termos","Vínculos individuais a termos GO, grupos de ortologia e vias KEGG","Uma linha por acesso e termo específico. Filtre por código ou acesso. n indica réplicas biológicas com peptídeo exclusivo. As áreas se repetem por termo.",
["Acesso","Origem","Eixo","Código","Termo de referência","B n","A n","C n","Venn 2/3","B norm.","A norm.","C norm."],
[18,15,21,19,79,11,11,11,16,17,17,17],links,{"5-7":"count","9-11":"area"},{caps:[0,3],wr:4,bands:[5,9],freeze:2,color:tabFunc});
make("Consenso","Anotações comuns a todos os candidatos dos grupos sem peptídeo único","Somente grupos com mais de um acesso. As colunas mostram a interseção por eixo. Uma célula vazia indica falta de consenso ou de anotação.",
["Grupo","Origem","Anotação de referência","Acessos","Função GO","Processo GO","Componente GO","Slim função","Slim processo","Slim componente","KO","Vias KEGG"],
[14,14,46,15,32,34,33,31,34,33,17,48],consensus,{3:"count"},{caps:[0],wr:2,long:[2,4,5,6,7,8,9,10,11],freeze:3,color:"#805917"});
const guide=[
 ["Funções","Anotações da referência ampliada. As categorias GO Slim resumem as atividades moleculares, processos biológicos e componentes celulares. A localização é anotada, não medida nestas raízes."],
 ["Categorias","MF descreve função, BP processo e CC componente. GO Slim plant para os vegetais e prokaryote para SmR1. Relações is_a e part_of no mesmo eixo. Uma proteína pode receber várias categorias."],
 ["Termos","Termos GO registrados no UniProt 2026_04, atualizados por substituição unívoca na ontologia de 26/07/2026. As anotações podem ser computacionais."],
 ["KEGG","Consulta de 12/12/2026. Genes por UniProt, KEGG ou GeneID validado na espécie. KO indica ortologia. Os mapas incluem funções compartilhadas com outros sistemas e não demonstram via ativa."],
 ["Consenso","Um termo só aparece quando está anotado em todos os membros. Os grupos podem se sobrepor. Não some grupos e proteínas individuais. Veja as sequências em Sem exclusivos."],
 ["B  /  CN_B","Controle com N em meio MS, sem sacarose. As amostras são B1, B3 e B4."],
 ["A  /  SN_A","Sem N e sem sacarose, sem inoculação. As amostras são A1, A3 e A4."],
 ["C  /  SNI_C","Sem N e sem sacarose, com H. seropedicae SmR1. As amostras são C1, C2 e C4."],
 ["Desenho","Raízes de trigo CD104 aos 21 dias. Três amostras independentes por tratamento, duas medições por amostra."],
 ["Acesso","Uma sequência proteica após remoção de duplicatas exatas. O identificador representa também as cópias idênticas."],
 ["Origem","Planta indica atribuição vegetal. SmR1 indica candidato bacteriano. O FDR global não garante o mesmo erro para a bactéria."],
 ["Peptídeos","Sequências distintas observadas que incluem o acesso entre os candidatos. Contam também as compartilhadas dentro da mesma origem."],
 ["Únicos","Sequências que ocorrem em um único acesso do banco ampliado deduplicado. Cargas e modificações não multiplicam a contagem."],
 ["Cobertura","Fração da sequência proteica coberta por peptídeos identificados. Posições sobrepostas contam uma única vez."],
 ["Cob. únicos","A mesma fração, restrita às sequências exclusivas. I e L são tratadas como indistinguíveis."],
 ["Intensidade normalizada","Área monoisotópica corrigida pelo fator da injeção calculado com peptídeos vegetais. Só entram peptídeos únicos do acesso."],
 ["Média e mediana","Média em log2 das injeções por forma e carga, seguida de medianas por sequência e proteína. A média geométrica resume as réplicas disponíveis."],
 ["Valores ausentes","Um espaço vazio indica área indisponível. O zero em contagens significa que não houve identificação pelos critérios aplicados."],
 ["n ID e n área","Número de amostras com identificação exclusiva e com área disponível, respectivamente. Uma identificação pode ficar sem área confiável."],
 ["Venn","Uma região B+A exige presença em B e A e não atingir o critério em C. A região B+A+C reúne as três condições."],
 ["Perfis relativos","Cada forma e carga com área em pelo menos três amostras foi centrada na sua mediana em log2 antes de agrupar por sequência e acesso."],
 ["Comparações","Modelo limma com 187 proteínas vegetais com perfil em pelo menos 2 de 3 amostras por tratamento. Correção BH conjunta para os 561 pares."],
 ["Limite experimental","Todas as injeções de C precederam as demais. As diferenças entre tratamentos podem incluir efeitos da ordem das medições."],
 ["Fontes","18 arquivos RAW do projeto CD104. UniProt 2026_04 com Triticeae revisadas, SmR1, contaminantes e trigo de referência na contraprova."],
 ["Identificação","As três estimativas de q para espectro, peptídeo e conjunto de proteínas ficaram em até 1%. Um único peptídeo exclusivo basta para a inclusão."],
 ["Grupo","O código iniciado por T rastreia o conjunto de peptídeos exclusivos na busca ampliada. R identifica a busca revisada."],
 ["Referência","O banco vegetal revisado foi reconstruído. A referência de trigo usada na contraprova é Chinese Spring e pode diferir da cultivar CD104."],
 ["Sem exclusivos","Abrange grupos com vários acessos e casos de acesso isolado cuja sequência também ocorre em outros alvos após equiparar I e L."],
 ["Fora","Em Sem exclusivos, conta os membros que apresentaram peptídeo exclusivo em outra lista. A cobertura é do representante dentro do grupo."],
 ["Área de grupo","Na aba Sem exclusivos a intensidade usa os peptídeos atribuídos ao grupo. Não é possível repartir o sinal pelos membros."],
 ["Indistinguíveis","Reúne candidatos compatíveis com as mesmas sequências em todo o estudo. Os números de grupos e de classes não devem ser somados."]
];
make("Leitura","Como ler as medidas e os filtros","A folha Proteínas usa o banco ampliado. A folha Revisado conserva a análise solicitada para a tribo Triticeae.",
["Campo","Definição"],[31,111],guide,{}, {noTable:true,caps:[0],wr:1,role:"output"});
wb.recalculate();
console.log((await wb.inspect({kind:"table",range:"Proteínas!B6:L9",include:"values,formulas",tableMaxRows:4,tableMaxCols:11,maxChars:800})).ndjson.slice(0,800));
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:3},maxChars:200})).ndjson.slice(0,200));
await fs.writeFile(".cache/figuras/estrutura.json", JSON.stringify(meta));
for(const {tab,range} of meta.slice(11)){
 const preview=await wb.render({sheetName:tab,range,scale:0.62,format:"png"});
 await fs.writeFile(".cache/figuras/"+tab+".png",new Uint8Array(await preview.arrayBuffer()));
}
const xlsx=await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(out+"Proteomica_CD104.xlsx");
console.log('OK');

