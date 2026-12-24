#!/usr/bin/env python3
"""숨은그림 장면에서 앞 물건의 윤곽을 찾아 그림폴더/장면.pkl에 넣는다. tools/dense.py가 그 뒤에 물건을 숨긴다.

준비: pip install opencv-python-headless numpy onnxruntime, 그림폴더/sam에 MobileSAM(MIT) ONNX 두 개(mobile_sam_image_encoder.onnx, sam_mask_decoder_multi.onnx)
사용법: python3 tools/dense_masks.py 그림폴더 장면이름   (장면 하나에 3분쯤. 장면이 여럿이면 나눠서 함께 실행)"""
import pathlib, pickle, sys, time
import cv2
import numpy as np
import onnxruntime as ort

ART, NAME = pathlib.Path(sys.argv[1]), sys.argv[2]
o=ort.SessionOptions(); o.intra_op_num_threads=1
enc=ort.InferenceSession(str(ART / 'sam/mobile_sam_image_encoder.onnx'),o); dec=ort.InferenceSession(str(ART / 'sam/sam_mask_decoder_multi.onnx'),o)
im=cv2.imread(str(ART / f'{NAME}.png'))[...,::-1]; H,W=im.shape[:2]; T=900; out=[]; t0=time.time()
for y0 in (0,H-T):
    for x0 in (0,(W-T)//2,W-T):
        t=im[y0:y0+T,x0:x0+T]; big=cv2.resize(t,(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32); k=1024/T
        e=enc.run(None,{'input_image':big})[0]; seen=np.zeros((T,T),bool)
        for gy in range(22,T,45):
            for gx in range(22,T,45):
                if seen[gy,gx]: continue
                m,iou,_=dec.run(None,{'image_embeddings':e,'point_coords':np.array([[[gx*k,gy*k],[0,0]]],np.float32),'point_labels':np.array([[1,-1]],np.float32),'mask_input':np.zeros((1,1,256,256),np.float32),'has_mask_input':np.zeros(1,np.float32),'orig_im_size':np.array([256,256],np.float32)})
                for j in range(m.shape[1]):
                    s=m[0,j]; a=(s>0).sum()*(T/256)**2
                    if iou[0,j]<.9 or not 3500<a<70000: continue
                    if (s>1).sum()/max((s>-1).sum(),1)<.9: continue
                    b=cv2.resize(s,(T,T),interpolation=cv2.INTER_CUBIC)>0
                    if b[0].any() and y0>0 or b[-1].any() and y0==0 or b[:,0].any() and x0>0 or b[:,-1].any() and x0<W-T: continue
                    n,lab,st,_=cv2.connectedComponentsWithStats(b.astype(np.uint8)); 
                    if n<2: continue
                    q=1+st[1:,4].argmax(); x,y,w,h,ar=st[q]
                    if min(w,h)<45 or ar/(w*h)<.35: continue
                    out.append((x+x0,y+y0,(lab[y:y+h,x:x+w]==q),float(iou[0,j]))); seen|=lab==q
# 겹치는 것 덜기
out.sort(key=lambda r:-r[3]); keep=[]
for r in out:
    x,y,m,_=r; dup=False
    for X,Y,M,_ in keep:
        ax,ay=max(x,X),max(y,Y); bx,by=min(x+m.shape[1],X+M.shape[1]),min(y+m.shape[0],Y+M.shape[0])
        if bx<=ax or by<=ay: continue
        i=(m[ay-y:by-y,ax-x:bx-x]&M[ay-Y:by-Y,ax-X:bx-X]).sum()
        if i/(m.sum()+M.sum()-i)>.7: dup=True;break
    if not dup: keep.append(r)
pickle.dump(keep,open(ART / f'{NAME}.pkl', 'wb')); print(NAME,len(keep),round(time.time()-t0))
