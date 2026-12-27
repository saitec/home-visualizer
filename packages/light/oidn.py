import ctypes as C,numpy as np,glob,os,importlib.util
L=None
def init():
    global L,dev
    d=os.path.join(os.path.dirname(importlib.util.find_spec('bpy').origin),'lib','')
    for t in glob.glob(d+'libtbb.so*'): C.CDLL(t,C.RTLD_GLOBAL)
    C.CDLL(glob.glob(d+'libOpenImageDenoise_core*')[0],C.RTLD_GLOBAL); L=C.CDLL(d+'libOpenImageDenoise.so.2'); v=C.c_void_p
    L.oidnNewDevice.restype=v; L.oidnNewFilter.restype=v; L.oidnNewFilter.argtypes=[v,C.c_char_p]; L.oidnCommitDevice.argtypes=[v]; L.oidnSetSharedFilterImage.argtypes=[v,C.c_char_p,v,C.c_int]+[C.c_size_t]*5; L.oidnSetFilterBool.argtypes=[v,C.c_char_p,C.c_bool]
    for f in 'oidnCommitFilter','oidnExecuteFilter','oidnReleaseFilter': getattr(L,f).argtypes=[v]
    L.oidnGetDeviceError.argtypes=[v,C.POINTER(C.c_char_p)]; dev=L.oidnNewDevice(1); L.oidnCommitDevice(dev)
def lightmap(a):
    if L is None: init()
    h,w=a.shape; i=np.ascontiguousarray(np.repeat(a[:,:,None],3,2).astype(np.float32)); o=np.zeros_like(i); f=L.oidnNewFilter(dev,b'RT'); L.oidnSetFilterBool(f,b'hdr',True)
    L.oidnSetSharedFilterImage(f,b'color',i.ctypes.data,3,w,h,0,0,0); L.oidnSetSharedFilterImage(f,b'output',o.ctypes.data,3,w,h,0,0,0); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e=C.c_char_p(); 
    if L.oidnGetDeviceError(dev,C.byref(e)): raise RuntimeError(e.value)
    L.oidnReleaseFilter(f); return o.mean(2)
