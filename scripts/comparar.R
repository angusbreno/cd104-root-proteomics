# Uso a partir de mae: Rscript --vanilla scripts/comparar.R resultados/sage/analise
suppressPackageStartupMessages(library(limma))
args=commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
root=args[1]
readTab=function(f) read.delim(file.path(root,f),check.names=FALSE,quote="",comment.char="",stringsAsFactors=FALSE)
saveTab=function(d,f) write.table(d,file=f,quote=FALSE,sep="\t",na="NA",row.names=FALSE)
qc=readTab("qc.tsv")
ref=readTab("conjuntos.tsv")
ordem=c("CN_B","SN_A","SNI_C")
bio=unique(qc$biologica)
cond=factor(qc$condicao[match(bio,qc$biologica)],levels=ordem)
stopifnot(nrow(qc)==18, length(unique(qc$corrida))==18, length(bio)==9, all(table(qc$biologica)==2),
          all(table(cond)==3),all(qc$condicao==as.character(cond[match(qc$biologica,bio)])))
X=model.matrix(~0+cond);colnames(X)=ordem
C=makeContrasts(SN_A_vs_CN_B=SN_A-CN_B, SNI_C_vs_SN_A=SNI_C-SN_A,
                SNI_C_vs_CN_B=SNI_C-CN_B,levels=X)
