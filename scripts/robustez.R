# Diagnóstico de dependência das estimativas em relação à ordem de aquisição e a cada raiz.
# A colocação do grupo inoculado no início impede separar todo efeito temporal do tratamento.
suppressPackageStartupMessages(library(limma))
args=commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
root=args[1]
readTab=function(f)read.delim(file.path(root,f),check.names=FALSE,quote="",comment.char="",stringsAsFactors=FALSE)
saveTab=function(d,f)write.table(d,file=file.path(root,f),quote=FALSE,sep="\t",na="NA",row.names=FALSE)
qc=readTab("qc.tsv")
ordem=c("CN_B","SN_A","SNI_C")
bio=unique(qc$biologica)
cond=factor(qc$condicao[match(bio,qc$biologica)],levels=ordem)
acq=as.numeric(as.POSIXct(qc$data_instrumento,format="%Y-%m-%dT%H:%M:%S",tz="UTC"))
qc$horas=(acq-min(acq))/3600
tm=sapply(bio,function(b)mean(qc$horas[qc$biologica==b]))
stopifnot(!anyNA(tm),length(bio)==9)
X=model.matrix(~0+cond);colnames(X)=ordem
X=cbind(X,tempo=as.numeric(scale(tm)))
stopifnot(qr(X)$rank==4)
C=makeContrasts(SN_A_vs_CN_B=SN_A-CN_B, SNI_C_vs_SN_A=SNI_C-SN_A,
                SNI_C_vs_CN_B=SNI_C-CN_B,levels=X)
saveTab(qc[order(acq),],"ordem_de_aquisicao.tsv")
analyze=function(strategy,family) {
  d=readTab(file.path(strategy,if(family)"perfil_nitrogenio.tsv" else "abundancia_relativa_log2.tsv"))
  d=d[d$teste,,drop=FALSE]
  if(nrow(d)==0)return(invisible(NULL))
  m=as.matrix(d[,bio,drop=FALSE]);storage.mode(m)="double"
  id=if(family)d$familia else d$grupo
  fit=lmFit(m,X)
  two=list(c("SN_A","CN_B"),c("SNI_C","SN_A"),c("SNI_C","CN_B"))
  rr=do.call(rbind,lapply(seq_along(two),function(k){
    cc=two[[k]]
    calc=function(skip)rowMeans(m[,cond==cc[1] & bio!=skip,drop=FALSE],na.rm=TRUE)-
      rowMeans(m[,cond==cc[2] & bio!=skip,drop=FALSE],na.rm=TRUE)
    orig=calc("")
    loo=do.call(cbind,lapply(bio[cond %in% cc],calc))
    b=as.numeric(fit$coefficients%*%C[,k])
    data.frame(grupo=id,contraste=colnames(C)[k],log2FC=orig,log2FC_com_tempo=b,
         mesmo_sentido_tempo=sign(b)==sign(orig),min_sem_uma=apply(loo,1,min),max_sem_uma=apply(loo,1,max),
         mesmo_sentido_sem_uma=apply(sign(loo)==sign(orig),1,all))
  }))
  f=if(family)"robustez_nitrogenio.tsv" else "robustez.tsv"
  saveTab(rr,file.path(strategy,f))
}
for (strategy in c("direta","alinhada",if(file.exists(file.path(root,"lfq_local.tsv")))"local"))for(family in c(FALSE,TRUE))analyze(strategy,family)
# Sem escolher alvos pelo resultado de um contraste, comparar os perfis completos.
# Estimador de distância quadrática entre médias que desconta a variação intragrupo.
geometry=function(strategy,family){
  d=readTab(file.path(strategy,if(family)"perfil_nitrogenio.tsv" else "abundancia_relativa_log2.tsv"))
  m=as.matrix(d[d$teste,bio,drop=FALSE]);storage.mode(m)="double"
  m=m[complete.cases(m),,drop=FALSE]
  if(nrow(m)<2)return(invisible(NULL))
  dist2=as.matrix(dist(t(m)))^2/nrow(m)
  result=do.call(rbind,lapply(c("nenhuma",bio),function(skip) {
    ix=lapply(ordem,function(g)which(cond==g & bio!=skip))
    inside=sapply(ix,function(i){
      a=dist2[i,i,drop=FALSE]
      mean(a[upper.tri(a)])
    })
    between=function(a,b) mean(dist2[ix[[a]],ix[[b]],drop=FALSE])
    corrected=function(a,b)between(a,b)-(inside[a]+inside[b])/2
    dAB=corrected(1,2);dBC=corrected(1,3);dAC=corrected(2,3)
    data.frame(raiz_retirada=skip,perfis_completos=nrow(m),bruta_AB=between(1,2),bruta_BC=between(1,3),bruta_AC=between(2,3),
       interna_A=inside[2],interna_B=inside[1],interna_C=inside[3],
       ajustada_AB=dAB,ajustada_BC=dBC,ajustada_AC=dAC,mais_proxima_de=if(dBC<dAC)"CN_B" else if(dBC>dAC)"SN_A" else "empate")
  }))
  saveTab(result,file.path(strategy,if(family)"distancias_nitrogenio.tsv" else "distancias.tsv"))
}
for (strategy in c("direta","alinhada",if(file.exists(file.path(root,"lfq_local.tsv")))"local"))for(family in c(FALSE,TRUE))geometry(strategy,family)

if(file.exists(file.path(root,"lfq_local.tsv"))){
  analyze("sem_plastidios",FALSE)
  geometry("sem_plastidios",FALSE)
}
