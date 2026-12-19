import cv2 as cv,numpy as np,json
for d in ['plain','guide','synced']:
 v=cv.VideoCapture(d+'/game.mp4')
 v.set(cv.CAP_PROP_POS_FRAMES,750)
 rows=[]
 for i in range(750,813):
  ok,im=v.read()
  assert ok
  roi=im[100:,624:656]
  ys,xs=np.where((roi[:,:,2]>222)&(roi[:,:,1]>212)&(roi[:,:,0]>70))
  if len(ys)>55:rows.append([i,round(float(np.median(ys))+100,1)])
 v.release()
 print(d,rows[::10],rows[-3:])
 near=min(rows,key=lambda p:abs(p[1]-565))
 print('nearest',near,'lead frames',809-near[0])
 json.dump(rows,open(d+'/track.json','w'))