med=function(x) if(all(is.na(x))) NA_real_ else median(x,na.rm=TRUE)
aggregateMedian=function(x,index) {
  groups=split(seq_len(nrow(x)),index)
  out=t(vapply(groups,function(i) apply(x[i,,drop=FALSE],2,med),numeric(ncol(x))))
  colnames(out)=colnames(x)
  out
}
coverage=function(m) sapply(ordem,function(g) rowSums(is.finite(m[,cond==g,drop=FALSE])))
analyze=function(strategy) {
  dest=file.path(root,strategy)
  dir.create(dest,recursive=TRUE,showWarnings=FALSE)
  save=function(d,f) saveTab(d,file.path(dest,f))
  source=if(strategy=="sem_plastidios") "local" else strategy
  d=readTab(paste0("lfq_",source,".tsv"))
  if(strategy=="sem_plastidios"){
    # Sensibilidade conservadora por texto da anotação, sem presumir o tecido de origem.
    pattern="chloroplast|plastid|chlorophyll|photosyst|photosynth|light.harvest|ribulose|rubisco|plastocyanin|oxygen.evolv|thylakoid|ferredoxin|plastoglob|carotene|phytoene"
    exclude=ref[grepl(pattern,ref$descricao,ignore.case=TRUE) & ref$grupo %in% d$grupo,]
    save(exclude,"exclusoes_por_anotacao.tsv")
    d=d[!d$grupo %in% exclude$grupo,]
  }
  stopifnot(!anyDuplicated(d$peptidoforma), nrow(d)>0)
  mat=as.matrix(d[,qc$corrida]); storage.mode(mat)="double"
  mat[!is.finite(mat)|mat<=0]=NA_real_
  mat=log2(mat)
  # Fatores robustos por injeção usando peptidoformas vegetais de alta cobertura.
  common=rowSums(is.finite(mat))>=12
  if(sum(common)<20) stop("Poucas peptidoformas de alta cobertura para normalização")
  shift=apply(sweep(mat[common,,drop=FALSE],1,apply(mat[common,,drop=FALSE],1,med)),2,med)
  stopifnot(all(is.finite(shift)))
  adj=sweep(mat,2,shift)
  save(data.frame(corrida=names(shift),ajuste_log2=shift,referencias=sum(common),
          valores_finitos=colSums(is.finite(mat))),"normalizacao.tsv")
  corrs=do.call(rbind,lapply(bio,function(b){
    z=adj[,qc$biologica==b]
    i=complete.cases(z)
    data.frame(biologica=b,pares=sum(i),pearson=if(sum(i)>=3)cor(z[i,1],z[i,2]) else NA_real_,
               mediana_abs_dif_log2=med(abs(z[i,1]-z[i,2])))
  }))
  save(corrs,"replicas_tecnicas.tsv")
  # Média em log2 das duas medições técnicas. Se apenas uma foi observada, ela é preservada.
  av=sapply(bio,function(b) rowMeans(adj[,qc$biologica==b,drop=FALSE],na.rm=TRUE))
  av[!is.finite(av)]=NA_real_
  # Remover a resposta própria de cada peptidoforma antes de agregar. Não preencher ausências.
  ok=rowSums(is.finite(av))>=3
  av=av[ok,,drop=FALSE]; d=d[ok,]
  center=sweep(av,1,apply(av,1,med))
  forms=aggregateMedian(center,d$sequencia_IL)
  idx=d$grupo[match(rownames(forms),d$sequencia_IL)]
  stopifnot(!anyNA(idx))
  m=aggregateMedian(forms,idx)
  counts=as.integer(table(idx)[rownames(m)])
  nr=coverage(m)
  eligible=counts>=2 & apply(nr>=2,1,all)
  meta=ref[match(rownames(m),ref$grupo),c("grupo","genes","descricao")]
  stopifnot(!anyNA(meta$grupo))
  names(nr)=NULL
  save(data.frame(meta,sequencias_quantificadas=counts,teste=eligible,m,check.names=FALSE),"abundancia_relativa_log2.tsv")
  if(sum(eligible)<3) stop("Cobertura insuficiente para comparar os três grupos")
  m=m[eligible,,drop=FALSE]
  meta=meta[eligible,,drop=FALSE]
  n=coverage(m);colnames(n)=paste0("n_",ordem)
  means=sapply(ordem,function(g)rowMeans(m[,cond==g,drop=FALSE],na.rm=TRUE));colnames(means)=paste0("media_log2_",ordem)
  common.meta=data.frame(meta,sequencias_quantificadas=counts[eligible],n,means)
  # Modelo de um fator por conjunto proteico. Dois contrastes independentes definem a hipótese global.
  fit=lmFit(m,X)
  omnibus=eBayes(contrasts.fit(fit,C[,1:2,drop=FALSE]),trend=FALSE,robust=TRUE)
  global=data.frame(common.meta,F=omnibus$F,p=omnibus$F.p.value,
                    q_BH=p.adjust(omnibus$F.p.value,method="BH"))
  save(global[order(global$p),],"global.tsv")
  result=do.call(rbind,lapply(colnames(C),function(comp){
     mod=eBayes(contrasts.fit(fit,C[,comp,drop=FALSE]),trend=FALSE,robust=TRUE)
     b=mod$coefficients[,1]; p=mod$p.value[,1]
     margin=qt(.975,mod$df.total)*sqrt(mod$s2.post)*mod$stdev.unscaled[,1]
     data.frame(common.meta,contraste=comp,log2FC=b,razao=2^b,IC95_inf=b-margin,IC95_sup=b+margin,
                p=p,q_BH_por_contraste=p.adjust(p,method="BH"))
  }))
  result$q_BH_conjunto=p.adjust(result$p,method="BH")
  save(result[order(result$q_BH_conjunto,result$p),],"comparacoes.tsv")
  for (cc in colnames(C)){
    sub=result[result$contraste==cc,]
    save(sub[order(sub$p),],paste0(cc,".tsv"))
  }
  enough=complete.cases(m) & apply(m,1,sd)>0
  if(sum(enough)>=3){
    pca=prcomp(t(m[enough,,drop=FALSE]),center=TRUE,scale.=FALSE)
    pct=100*pca$sdev^2/sum(pca$sdev^2)
    save(data.frame(biologica=bio,condicao=cond,PC1=pca$x[,1],PC2=pca$x[,2],pct_PC1=pct[1],pct_PC2=pct[2],
         conjuntos_completos=sum(enough)),"pca.tsv")
  }
  stopifnot(nrow(result)==3*nrow(global),!anyNA(result$p),
    max(abs(result$log2FC[result$contraste==colnames(C)[3]]-result$log2FC[result$contraste==colnames(C)[1]]-
            result$log2FC[result$contraste==colnames(C)[2]]))<1e-6)
  cat(strategy,nrow(global),"conjuntos testáveis. Global BH < 5%:",sum(global$q_BH<.05),"\n")
  print(tapply(result$q_BH_conjunto<.05,result$contraste,sum))
  invisible(result)
}
direct=analyze("direta")
aligned=analyze("alinhada")
if(file.exists(file.path(root,"lfq_local.tsv"))){
  local_results=analyze("local")
  plastid_check=analyze("sem_plastidios")
}
res=merge(direct[,c("grupo","contraste","log2FC","q_BH_conjunto")],aligned[,c("grupo","contraste","log2FC","q_BH_conjunto")],
          by=c("grupo","contraste"),suffixes=c("_direta","_alinhada"),all=TRUE)
saveTab(res,file.path(root,"sensibilidade_alinhamento.tsv"))
capture.output(sessionInfo(),file=file.path(root,"versoes_R.txt"))
