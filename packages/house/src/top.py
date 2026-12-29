import pickle,collections
W=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+'/../out/web.pkl','rb'))
print('V',[(k,len(v[0])//1000) for k,v in sorted(W['V'].items(),key=lambda t:-len(t[1][0]))[:34]])
c=collections.Counter(); n=collections.Counter()
for (z,m),l in W['S'].items(): c[W['mesh'][m]['asset']+'/'+m]+=len(W['mesh'][m]['V'])*len(l); n[W['mesh'][m]['asset']+'/'+m]+=len(l)
print('S',[(k,v//1000,n[k]) for k,v in c.most_common(40)])
print('L',sum(len(v[0]) for v in W['L'].values()),[(k,len(v[0])//1000) for k,v in sorted(W['L'].items(),key=lambda t:-len(t[1][0]))[:12]])
