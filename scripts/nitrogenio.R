# Análise exploratória de famílias da raiz, por semelhança funcional das anotações.
# Requer as saídas de comparar.R. Uma sequência por vez, com o mesmo peso por amostra.
args=commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
root=args[1]
readTab=function(f) read.delim(file.path(root,f),check.names=FALSE,quote="",comment.char="",stringsAsFactors=FALSE)
saveTab=function(d,f) write.table(d,file=file.path(root,f),quote=FALSE,sep="\t",na="NA",row.names=FALSE)
qc=readTab("qc.tsv")
ref=readTab("conjuntos.tsv")
ordem=c("CN_B","SN_A","SNI_C")
bio=unique(qc$biologica)
cond=factor(qc$condicao[match(bio,qc$biologica)],levels=ordem)
stopifnot(nrow(qc)==18, length(unique(qc$corrida))==18, length(bio)==9, all(table(qc$biologica)==2),all(table(cond)==3))
labels=c(GS="Glutamina sintetase",GOGAT_Fd="Glutamato sintase dependente de ferredoxina",
  GOGAT_NADH="Glutamato sintase dependente de NADH",GDH="Glutamato desidrogenase",
  NiR="Nitrito redutase dependente de ferredoxina",NR="Nitrato redutase",
  AS="Asparagina sintetase",AMT="Transportador de amônio",AlaAT="Alanina aminotransferase",
  AspAT="Aspartato aminotransferase")
patterns=c(GS="^glutamine synthetase",GOGAT_Fd="^glutamate synthase .*ferredoxin|^ferredoxin[- ]dependent glutamate synthase",
  GOGAT_NADH="^glutamate synthase .*NADH|^NADH[- ]dependent glutamate synthase",GDH="^glutamate dehydrogenase",
  NiR="^ferredoxin[- ]+(dependent )?nitrite reductase|^nitrite reductase .*ferredoxin",
  NR="^nitrate reductase",AS="^asparagine synthetase",AMT="^ammonium transporter",
  AlaAT="^alanine (aminotransferase|transaminase)",AspAT="^aspartate (aminotransferase|transaminase)")
classify=function(desc){
  matches=names(patterns)[vapply(patterns,function(p)all(grepl(p,desc,ignore.case=TRUE)),logical(1))]
  if(length(matches)==1)matches else NA_character_
}
ref$familia=vapply(strsplit(ref$descricao," / ",fixed=TRUE),classify,character(1))
ref=ref[!is.na(ref$familia) & grepl("planta",ref$atribuicoes),]
saveTab(ref,"grupos_nitrogenio.tsv")
psm=readTab("psm_filtrados.tsv")
psm=psm[psm$atribuicao=="planta" & psm$grupo %in% ref$grupo,]
psm$fam=ref$familia[match(psm$grupo,ref$grupo)]
psm$seq=chartr("I","L",psm$sequencia)
det=do.call(rbind,lapply(names(labels),function(f)do.call(rbind,lapply(bio,function(b){
  z=psm[psm$fam==f & psm$biologica==b,]
  data.frame(familia=f,enzima=unname(labels[f]),biologica=b,condicao=as.character(cond[match(b,bio)]),
             peptideos_distintos=length(unique(z$seq)),corridas_com_sinal=length(unique(z$corrida)))
}))))
saveTab(det,"deteccao_nitrogenio.tsv")
med=function(x)if(all(is.na(x))) NA_real_ else median(x,na.rm=TRUE)
analyze=function(strategy) {
  d=readTab(paste0("lfq_",strategy,".tsv"))
  d=d[d$grupo %in% ref$grupo,]
  d$familia=ref$familia[match(d$grupo,ref$grupo)]
  shift=readTab(file.path(strategy,"normalizacao.tsv"))
  stopifnot(identical(shift$corrida,qc$corrida))
  m=as.matrix(d[,qc$corrida]);storage.mode(m)="double"
  m=sweep(log2(m),2,shift$ajuste_log2)
  av=do.call(cbind,lapply(bio,function(b)rowMeans(m[,qc$biologica==b,drop=FALSE],na.rm=TRUE)))
  colnames(av)=bio
  av[!is.finite(av)]=NA_real_
  ok=Reduce("&",lapply(ordem,function(k)rowSums(is.finite(av[,cond==k,drop=FALSE]))>=2))
  idx=split(which(ok),d$sequencia_IL[ok])
  pep=matrix(NA_real_,length(idx),9,dimnames=list(names(idx),bio))
  for(i in seq_along(idx)){
    z=av[idx[[i]],,drop=FALSE]
    pep[i,]=apply(sweep(z,1,apply(z,1,med)),2,med)
  }
  fam=d$familia[match(rownames(pep),d$sequencia_IL)]
  saveTab(data.frame(familia=fam,peptideo=rownames(pep),pep),file.path(strategy,"peptideos_nitrogenio.tsv"))
  profile=matrix(NA_real_,length(labels),9,dimnames=list(names(labels),bio))
  for(f in names(labels)){
    z=pep[fam==f,,drop=FALSE]
    if(nrow(z)<2)next
    profile[f,]=apply(z,2,function(x)if(sum(is.finite(x))>=2)med(x) else NA_real_)
  }
  n=sapply(ordem,function(g)rowSums(is.finite(profile[,cond==g,drop=FALSE])))
  means=sapply(ordem,function(g)rowMeans(profile[,cond==g,drop=FALSE],na.rm=TRUE))
  colnames(n)=paste0("n_",ordem);colnames(means)=paste0("media_log2_",ordem)
  eligible=apply(n>=2,1,all)
  basic=data.frame(familia=names(labels),enzima=unname(labels),sequencias=as.integer(table(factor(fam,levels=names(labels)))),
        teste=eligible,n,means)
  saveTab(data.frame(basic,profile),file.path(strategy,"perfil_nitrogenio.tsv"))
  contrasts=list(c("SN_A","CN_B"),c("SNI_C","SN_A"),c("SNI_C","CN_B"))
  # Intervalos de Welch em log2. Correção conservadora para as dez famílias e três pares, mesmo nos painéis incompletos.
  r=do.call(rbind,lapply(contrasts,function(cc){
    stats=t(vapply(seq_len(nrow(profile)),function(i){
      if(!eligible[i])return(rep(NA_real_,4))
      a=na.omit(profile[i,cond==cc[1]])
      b=na.omit(profile[i,cond==cc[2]])
      delta=mean(a)-mean(b)
      if(var(a)+var(b)<1e-15)return(c(delta,rep(NA_real_,3)))
      t=t.test(a,b,paired=FALSE)
      c(delta,as.numeric(t$conf.int),t$p.value)
    },numeric(4)))
    data.frame(basic,contraste=paste(cc,collapse="_vs_"),log2FC=stats[,1],razao=2^stats[,1],
               IC95_inf_log2=stats[,2],IC95_sup_log2=stats[,3],p=stats[,4])
  }))
  r$q_BH_painel=p.adjust(r$p,method="BH",n=length(labels)*length(contrasts))
  saveTab(r,file.path(strategy,"comparacoes_nitrogenio.tsv"))
  cat(strategy,sum(eligible),"famílias comparáveis entre as três condições\n")
}
analyze("direta")
analyze("alinhada")
if(file.exists(file.path(root,"lfq_local.tsv")))analyze("local")
