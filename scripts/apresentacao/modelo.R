# Comparações para acessos do trigo com pelo menos um peptídeo exclusivo.
suppressPackageStartupMessages(library(limma))
pre="resultados/apresentacao/ampliado_unico_"
tab=read.delim(paste0(pre,"modelo.tsv"),check.names=FALSE,quote="",comment.char="")
save=function(t,f)write.table(t,file=paste0(pre,f,".tsv"),quote=FALSE,row.names=FALSE,sep="\t")
x=as.matrix(tab[,3:11]);rownames(x)=tab$Acesso
conditions=factor(rep(c("B","A","C"),each=3),levels=c("B","A","C"))
X=model.matrix(~0+conditions);colnames(X)=levels(conditions)
n=sapply(levels(conditions),function(g)rowSums(is.finite(x[,conditions==g,drop=FALSE])))
pass=apply(n>=2,1,all)
x=x[pass,,drop=FALSE]
K=makeContrasts(A_B=A-B,C_A=C-A,C_B=C-B,levels=X)
fit=lmFit(x,X)
omni=eBayes(contrasts.fit(fit,K[,1:2]),robust=TRUE)
qc=data.frame(Acesso=rownames(x),F=omni$F,p=omni$F.p.value,q=p.adjust(omni$F.p.value,"BH"))
res=do.call(rbind,lapply(1:3,function(j){
  m=eBayes(contrasts.fit(fit,K[,j,drop=FALSE]),robust=TRUE)
  delta=m$coefficients[,1];d=qt(.975,m$df.total)*sqrt(m$s2.post)*m$stdev.unscaled[,1]
  data.frame(Acesso=rownames(x),par=colnames(K)[j],log2FC=delta,razao=2^delta,
     inferior=2^(delta-d),superior=2^(delta+d),p=m$p.value[,1],nB=n[pass,1],nA=n[pass,2],nC=n[pass,3],q_global=qc$q)
}))
res$q=p.adjust(res$p,'BH')
save(res,"contrastes");save(qc,"global")
ok=complete.cases(x) & apply(x,1,sd)>0
pc=prcomp(t(x[ok,]),scale.=FALSE)
v=100*pc$sdev^2/sum(pc$sdev^2)
save(data.frame(amostra=colnames(x),PC1=pc$x[,1],PC2=pc$x[,2],pct1=v[1],pct2=v[2]),"pca")
save(data.frame(amostra=colnames(x),PC1=pc$x[,1],PC2=pc$x[,2],PC3=pc$x[,3],pct1=v[1],pct2=v[2],pct3=v[3]),"pca3")
cat(nrow(x),'testadas',sum(ok),'completas',sum(qc$q<.05),'global','\n')
print(table(res$par[res$q<.05],res$log2FC[res$q<.05]>0))
stopifnot(max(abs(res$log2FC[res$par=='C_B']-res$log2FC[res$par=='A_B']-res$log2FC[res$par=='C_A']))<1e-6)

