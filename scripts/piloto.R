source("scripts/cartao.R")
contar=function(nome){
  a=read.delim(paste0("resultados/",nome,"/results.sage.tsv"),check.names=FALSE,quote="",comment.char="")
  c(total=sum(a$label==1 & a$spectrum_q<=.01),final=sum(a$label==1 & a$spectrum_q<=.01 & a$peptide_q<=.01 & a$protein_q<=.01))
}
v=contar('piloto')
iniciar("filtros","PILOTO     /     CN_B    •    B1_3","Onde entram os 11%?","Uma corrida de controle  ·  15.912 espectros MS2  ·  limite de 1% por nível")
comparar(.15,pct(v[1]/15912),pct(v[2]/15912),c("Filtro de espectro","Três filtros simultâneos"),c(paste(fmt(v[1]),"espectros identificados"),paste(fmt(v[2]),"com peptídeo e proteína aceitos")),v/15912)
fechar(paste("Os filtros adicionais retiraram",v[1]-v[2],"identificações."),"A contraprova troca o banco vegetal e mantém os critérios de busca iguais entre as duas versões.")
if(file.exists("resultados/piloto_ampliado/results.json")){
  res=rbind(contar("piloto_restrito"),contar("piloto_ampliado"))
  print(res)
  x=res[,2]/15912
  iniciar("contraprova","PILOTO     /     CN_B    •    B1_3","Quanto muda com a referência do trigo?","Mesmos 15.912 espectros MS2  ·  parâmetros idênticos  ·  três filtros de 1%")
  comparar(ceiling(10*max(x))/10,pct(x[1]),pct(x[2]),c("Triticeae revisadas","+ referência do trigo"),paste(fmt(res[,2]),"espectros identificados"),x)
  fechar(paste0("Diferença de ",formatC(diff(x)*100,digits=1,format="f",decimal.mark=",")," pontos percentuais no mesmo arquivo."),"Ambas as buscas incluem SmR1 e contaminantes. O piloto ainda não compara tratamentos.")
}
