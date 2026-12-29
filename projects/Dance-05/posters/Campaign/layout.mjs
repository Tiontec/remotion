import fs from "node:fs";
const svg=(parent)=>parent
const ui='../Source/assets/ios.png', logo='../Source/assets/icon.png';
const pic={road:'../Source/assets/road.jpg',tree:'../Source/assets/tree.jpg',hill:'../Poster/photo.jpg',steps:'../../Promo1/Source/assets/steps.jpg',sun:'../Source/assets/P11.jpg'};
const w=1200,h=1600,black='#10100f',cream='#f8f6ed',white='#fffef9',gelb='#ffcd19',reel='#f14416';
const sans="Noto Sans CJK SC",serif="Noto Serif CJK SC",latin="Nimbus Sans",ital="Liberation Serif";
const rect=(x,y,w,h,fill,r=0,o=1,rest='')=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" opacity="'+o+'" '+rest+'/>';
const text=(s,x,y,size,c=black,face=sans,spacing=0,weight=700,stroke=0,extra='')=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" font-family="'+face+'" font-weight="'+weight+'" letter-spacing="'+spacing+'" fill="'+c+'" '+(stroke?'stroke="'+c+'" stroke-width="'+stroke+'" stroke-linejoin="round"':'')+' '+extra+'>'+s+'</text>';
const path=(d,c,w=2,extra='')=>'<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="none" '+extra+'/>';
const clip=(id,body,content)=>'<defs><clipPath id="'+id+'">'+body+'</clipPath></defs><g clip-path="url(#'+id+')">'+content+'</g>';
const circle=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>';
const img=(p,x,y,w,h)=>'<image x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" xlink:href="'+p+'"/>';
const use=(id,x=0,y=0,more='')=>'<use xlink:href="#'+id+'" x="'+x+'" y="'+y+'" '+more+'/>';
const group=(content,t='')=>'<g transform="'+t+'">'+content+'</g>';
const app=(x,y,s)=>clip('logo',rect(x,y,s,s,'white',s*.225),img(logo,x,y,s,s));
const focus=(x,y,size,col=gelb,thick=3)=>{
 let marks='';
 for(let i=0;i<4;i++)marks+=group(path('M-'+.26*size+' -'+size/2+' H-'+size/2+' V-'+size*.26,col,thick),'rotate('+(90*i)+')')
 return group(marks,'translate('+x+' '+y+')')
};
const defs=`<defs>
<linearGradient id="metal" x1="0" y1="0" x2=".91" y2="1">
<stop stop-color="#33322c"/><stop offset=".025" stop-color="#696960"/><stop offset=".054" stop-color="#fefefc"/><stop offset=".07" stop-color="#c3c3b9"/><stop offset=".14" stop-color="#565650"/><stop offset=".27" stop-color="#4c4c46"/><stop offset=".31" stop-color="#a8a89d"/><stop offset=".4" stop-color="#fefbf3"/><stop offset=".7" stop-color="#929288"/><stop offset=".81" stop-color="#54534f"/><stop offset=".93" stop-color="#f2f2ed"/><stop offset="1" stop-color="#494941"/>
</linearGradient>
<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#04080b" stop-opacity=".61"/><stop offset=".48" stop-color="#03080b" stop-opacity=".37"/><stop offset="1" stop-color="#061018" stop-opacity="0"/></linearGradient>
<linearGradient id="base" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#070709" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".64"/></linearGradient>
<linearGradient id="side" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#252526"/><stop offset=".35" stop-color="#87827b"/><stop offset=".54" stop-color="#d5d1bf"/><stop offset=".79" stop-color="#55554e"/><stop offset="1" stop-color="#949391"/></linearGradient></defs>`;
const doc=(content)=>'<svg width="240mm" height="320mm" viewBox="0 0 1200 1600" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'+defs+content+'</svg>';
const scene=(file='road',posY=992,scale=1.1,center=600)=>{
 const W=scale*1200,H=W*4/3;const centers={tree:[.5,.426],road:[.512,.473],hill:[.471,.52],steps:[.5,.5]};
 let [cx,cy]=centers[file]
 return '<defs><g id="scene">'+img(pic[file],Math.min(0,Math.max(1200-W,center-W*cx)),posY-H*cy,W,H)+'</g></defs>'
}
function hardware(){
 let out='';
 for(let [px,y,hh] of [[-58,470,95],[-58,683,186],[-58,918,190],[1215,779,298],[1215,1595,260]]){
 out+=rect(px,y,21,hh,'url(#side)',9)+rect(px+3,y+7,8,hh-14,'#ffffff',3,.16);
 }
 for (let [px,color] of [[48,'#171714'],[45,'#97948d'],[42,'url(#metal)'],[31,'#464541'],[29,'#181817'],[26,'#000000']])out+=rect(-px,-px,1179+2*px,2556+2*px,color,152+px)
 for(let px of [-46,1209])for(let py of [229,2290])out+=rect(px,py,16,15,'#393934',1,.96)
 return out;
}
function mobile(y,width,align=true,focusX=600,focusY=982,center=600,zoom=1){
 let s=width/1179,x=center-width/2;
 let t='translate('+x+' '+y+') scale('+s+')';
 let frame=group(hardware(),t)
 let uiLayer=group(clip('ios',rect(0,0,1179,2556,'white',151),img(ui,0,0,1179,2556)),t)
 let mask=clip('preview',rect(x,y+s*332,width,s*(1704-332),'white'),group(use('scene'),'translate('+focusX+' '+focusY+') scale('+zoom+') translate('+-focusX+' '+-focusY+')'))
 let ft=group(clip('scheme',rect(841,352,335,129,'white',61),img(ui,0,0,1179,2556)),'translate('+x+' '+y+') scale('+s+')');
 let mini=group(clip("mini",rect(77,2125,162,165,"white",32),img(pic.road,77,2100,162,216)),t); return frame+uiLayer+mask+ft+mini+focus(focusX,focusY,126,'#ffdd20',3.3)
}
const spacing='text-anchor="middle"';
function mast(fg=black,accent=reel){
 return app(69,78,174)+text('澄影相机',278,236,212,fg,sans,-4,700,6)+
 path('M76 301H1124',fg,2)+text('iOS   /   Android',78,389,62,fg,latin,-1,700)+circle(804,366,14,accent)+text('双端发布',842,390,63,fg,sans,11,700,1)
}
function main(which,mode=1){
 let gu=mode==1?995:956
 let n=scene(which,gu,1.16);
 let body=n+rect(0,0,1200,1600,cream)
 if(mode==1){
    body+=clip('h',rect(0,564,1200,1036,'white'),use('scene'))+mast()
    body+=mobile(488,560,true,600,gu)
 }else if(mode==2){
    body+=use('scene')+rect(0,0,1200,780,'url(#top)')+mast(white,gelb)+mobile(480,555,true,600,gu)
 }else {
    body+=clip('h',rect(0,579,1200,1021,'white'),use('scene'))+
      text('澄影相机',58,263,272,black,sans,-1,700,6)+app(67,344,112)+text('Lucida',207,426,78,black,ital,-1,400,1,'font-style="italic"')+
      text('双端发布',1136,416,77,black,sans,3,700,1,'text-anchor="end"')+mobile(517,542,true,600,gu+15)
 }
 return doc(body)
}
for (let [j,n,m] of [[1,'road',1],[2,'hill',2],[3,'tree',3]])fs.writeFileSync('c'+j+'.svg',main(n,m));
function topContent(color,hi=gelb,bar=0,logoX=74){
 let brand = app(logoX,70,105)+text('Lucida',logoX+132,154,95,color,ital,-3.4,400,1.3,'font-style="italic"');
 if (bar==1){
    brand+=text('iOS   +   Android',1125,120,38,color,latin,1,600,0,'text-anchor="end"')+text('双端发布',1125,172,44,color,sans,7,700,0,'text-anchor="end"')
 }else {
  brand+=circle(834,125,12,hi)+text('双端发布',869,148,61,color,sans,4,700,.5)
 }
 return brand
}
function mediumHeader(color=black,accent=reel,style=0){
 let main=topContent(color,accent,style)+text('澄影相机',65,409,268,color,sans,-1.5,700,.6)
 return main
}
function onPhoto(){
 let n=scene('hill',910,1.08)
 return doc(n+use('scene')+rect(0,0,1200,765,'url(#top)')+mediumHeader(white,gelb)+mobile(505,510,true,600,910))
}
function whiteBoard(){
 let n=scene('hill',933,1.03)
 return doc(n+rect(0,0,1200,1600,'#faf9f6')+clip('hero',rect(0,634,1200,966,'white'),use('scene'))+mediumHeader(black,reel)+mobile(501,511,true,600,933))
}
function band(){
 let n=scene('hill',902,1.13)
 let head=app(71,77,176)+text('澄影相机',287,244,210,black,sans,-3,700,.7)+text('iOS   +   Android',75,374,60,black,latin,-1,700)+circle(798,350,13,reel)+text('双端发布',836,375,66,black,sans,8,700,.7)
 return doc(n+rect(0,0,1200,1600,'#faf9f6')+clip('hero',rect(0,573,1200,1027,'white'),use('scene'))+head+mobile(464,532,true,600,902))
}
function flyer(){
 let n=scene('road',873,1.2)
 let head=app(77,59,119)+text('澄影相机',226,159,126,black,sans,-1,700,.4)
  +text('双端发布',1130,149,66,black,sans,8,700,.5,'text-anchor="end"')
 let im=clip('photo',rect(0,442,1200,885,white),use('scene'))
 return doc(n+rect(0,0,1200,1600,'#f5f4eb')+im+head+mobile(263,584,true,600,873)
 +text('iOS',74,1440,62,black,latin,-1,700)+text('Android',1128,1440,62,black,latin,-1,700,0,'text-anchor="end"'))
}
fs.writeFileSync('c4.svg',onPhoto());fs.writeFileSync('c5.svg',whiteBoard());fs.writeFileSync('c6.svg',band());fs.writeFileSync('c7.svg',flyer());
function refined(which='hill',mode=8){
 const sheet=mode===9?'#111210':mode===10?'#ffcb1a':'#f7f6f2';
 const ink=mode===9?'#faf9f4':'#121311';
 const accent=mode===9?'#ffcc1a':mode===10?'#161714':'#f2420b';
 const fly=mode===11;
 const iphone=fly?535:468;
 const posY=fly?465:516
 const join=posY+332*iphone/1179
 const glare=fly?930:914
 let n=scene(which,glare,1.16)
 let head=app(70,62,103)+text('Lucida',195,144,88,ink,ital,-3,400,1.3,'font-style="italic"')
    +text('iOS  +  Android',1128,133,48,ink,latin,-.8,700,0,'text-anchor="end"')
    +text('澄影相机',60,433,269,ink,sans,-2.6,700,.2)
 let base=n+rect(0,0,1200,1600,sheet)+clip('area',rect(0,join,1200,1600-join,'white'),use('scene'))
 const second=fly?354:365;
 if(fly){
   head=app(71,76,174)+text('澄影相机',290,241,212,ink,sans,-4.4,700,.6)+text('iOS  +  Android',76,second+23,60,ink,latin,-.3,700)+circle(785,second,13,accent)+text('双端发布',832,second+25,67,ink,sans,8,700,.5);
 }else{
   head+=text('双端',70,578,79,ink,sans,4,700)+text('发布',1131,578,79,ink,sans,4,700,0,'text-anchor="end"')+circle(269,549,12,accent)+circle(931,549,12,accent)
 }
 return doc(base+head+mobile(posY,iphone,true,600,glare))
}
function unique(which='hill'){
 const ink='#fffdfa';
 let n=scene(which,938,1.35)
 let head=app(76,78,130)+text('Lucida',231,181,110,ink,ital,-3.4,400,1,'font-style="italic"')
    +text('iOS  +  Android',1126,132,42,ink,latin,.4,500,0,'text-anchor="end"')
    +text('双端发布',1126,207,59,ink,sans,7,700,.5,'text-anchor="end"')
    +text('澄影相机',60,464,272,ink,sans,-3,700,0);
 return doc(n+use('scene')+rect(0,0,1200,909,'url(#top)')+rect(0,0,1200,910,'url(#top)',0,.53)+head+mobile(556,437,true,600,938))
}
for (let i of [8,9,10,11])fs.writeFileSync('c'+i+'.svg',refined(i===10?'road':'hill',i))
fs.writeFileSync('c12.svg',unique())
function finalConcept(which,style=0){
 let c=style===1?'#f8f6f0':'#111313';
 let ink=style===1?'#111312':'#f9f8f2';
 let Y=938,y0=537,W=452
 let top=scene(which,Y,style===3?1.42:1.11)
 let fg=app(74,69,105)+text('Lucida',198,151,91,ink,ital,-2.2,400,.8,'font-style="italic"')
 let bg=''
 let stamp=text('iOS  +  Android',517,141,42,ink,latin,0,500)+path('M 810 101 v 43',ink,2.5)+text('双端发布',851,146,63,ink,sans,7.7,700)
 let main=text('澄影相机',62,438,268,ink,sans,-2,700)
 if(style===3){
    fg=app(75,86,124)+text('Lucida',222,182,102,ink,ital,-2.6,400,.85,'font-style="italic"')
    stamp=text('双端发布',1121,145,65,ink,sans,6,700,.5,'text-anchor="end"')+text('iOS  +  Android',1114,206,43,ink,latin,.6,500,0,'text-anchor="end"');
    main=text('澄影相机',61,482,268,ink,sans,-2,700);
    bg=use('scene')+rect(0,0,1200,989,'url(#top)')+rect(0,0,1200,950,'url(#top)',0,.61)
    W=438; y0=589;
 }else{
    bg=rect(0,0,1200,1600,c)+clip('ai',rect(0,664,1200,936,white),use('scene'))
 }
 return doc(top+bg+fg+stamp+main+mobile(y0,W,true,600,Y))
}
for(let i of [1,2,3])fs.writeFileSync('c'+(12+i)+'.svg',finalConcept('hill',i));
let code=finalConcept('hill',1).replaceAll(/xlink:href="(\.\.[^"]+)"/g,(_,file)=>'xlink:href="data:image/'+(file.endsWith('jpg')?'jpeg':'png')+';base64,'+fs.readFileSync(file).toString('base64')+'"')
fs.writeFileSync('Final/Lucida-Press.svg',code)
