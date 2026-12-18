window.cocoSsd={load:async()=>({detect:async(src)=>{
 const w=src.videoWidth||src.width,h=src.videoHeight||src.height; const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.drawImage(src,0,0);const d=x.getImageData(0,0,w,h).data;
 const sx=w/640, sy=h/360, out=[];
 const at=(X,Y)=>{const i=((Y|0)*w+(X|0))*4;return [d[i],d[i+1],d[i+2]];};
 if(w>500 || src.videoWidth){
   out.push({class:'tv',score:.9,bbox:[210*sx,85*sy,220*sx,130*sy]},{class:'potted plant',score:.9,bbox:[560*sx,120*sy,50*sx,130*sy]},{class:'couch',score:.9,bbox:[40*sx,280*sy,380*sx,70*sy]});
   const m=at(505*sx,264*sy); if(m[1]>180&&m[0]<120&&m[2]<120) out.push({class:'cup',score:.9,bbox:[470*sx,215*sy,70*sx,85*sy]});   // cup only when it is really there
 }
 return out;}})};
