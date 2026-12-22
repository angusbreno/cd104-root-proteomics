library(grid)
marinho="#122E3B"; verde="#087A65"; areia="#F4F6F3"; cinza="#50656C"; azul="#416CAF"; roxo="#7B51A4"; terracota="#A44A2D"
bkg=function(x,y,w,h,col,r=12){
  grid.roundrect(x/1000,1-y/500,w/1000,h/500,just=c("left","top"),r=unit(r/1000,"npc"),gp=gpar(col=NA,fill=col))
}
legenda=function(x,y,txt,s=16,color=marinho,b=FALSE,align="left"){
  grid.text(txt,x=x/1000,y=1-y/500,just=c(align,"centre"),gp=gpar(fontfamily="sans",fontsize=s,fontface=if(b)"bold" else "plain",col=color))
}
iniciar=function(file,label,title,sub){
  png(paste0("resultados/figuras/",file,".png"),width=1500,height=750,res=108,type="cairo",bg=areia)
  bkg(0,0,1000,10,verde,0)
  legenda(38,45,"TRIGO   /   CD104      •      RAÍZES   /   21 DIAS",14,verde,TRUE)
  legenda(960,45,label,14,cinza,TRUE,"right")
  legenda(38,98,title,31,marinho,TRUE)
  legenda(38,139,sub,18,cinza)
}
fmt=function(x) format(x,big.mark=".",decimal.mark=",",trim=T)
pct=function(x) paste0(formatC(100*x,format="f",digits=1,decimal.mark=","),"%")
fechar=function(txt,txt2){
  bkg(32,392,936,84,marinho)
  legenda(53,419,txt,18,"white",TRUE)
  legenda(53,451,txt2,16,"#D1E3E5")
  dev.off()
}
comparar=function(ax,left,right,labels,notes,values,cores=c(azul,verde)){
  for(i in 1:2){
    y=190+(i-1)*98
    legenda(40,y,labels[i],18,marinho,TRUE)
    legenda(40,y+31,notes[i],15,cinza)
    bkg(382,y-5,450,29,"#DFE7E6")
    bkg(382,y-5,450*values[i]/ax,29,cores[i])
    legenda(960,y+8,c(left,right)[i],24,cores[i],TRUE,"right")
  }
}
