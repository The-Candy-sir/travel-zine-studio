const {createCanvas}=require("@napi-rs/canvas"),fs=require("fs");const paint=
// Procedural travel posters. No external files, fonts or photographs.
(i) => {
 const canvas=createCanvas(1440,1480)
 const W=canvas.width=1440,H=canvas.height=([1,5,4,12].includes(i)?1480:[6,7,8,10,11,13,14,15,16].includes(i)?1570:920)
 const ctx=canvas.getContext('2d')
 ctx.scale(W/1000,W/1000)
 const h=1000*H/W
 let seed=i*109
 function random(){seed=seed*16807%2147483647;return seed/2147483647}
 const dark=[13,14,15,16].includes(i)
 const ink='#16354a', cream='#fff0cb', red='#d74727', gold='#f1ae32'
 function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
 function oval(x,y,r,s,c){ctx.fillStyle=c;ctx.beginPath();ctx.ellipse(x,y,r,s,0,0,Math.PI*2);ctx.fill()}
 function path(c,...v){ctx.fillStyle=c;ctx.beginPath();for(let a=0;a<v.length;a+=2)ctx.lineTo(v[a],v[a+1]);ctx.closePath();ctx.fill()}
 function line(c,w,...v){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();for(let a=0;a<v.length;a+=2)ctx.lineTo(v[a],v[a+1]);ctx.stroke()}
 function house(x,y,w,c){
   rect(x,y,w,h,c);path(red,x-6,y+3,x+w*.23,y-36,x+w-25,y-36,x+w+6,y+3)
   for(let a=x+12;a<x+w-17;a+=32)for(let b=y+18;b<h;b+=56){
     rect(a,b,16,31,random()>.65?'#547b76':ink);rect(a-3,b+30,22,4,cream)
   }
 }
 function boat(x,y,s){
   ctx.save();ctx.translate(x,y);ctx.scale(s,s)
   path(ink,-100,0,115,-5,80,23,-72,23)
   line(cream,4,-95,3,101,0);line(ink,4,0,-210,0,0)
   path(cream,-6,-201,-6,-14,-98,-17);path(i%2?gold:cream,8,-189,8,-15,89,-18)
   for(let n=0;n<10;n++)rect(-80+random()*120,30+random()*58,random()*65,3,'#ffffff88')
   ctx.restore()
 }
 function tower(x,y,s){
   ctx.save();ctx.translate(x,y);ctx.scale(s,s)
   path(ink,-170,0,-110,-42,-39,-65,60,-58,176,0)
   path(cream,-48,-52,-28,-280,28,-280,48,-52)
   path(red,-37,-185,37,-185,41,-141,-41,-141)
   rect(-43,-285,86,14,ink);rect(-28,-331,56,46,gold);rect(-5,-370,10,50,ink)
   path(red,-41,-330,0,-362,42,-330)
   rect(-7,-241,14,24,ink);rect(-7,-102,14,24,ink);ctx.restore()
 }
 rect(0,0,1000,h,dark?'#182942':i===1?'#76b6c9':'#91cbd3')
 let horizon=h*(.38+random()*.16)
 oval(170+random()*660,horizon*.45,76,76,dark?'#ffe0a3':'#fff1c5')
 for(let a=0;a<12;a++)rect(random()*1000,random()*horizon,random()*160+40,random()*9+2,'#fff5d755')
 path(dark?'#274357':'#478699',0,horizon,220,horizon-53,400,horizon-39,520,horizon-71,830,horizon-24,1000,horizon-82,1000,horizon,0,horizon)
 rect(0,horizon,1000,h,dark?'#174969':'#10788d')
 for(let n=0;n<230;n++)rect(random()*1000,horizon+random()*(h-horizon),random()*100,random()*5,dark?'#8cbac477':'#aee1d688')
 if([1,2,12,13,14,15,16,17].includes(i)){
   tower(150+random()*540,horizon+70, i===1?.84:.38+random()*.64)
   boat(i===1?320:210+random()*520,h*.8,1.15+random()*.46)
   boat(800,h*.62,.48)
   if(i===17||i===1){line(ink,52,3,0,3,h,1000,h,1000,0);rect(0,h-38,1000,39,ink)}
   if(i===1){path('#e58b54',0,h*.66,160,h*.81,114,h,0,h);path(ink,1000,h*.74,750,h*.88,665,h,1000,h)}
 }else if(i<9){
   boat(450,horizon+105,.5)
   for(let k=0;k<3;k++)for(let x=-50;x<1000;){
     let w=78+random()*112
     house(x,h*.66+102*k-random()*106,w,[cream,'#e59a63','#8cb2aa','#ffda8e'][Math.floor(random()*4)])
     x+=w+2
   }
   if(i!==3&&i!==6){
     line(ink,5,0,0,600,h*.23,1000,h*.21);line(ink,4,0,h*.21,1000,h*.10)
     const x=65+random()*370,y=h*.48
     line(ink,9,x+320,y,x+204,h*.17);rect(x,y,480,340,gold);rect(x-10,y-20,500,33,ink)
     rect(x,y+12,480,172,cream)
     for(let j=0;j<5;j++){rect(x+12+j*94,y+22,78,144,ink);path('#406373',x+12+j*94,y+22,x+90+j*94,y+22,x+12+j*94,y+133)}
     rect(x-7,y+328,494,40,ink);rect(x,y+199,480,11,red)
     oval(x+395,y+270,28,28,cream)
   }
 }else{
   rect(0,0,1000,h,'#df9f68')
   for(let x=0;x<1000;x+=88)rect(x,0,3,h,'#f4c690')
   path('#95402d55',0,0,550,0,150,h,0,h)
   let cx=i===10?688:320,cy=h*.49
   oval(cx+65,cy+80,215,210,'#85352177');oval(cx,cy,212,212,cream);oval(cx,cy,175,175,'#e2c69c')
   oval(cx+132,cy,60,34,cream);oval(cx,cy,134,134,'#fff7dc');oval(cx,cy,112,112,'#632916');oval(cx,cy,100,100,'#3a211b')
   for(let k=0;k<2;k++){
     let x=(cx>500?125:698)+k*120,y=h*.28+245*k
     oval(x+44,y+38,101,102,'#8b432d88');oval(x,y,108,108,'#f4651b')
     oval(x-10,y-10,91,91,'#f78923');path('#206457',x,y-90,x+55,y-148,x+137,y-154,x+75,y-85)
   }
 }
 const pixels=ctx.getImageData(0,0,W,H)
 for(let k=0;k<pixels.data.length;k+=4){const n=(random()-.5)*20;for(let j=0;j<3;j++)pixels.data[k+j]+=n}
 ctx.resetTransform();ctx.putImageData(pixels,0,0)
 return canvas.toDataURL('image/jpeg',.84).split(',')[1]
}
;for(let i=1;i<=17;i++)fs.writeFileSync("examples/art/"+String(i).padStart(2,"0")+".jpg",Buffer.from(paint(i),"base64"));
