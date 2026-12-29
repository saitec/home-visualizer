import sys; from PIL import Image,ImageDraw
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); I=[Image.open(f'{d}/{n}.png').convert('RGB') for n in sys.argv[4:]]; w,h=I[0].size; o=Image.new('RGB',(w*cols,h*-(-len(I)//cols)))
for i,m in enumerate(I): o.paste(m,(i%cols*w,i//cols*h))
o.save(out)
