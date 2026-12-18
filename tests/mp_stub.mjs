function cocoLike(src){
 const w=src.videoWidth||src.width,h=src.videoHeight||src.height; const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.drawImage(src,0,0);const d=x.getImageData(0,0,w,h).data;
 const dark=i=>d[i]<16&&d[i+1]<16&&d[i+2]<16;
 let x0=w,y0=h,x1=0,y1=0,n=0; for(let y=0;y<h;y+=2)for(let xx=0;xx<w;xx+=2){const i=(y*w+xx)*4; if(dark(i)){n++; if(xx<x0)x0=xx;if(xx>x1)x1=xx;if(y<y0)y0=y;if(y>y1)y1=y;}}
 const sx=w/640, sy=h/360, out=[];
 if(src.videoWidth){ out.push({class:'cup',score:.9,bbox:[470*sx,210*sy,40*sx,50*sy]},{class:'potted plant',score:.9,bbox:[560*sx,120*sy,50*sx,130*sy]},{class:'couch',score:.9,bbox:[40*sx,280*sy,380*sx,70*sy]}); }
 else if(w>500){ out.push({class:'cup',score:.9,bbox:[470*sx,210*sy,40*sx,50*sy]},{class:'potted plant',score:.9,bbox:[560*sx,120*sy,50*sx,130*sy]},{class:'couch',score:.9,bbox:[40*sx,280*sy,380*sx,70*sy]}); }
 if(n>40){ const bh=y1-y0; let top=h,bot=0; const xr=x1-3; for(let y=0;y<h;y++){const i=(y*w+xr)*4; if(dark(i)){top=Math.min(top,y);bot=Math.max(bot,y);}}
   const ratio=(bot-top)/Math.max(1,bh); window.__ratio=ratio; if(ratio>0.88) out.push({class:'tv',score:.92,bbox:[x0,y0,x1-x0,y1-y0]}); }
 window.__dets=(window.__dets||0)+1; return out;}
export const FilesetResolver = { forVisionTasks: async (p) => ({ path:p }) };
export const ObjectDetector = { createFromOptions: async (fs, opts) => { window.__mpOpts = opts; return {
  detect(src){ const out = cocoLike(src); return { detections: out.map(d => ({ categories:[{ categoryName:d.class, score:d.score }], boundingBox:{ originX:d.bbox[0], originY:d.bbox[1], width:d.bbox[2], height:d.bbox[3] } })) }; } }; } };
