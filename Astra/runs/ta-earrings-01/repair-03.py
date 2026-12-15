"""Shot-specific tracked patch. Use only ponytail pixels from this take below the solid gold stud."""
import numpy as np
from PIL import Image,ImageDraw
import sys
a=np.memmap('roi.rgb',dtype='uint8',mode='r').reshape(-1,360,400,3)
Y,X=np.mgrid[:360,:400]/2
def interp(i,d):return np.interp(i,list(d),list(d.values()))
def clamp(z):return np.clip(z,0,1)
def fix(i):
 f=a[i]
 if 29<=i<=71 or i<8:return f
 # projected bottom of the visible stud and neck edge, in half-size crop coordinates
 if i<29:
  y0=interp(i,{8:78,9:78,10:80,11:82,12:84,13:85,15:86,18:87,22:87,26:84,28:81})
  cx=interp(i,{8:120,10:125,12:130,15:128,18:124,22:124,24:122,26:116,28:112})
  edge=interp(i,{8:145,9:144,10:143,11:142,12:142,14:142,17:142,20:142,22:141,24:144,26:145,28:135})
  # follow the edge of the neck, keeping the original outline of the cheek
  depth=interp(i,{8:138,12:139,15:138,18:137,22:137})
  right=np.minimum(edge+.065*(Y-102)-1.3*np.maximum(0,Y-depth+4)**1.3/9,edge-(Y-depth)*2.7)
  left=cx-34
  alpha=clamp((X-left)/7)*clamp((Y-y0+1)/2)*clamp((right-X+1)/2.5)
  alpha*=clamp((Y-y0+3-abs(X-cx)*.43)/3)
  patch=a[18,np.clip((Y*2).astype(int),0,350),np.clip(((X-cx+67)*2).astype(int),0,192)]
  # soft neck colour behind the few swinging beads that crossed onto skin
  skin=clamp((X-edge+2)/4)*clamp((Y-92)/8)*clamp((143-Y)/7)*clamp((edge+29-X)/10)
  samp=f[np.clip((Y*2).astype(int),0,359),np.clip(((edge+30+(X-edge)*.08)*2).astype(int),0,399)]
  if i in [10,11,12,13,14,15,20,21,22,23,24]:
   # linearly extrapolate soft shadow of the neck underneath jewelry
   shade=f[284:287,292:300].mean((0,1))
   samp=shade[None,None,:]*(.82+.003*(Y[...,None]-90))*(1-clamp((X[...,None]-edge+2)/28))+samp*clamp((X[...,None]-edge+2)/28)
   f=f*(1-skin[...,None])+samp*skin[...,None]
 else:
  y0=interp(i,{72:81,76:70,80:74,84:83,86:81,90:78,94:68,97:65,101:76,105:82,110:84,115:81,119:80,128:80,131:90,134:96,136:96,140:85,143:82,147:86,151:89,156:87,160:76,163:75,166:73,171:76,175:80,181:76,185:80})
  r,g,b=f.astype(float).transpose(2,0,1)
  mask=(r-g>48)&((r-g)>(g-b)*1.19)&(r>145)&(b>64)&(X>83)
  xx=np.argmax(mask,axis=1)/2
  ys=np.arange(360)/2
  good=(ys>y0-28)&(ys<y0+55)&(xx>88)&(xx<174)
  for _ in range(3):
   curve=np.polyfit(ys[good]-y0,xx[good],2)
   good&=(abs(xx-np.polyval(curve,ys-y0))<4)
  edge=np.polyval(curve,Y-y0)-.3
  depth=interp(i,{72:125,76:113,80:117,84:128,91:125,95:107,98:112,102:126,111:127,116:126,125:126,128:127,132:139,135:145,139:139,142:132,147:135,151:139,155:138,160:124,163:115,167:112,171:120,175:125,182:115,185:110})
  left=interp(i,{72:108,76:101,79:98,82:107,86:99,91:99,94:103,96:97,99:103,102:104,105:96,108:100,113:96,116:91,120:104,124:96,128:95,131:103,135:102,140:90,144:97,149:91,152:87,157:102,160:94,165:98,168:101,172:94,176:95,181:104,185:105})
  left=left-10-(7 if i>=167 else 0)
  if i>=160:depth=interp(i,{160:132,164:123,167:125,171:135,175:132,179:130,185:128})
  bottom=np.minimum(depth+8+.10*(X-left),interp(i,{72:138,85:144,95:135,105:140,115:141,128:142,134:153,139:149,154:148,161:140,165:131,171:143,183:145})-.31*(X-137))
  left=left+np.maximum(0,(Y-y0-29)/17)**2*1.8+np.maximum(0,(y0+24-Y)/21)**2*7+1.5*np.sin(Y/4)
  y0=y0-interp(i,{72:6,84:3,88:0,98:4,110:3,115:3,129:5,133:1,136:1,139:3,146:1,157:4,170:7})
  alpha=clamp((X-left)/8)*clamp((Y-y0+1)/4)*clamp((Y-y0+9-abs(X-edge)*.48)/10)*clamp((edge-X+1.5)/2.5)*clamp((bottom-Y)/7)
  patch=a[18,np.clip((Y*2).astype(int),0,350),np.clip(((X-left+34)*2).astype(int),0,191)]*.83
 return (f*(1-alpha[...,None])+patch*alpha[...,None]).clip(0,255).astype('uint8')
if __name__=='__main__':
 if 'patch' in sys.argv:
  for i in range(240):
   n={21:24,22:27,33:31}.get(i,i)
   sys.stdout.buffer.write((fix(n) if n<186 else a[185]).tobytes())
 else:
  pics=[9,11,12,14,17,19,22,73,76,80,84,87,92,96,100,105,110,114,128,131,134,137,141,147,151,157,161,164,170,176,181,183]
  sheet=Image.new('RGB',(4*236,8*190))
  for j,i in enumerate(pics):
   im=Image.fromarray(fix(i)).crop((158,128,394,318));ImageDraw.Draw(im).text((0,0),str(i));sheet.paste(im,((j%4)*236,j//4*190))
  sheet.save('patch-proof.jpg',quality=94)

