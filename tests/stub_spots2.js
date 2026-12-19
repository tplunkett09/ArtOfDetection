// Like your desk: zoomed-in pieces of the area photo also find small things (books, a mouse, a remote)
// that the whole view never sees during the hunt.
window.cocoSsd={load:async()=>({detect:async(src)=>{
 const w=src.videoWidth||src.width, sx=w/640, sy=(src.videoHeight||src.height)/360, B=(x,y,ww,hh)=>[x*sx,y*sy,ww*sx,hh*sy];
 const m=window.__mode||'snap', o=[];
 if(m==='snap'){ if(!src.videoWidth && w<500) return [{class:'book',score:.6,bbox:[20,20,60,40]},{class:'book',score:.55,bbox:[200,30,50,40]},{class:'mouse',score:.6,bbox:[100,120,30,20]},{class:'remote',score:.5,bbox:[150,60,40,15]},{class:'book',score:.5,bbox:[250,100,50,40]}]; o.push(
   {class:'tv',score:.9,bbox:B(210,85,220,130)},{class:'couch',score:.9,bbox:B(40,280,380,70)},
{class:'keyboard',score:.8,bbox:B(250,230,150,30)},{class:'cell phone',score:.8,bbox:B(120,200,40,60)}); return o; }
 const lm=[{class:'tv',score:.9,bbox:B(150,90,200,125)},{class:'keyboard',score:.8,bbox:B(190,235,140,30)},{class:'cell phone',score:.8,bbox:B(60,205,40,60)},{class:'couch',score:.85,bbox:B(20,285,360,65)}];
 if(m==='hunt') return lm;
 if(m==='nolm') return [{class:'cup',score:.85,bbox:B(410,40,70,85)}];
 if(m==='wrongside') return lm.concat([{class:'cup',score:.85,bbox:B(5,20,50,70)}]);
 return o;}})};
