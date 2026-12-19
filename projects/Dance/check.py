import device,numpy as np
from PIL import Image,ImageDraw
d=device.Device(420)
im=Image.new('RGB',(1680,560),(15,13,20))
for i,angle in enumerate([0,90,180,-29]):
 a=d.draw(1,angle,0 if i<3 else 21,0 if i<3 else -20,8.88 if i<3 else 19,(35.73,73.7,0) if i<3 else (26,28,5),(540,720),b'\x55\x56\x76\xff'*(390*844))
 p=Image.fromarray(a)
 im.paste(p,(i*420,0),p)
im.save("notes/check.png")
