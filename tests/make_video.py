import numpy as np, cv2, math
W,H,FPS,SEC = 640,360,30,8
rng=np.random.default_rng(1)
wall = (cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),6)*60+140).astype(np.uint8)
wall = cv2.cvtColor(wall, cv2.COLOR_GRAY2BGR); wall[...,0]=np.clip(wall[...,0].astype(int)-15,0,255)
# TV: black bezel + busy screen content (shapes) so it has trackable detail
tw,th=220,130
tv=np.zeros((th,tw,3),np.uint8)
scr=np.full((th-16,tw-16,3),30,np.uint8)
for i in range(40):
    c=tuple(int(x) for x in rng.integers(40,255,3)); x,y=int(rng.integers(0,tw-16)),int(rng.integers(0,th-16))
    if i%2: cv2.rectangle(scr,(x,y),(x+int(rng.integers(6,30)),y+int(rng.integers(6,20))),c,-1)
    else: cv2.circle(scr,(x,y),int(rng.integers(3,12)),c,-1)
cv2.putText(scr,'NEWS 9',(20,60),cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),2)
tv[8:-8,8:-8]=scr
src=np.float32([[0,0],[tw,0],[tw,th],[0,th]])
def pose(t):
    t=t%SEC
    if t<3: k=0
    elif t<6: k=(t-3)/3
    else: k=1-(t-6)/2
    s=math.sin(k*math.pi/2)
    cx=320-90*s; cy=150
    yaw=0.42*s                    # right edge shrinks (turning to the side)
    w=tw*(1-0.25*s); hl=th; hr=th*(1-yaw)
    x0=cx-w/2
    return np.float32([[x0,cy-hl/2],[x0+w,cy-hr/2],[x0+w,cy+hr/2],[x0,cy+hl/2]])
with open('scene.y4m','wb') as f:
    f.write(f'YUV4MPEG2 W{W} H{H} F{FPS}:1 Ip A1:1 C420jpeg\n'.encode())
    for i in range(FPS*SEC):
        t=i/FPS; dst=pose(t)
        M=cv2.getPerspectiveTransform(src,dst)
        fr=wall.copy()
        warped=cv2.warpPerspective(tv,M,(W,H)); mask=cv2.warpPerspective(np.ones((th,tw),np.uint8)*255,M,(W,H))
        fr[mask>0]=warped[mask>0]
        # static props for the scan: a "cup" and a "plant" patch, a "couch" band
        cv2.rectangle(fr,(470,210),(510,260),(200,200,220),-1); cv2.rectangle(fr,(560,120),(610,250),(40,120,50),-1)
        cv2.rectangle(fr,(40,280),(420,350),(60,70,120),-1)
        f.write(b'FRAME\n'); f.write(cv2.cvtColor(fr,cv2.COLOR_BGR2YUV_I420).tobytes())
        if i in (0,150): cv2.imwrite(f'frame{i}.png',fr)
print('ok')
