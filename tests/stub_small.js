// Stand-in detector that, like the real one, only notices the small cup when it's big enough in the picture it's given.
window.cocoSsd={load:async()=>({detect:async(src)=>{
 const full = !!src.videoWidth || (window.video && src.width === video.videoWidth && src.height === video.videoHeight);
 const VW = window.video ? video.videoWidth : 640, VH = window.video ? video.videoHeight : 360, sx=VW/640, sy=VH/360;
 const B=(x,y,ww,hh)=>[x*sx,y*sy,ww*sx,hh*sy];
 const m=window.__mode||'snap';
 const cup={class:'cup',score:.5,bbox:B(270,140,40,50)};
 if(m==='snap'){ if(!src.videoWidth && src.width < 500) return []; return [{class:'tv',score:.9,bbox:B(210,85,220,130)},{class:'keyboard',score:.8,bbox:B(250,230,150,30)},{class:'cell phone',score:.8,bbox:B(120,200,40,60)},{class:'couch',score:.9,bbox:B(40,280,380,70)},{class:'potted plant',score:.9,bbox:B(560,120,50,130)}, cup]; }
 const lm=[{class:'tv',score:.9,bbox:B(210,85,220,130)},{class:'keyboard',score:.8,bbox:B(250,230,150,30)},{class:'cell phone',score:.8,bbox:B(120,200,40,60)},{class:'couch',score:.85,bbox:B(40,280,380,70)}];
 if(full) return src.width ? lm : lm;                       // whole view: the cup is too small to notice
 // zoomed piece: report the cup in the piece's own coordinates, if it's in the piece and now big enough
 const r = (typeof devView !== "undefined" && devView.zoom) || [0,0,VW,VH], k = src.width / r[2];
 const b = cup.bbox, x = (b[0]-r[0])*k, y = (b[1]-r[1])*k, w = b[2]*k, h = b[3]*k;
 if(x < 0 || y < 0 || x+w > src.width || y+h > src.height || w / src.width < .1) return [];
 return [{class:'cup', score:.45, bbox:[x,y,w,h]}];
}})};
