import cv2,numpy as np,sys
r=[cv2.imread(f'out/r_{a}.jpg') for a in sys.argv[1:]]; cv2.imwrite('out/s.jpg',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
