# Nod from the cap's flag patch. Near profile, a nod rotates the side of his cap in the image, and the US-flag patch on the cap's
# left side is a rigid rectangle whose long edges we can measure. For each frame: find his red cap above the face box, fill its
# holes, take the non-red pixels inside it (the patch), and fit a rotated rectangle. Angle = long-edge angle in the image,
# positive = front of the patch (toward his face, image-left) raised.
import sys,csv,json,subprocess,numpy as np,cv2
W,H=1920,1080
def patch(fr,face):
  x0,y0,x1,y1=face; fw=x1-x0; cx=(x0+x1)/2
  X0,X1=int(max(0,cx-1.6*fw)),int(min(W,cx+1.6*fw)); Y0,Y1=int(max(0,y0-1.4*fw)),int(max(1,y0+0.4*fw))
  c=fr[Y0:Y1,X0:X1]; hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
  red=(((hsv[:,:,0]<8)|(hsv[:,:,0]>172))&(hsv[:,:,1]>130)&(hsv[:,:,2]>90)).astype(np.uint8)
  n,lab,st,_=cv2.connectedComponentsWithStats(red)
  if n<2: return None
  i=1+np.argmax(st[1:,4]); cap=(lab==i).astype(np.uint8)
  hull=np.zeros_like(cap); cs,_=cv2.findContours(cap,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
  cv2.drawContours(hull,[max(cs,key=cv2.contourArea)],-1,1,-1)
  hull=cv2.erode(hull,np.ones((3,3),np.uint8))
  # patch pixels: inside the cap outline, not red, and either bright (white stripes) or blue (canton)
  nonred=(hull>0)&(cap==0)&((hsv[:,:,2]>150)&(hsv[:,:,1]<90)|((hsv[:,:,0]>95)&(hsv[:,:,0]<130)&(hsv[:,:,1]>60)))
  nonred=cv2.morphologyEx(nonred.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
  n,lab,st,cen=cv2.connectedComponentsWithStats(nonred)
  best=None
  for j in range(1,n):
    a=st[j,4]/fw**2
    if 0.03<a<0.35:
      ys,xs=np.where(lab==j); r=cv2.minAreaRect(np.stack([xs,ys],1).astype(np.float32))
      (w,h)=r[1]
      if min(w,h)<3: continue
      ar=max(w,h)/min(w,h)
      if 1.1<ar<2.6 and (best is None or st[j,4]>best[0]): best=(st[j,4],r,ar,a)
  if not best: return None
  _,r,ar,a=best; (w,h),ang=r[1],r[2]
  if w<h: ang+=90
  ang=((ang+90)%180)-90            # long-edge angle, OpenCV y-down
  return dict(angle=-ang,aspect=ar,area=a,cx=r[0][0]+X0,cy=r[0][1]+Y0,box=cv2.boxPoints(r)+[X0,Y0])
