import cv2,numpy as np,os
from scipy.ndimage import gaussian_filter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../')
def load(path='sources/img/04_header.png',w=(.114,.587,.299)):
    """return luma ink map normalised so local bg=0 and mean solid ink=1"""
    im=cv2.imread(R+path).astype(np.float32); L=im@np.array(w,np.float32)
    t=(np.percentile(L,50)+np.percentile(L,99))/2
    m=cv2.dilate((L>t-12).astype(np.uint8),np.ones((9,9)))==0
    m=m.astype(np.float32); bg=gaussian_filter(L*m,14)/(gaussian_filter(m,14)+1e-4)
    return L-bg,m>0,im
