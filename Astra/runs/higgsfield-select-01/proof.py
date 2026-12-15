from PIL import Image,ImageDraw
import json
items=json.load(open('queue.json'))
for s in range(0,len(items),120):
    sheet=Image.new('RGB',(12*84,10*144),'#111111')
    draw=ImageDraw.Draw(sheet)
    for i,x in enumerate(items[s:s+120]):
        p=(i%12)*84
        q=i//12*144
        try:
            im=Image.open('proof/'+x['id']+'.jpg')
            im.thumbnail((82,130))
            sheet.paste(im,(p,q))
        except:pass
        draw.text((p,q+129),str(s+i+1),'white')
    sheet.save('sheet%d.jpg'%(s//120),quality=86)
