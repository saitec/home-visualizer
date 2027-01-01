# Every room as a box: name, floor, x0,x1,z0,z1. Used for reflections, exposure, plans and the Places list.
from math import inf
S0=.014494;S2=.017877
gx=lambda p:(p-451)*S0-9.144; gz=lambda p:(p-1854)*S0; sx=lambda p:(p-343)*S2-9.144; sz=lambda p:(p-1592)*S2
LV=[.457,4.115,7.772,11.43]
G=[('kitchen',-8.92,-3.9,-23.03,-18.02),('stairs',-3.9,3.61,-23.03,-16.6),('bedroom',3.61,8.92,-23.03,-16.58),('dining',-8.92,-3.7,-18.02,-11.4),('dress',3.61,7.13,-16.58,-13.03),('bath',3.61,8.92,-16.58,-11.1),('living',-8.92,-3.7,-11.4,-7.67),('drawing',1.4,8.92,-11.1,-5.85),('courtyard',-3.7,3.61,-16.6,-8.3),('foyer',-3.7,1.4,-8.3,-4.23),('pooja',-8.92,-3.7,-7.67,-1.4),('sitout',-3.7,1.4,-4.23,.2)]
U=[('back bedroom',-8.92,-3.76,-23.03,-17.93),('stairs',-3.76,3.62,-23.03,-16.6),('east bedroom',3.62,8.92,-23.03,-16.55),('landing',-8.92,-5.12,-17.93,-16.0),('gallery',-5.12,3.62,-16.6,-7.65),('baths',3.62,8.92,-16.55,-11.19),('study',-8.92,-5.12,-16.0,-7.65),('west bedroom',3.62,8.92,-11.19,-5.86),('garden room',-3.69,1.4,-7.65,-.1),('office',-8.92,-3.69,-7.65,-.8),('long table',1.4,8.92,-5.86,-.8)]
ROOMS=[(n,0,a,b,c,d) for n,a,b,c,d in G]+[(n,l,a,b,c,d) for l in(1,2) for n,a,b,c,d in U]+[('outside',-1,-60,60,-70,60)]
OUT=len(ROOMS)-1
def room_of(x,y,z):
    import numpy as np
    f=np.where(y<LV[1]-.1,0,np.where(y<LV[2]-.1,1,np.where(y<LV[3]-.1,2,9))); r=np.full(len(x),OUT)
    for i,(n,l,a,b,c,d) in enumerate(ROOMS[:-1]): r[(f==l)&(x>=a)&(x<=b)&(z>=c)&(z<=d)&(r==OUT)&(y>.3)]=i
    return r
