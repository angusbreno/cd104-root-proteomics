# Verificação em memória. R, limma e statmod. Não altera os dados da pasta.
options(warn=1)
suppressPackageStartupMessages(library(limma))
pre="resultados/apresentacao/ampliado_unico_"
gettab=function(k)read.delim(paste0(pre,k,".tsv"),check.names=FALSE,quote="",comment.char="")
near=function(x,y)stopifnot(length(x)==length(y),all(abs(x-y)<1e-8*pmax(1,abs(y))))
z=gettab("modelo")
x=as.matrix(z[,3:11]); rownames(x)=z$Acesso
# Reconstrói desenho com base nos identificadores, sem depender da posição das colunas.
design=sapply(c('B','A','C'),function(j)as.integer(startsWith(colnames(x),j)))
cnt=is.finite(x)%*%design
x=x[apply(cnt,1,min)>=2,,drop=FALSE]
pairs=gettab("contrastes");f=gettab("global")
stopifnot(identical(f$Acesso,rownames(x)),nrow(x)==187)
C=cbind(A_B=c(-1,1,0),C_A=c(0,-1,1),C_B=c(-1,0,1));rownames(C)=colnames(design)
mod=lmFit(x,design)
alltests=eBayes(contrasts.fit(mod,C[,c(1,2)]),robust=TRUE)
near(alltests$F,f$F);near(alltests$F.p.value,f$p);near(p.adjust(alltests$F.p.value,"BH"),f$q)
for(nm in colnames(C)){
  p=pairs[pairs$par==nm,]
  stopifnot(identical(p$Acesso,rownames(x)))
  test=eBayes(contrasts.fit(mod,C[,nm,drop=FALSE]),robust=TRUE)
  tab=topTable(test,coef=1,number=Inf,sort.by="none",confint=.95)
  near(tab$logFC,p$log2FC);near(tab$P.Value,p$p)
  near(2^tab$CI.L,p$inferior);near(2^tab$CI.R,p$superior)
}
near(p.adjust(pairs$p,'BH'),pairs$q)
pc=gettab('pca3');v=x[complete.cases(x),]
s=svd(scale(t(v),center=TRUE,scale=FALSE));prop=100*s$d^2/sum(s$d^2)
for(j in 1:3){
 near(prop[j],pc[1,j+4])
 a=s$u[,j]*s$d[j];b=pc[,1+j];near(a*sign(sum(a*b)),b)
}
ora=read.delim('resultados/funcional/enriquecimento.tsv',quote='',comment.char='',check.names=FALSE)
fisher=phyper(ora[[9]]-1,ora[[8]],ora[[6]]-ora[[8]],ora[[7]],lower.tail=FALSE)
near(fisher,ora$p);near(p.adjust(fisher,'BH'),ora[[11]])
cat("OK. Reproduzidos",nrow(f),"testes globais,",nrow(pairs),"contrastes com intervalos,",nrow(ora),"testes de enriquecimento e três componentes de",nrow(v),"perfis.\n")
cat(R.version.string," / limma",as.character(packageVersion('limma'))," / statmod",as.character(packageVersion('statmod')),"\n")

