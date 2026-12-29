import sys,ctypes as C,numpy as np; import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../light')); import oidn
def run(i):
    if oidn.L is None: oidn.init()
    L,dev=oidn.L,oidn.dev; h,w,_=i.shape; o=np.zeros_like(i); f=L.oidnNewFilter(dev,b'RT'); L.oidnSetFilterBool(f,b'hdr',True); L.oidnSetSharedFilterImage(f,b'color',i.ctypes.data,3,w,h,0,0,0); L.oidnSetSharedFilterImage(f,b'output',o.ctypes.data,3,w,h,0,0,0); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e=C.c_char_p()
    if L.oidnGetDeviceError(dev,C.byref(e)): raise RuntimeError(e.value)
    L.oidnReleaseFilter(f); return o
