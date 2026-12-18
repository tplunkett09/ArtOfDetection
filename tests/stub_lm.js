window.cocoSsd={load:async()=>({detect:async(src)=>{
 const w=src.videoWidth||src.width, sx=w/640, sy=(src.videoHeight||src.height)/360, B=(x,y,ww,hh)=>[x*sx,y*sy,ww*sx,hh*sy];
 const m=window.__mode||'snap', o=[];
 if(m==='snap'){ if(!src.videoWidth && w<500) return []; o.push(
   {class:'tv',score:.9,bbox:B(210,85,220,130)},{class:'potted plant',score:.9,bbox:B(560,120,50,130)},{class:'couch',score:.9,bbox:B(40,280,380,70)},
   {class:'cup',score:.9,bbox:B(470,215,70,85)},{class:'keyboard',score:.8,bbox:B(250,230,150,30)},{class:'cell phone',score:.8,bbox:B(120,200,40,60)}); return o; }
 const lm=[{class:'tv',score:.9,bbox:B(150,90,200,125)},{class:'keyboard',score:.8,bbox:B(190,235,140,30)},{class:'cell phone',score:.8,bbox:B(60,205,40,60)},{class:'couch',score:.85,bbox:B(20,285,360,65)}];
 if(m==='hunt') return lm.concat([{class:'cup',score:.85,bbox:B(410,40,70,85)}]);
 if(m==='nolm') return [{class:'cup',score:.85,bbox:B(410,40,70,85)}];
 if(m==='wrongside') return lm.concat([{class:'cup',score:.85,bbox:B(5,20,50,70)}]);
 return o;}})};
