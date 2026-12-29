import fs from 'node:fs';
const photo='data:image/jpeg;base64,'+fs.readFileSync('photo.jpg').toString('base64')
const icon='data:image/png;base64,'+fs.readFileSync('../Source/assets/icon.png').toString('base64')
const art='data:image/png;base64,'+fs.readFileSync('out/Lucida-Camera-Art.png').toString('base64')
const cos=Math.cos,sin=Math.sin,pi=Math.PI
let seed=1727
function rand(){seed=seed*16807%2147483647;return seed/2147483647}
const rnd=(x)=>+x.toFixed(3)
const pts=[]
function ripple(x,y,X,Y,range){
 if(X-x<.8){pts.push([rnd(x),rnd(y)]);return}
 const h=(x+X)/2,k=(y+Y)/2+range*(rand()-.5)
 ripple(x,y,h,k,range*.65)
 ripple(h,k,X,Y,range*.65)
}
ripple(-2,1243,1202,1253,61)
function tear(amt){return 'M '+pts.map(([x,y])=>[x,rnd(y+(rand()-.5)*amt)].join(',')).join(' ')+' L 1202,1602 -2,1602 Z'}
let ticks=''
for(let i=0;i<120;i++){
 const t=i*3
 const l=i%10===0?22:(i%5===0?13:6)
 const w=i%10===0?2.6:(i%5===0?1.5:1)
 ticks+='<path d="M 0,-344 v-'+l+'" transform="rotate('+t+')" stroke="'+(i?'#fffbee':'#ff552a')+'" stroke-linecap="round" stroke-width="'+w+'" opacity="'+(i%5===0?.97:.55)+'"/>'
}
const ring=(r,c,strokeWidth,op=1)=>'<circle r="'+r+'" fill="none" stroke="'+c+'" stroke-width="'+strokeWidth+'" opacity="'+op+'"/>'
let caustic=''
for(let i of [0,180]){
 for(let j=0;j<6;j++){
  let w=36-j*4
  caustic+='<path transform="rotate('+(i-35)+')" d="M 312,-102 A 328 328 0 0 1 312,102" stroke-width="'+w+'" stroke="url(#shine)" fill="none" opacity="'+(.08+j*.035)+'"/>'
 }
}
const head=`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 1600" width="240mm" height="320mm">
<defs>
<clipPath id="badge"><path d="M269 1344 H366 C399 1344 415 1360 415 1393 V1485 C415 1518 399 1534 366 1534 H269 C236 1534 225 1518 225 1485 V1393 C225 1360 236 1344 269 1344 Z"/></clipPath>
<linearGradient id="ivory" x2=".4" y2="1"><stop stop-color="#fbf5e8"/><stop offset=".62" stop-color="#fffbf2"/><stop offset="1" stop-color="#f9f3e9"/></linearGradient>
</defs>`
const type=`<image x="225" y="1344" width="190" height="190" clip-path="url(#badge)" xlink:href="${icon}"/>
<text font-family="Noto Serif CJK SC" font-size="126" font-weight="700" y="1484" fill="#0b2b9f" x="454" letter-spacing="8">澄影相机</text></svg>`
const lensPhoto=`<defs>
<image id="photo" x="0" y="-280" width="1272" height="1696" xlink:href="${photo}"/>
<clipPath id="lens"><circle cx="600" cy="602" r="327.5"/></clipPath>
<radialGradient id="surface">
<stop stop-color="#fffbd2" stop-opacity="0"/>
<stop offset=".72" stop-color="#fffcd6" stop-opacity=".01"/>
<stop offset=".88" stop-color="#e8f5ff" stop-opacity=".025"/>
<stop offset=".924" stop-color="#101327" stop-opacity=".06"/>
<stop offset=".967" stop-color="#ced9ff" stop-opacity=".13"/>
<stop offset=".98" stop-color="#fcfaf1" stop-opacity=".43"/>
<stop offset=".992" stop-color="#152249" stop-opacity=".32"/>
<stop offset="1" stop-color="#fffef9" stop-opacity=".91"/>
</radialGradient>
<linearGradient id="edge" x1="0" y1=".2" x2="1" y2=".8">
<stop stop-color="#fffdf7"/><stop offset=".2" stop-color="#fff3de" stop-opacity=".5"/><stop offset=".44" stop-color="#fff"/><stop offset=".6" stop-color="#fbe6b4" stop-opacity=".58"/><stop offset=".83" stop-color="#edfbff"/><stop offset="1" stop-color="#ddd2fe"/></linearGradient>
<linearGradient id="shine" x1=".3" y1="0" x2=".5" y2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".32" stop-color="#fff56c" stop-opacity=".16"/><stop offset=".5" stop-color="#fffeda"/><stop offset=".7" stop-color="#f7bb61" stop-opacity=".18"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
</defs>
<use xlink:href="#photo"/>
<g clip-path="url(#lens)"><use xlink:href="#photo" transform="translate(600 602) scale(1.134) translate(-600 -602)"/></g>
<g transform="translate(600 602)">
<circle r="328" fill="url(#surface)"/>
${ring(328,'url(#edge)',3.1)}${ring(325,'#fffbee',1.8,.56)}${ring(322,'#efbe75',2.9,.37)}${ring(319,'#87b2e3',3.4,.25)}${ring(301,'#fff7d0',1.3,.28)}${ring(334,'#fffcf5',.8,.58)}
${caustic}${ticks}</g>
<path d="${tear(3)}" transform="translate(0 -4)" fill="#f7e8cc" opacity=".61"/>
<path d="${tear(4)}" transform="translate(0 -2)" fill="#fffdf0"/>
<path d="${tear(1)}" fill="url(#ivory)"/>
`
fs.writeFileSync('Photograph.svg',head+lensPhoto+type)
const artwork=`<defs><clipPath id="hero"><rect width="1200" height="1327"/></clipPath>
<linearGradient id="paper" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#faf4ea" stop-opacity="0"/><stop offset=".12" stop-color="#fbf5ec"/><stop offset="1" stop-color="#fcf6ec"/></linearGradient>
</defs><image x="0" y="0" width="1200" height="1600" clip-path="url(#hero)" xlink:href="${art}"/>
<rect x="0" y="1286" width="1200" height="314" fill="url(#paper)"/>`
fs.writeFileSync('Art.svg',head+artwork+type)
