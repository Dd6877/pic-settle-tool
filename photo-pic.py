from PIL import Image


def best_color(pix):
    pos=0
    smin=256*3*3
    for i in range(len(colist)):
        s=abs(pix[0]-colist[i][0])+abs(pix[1]-colist[i][1])+abs(pix[2]-colist[i][2])
        s*=colist[i][-1]
        if s<smin:
            smin=s
            pos=i
    pix=colist[pos]
    return pix

def color_analyse(pic,mode=1):
    if mode==1:
        pic=pic.convert("RGB")
        for x in range(pic.size[0]):
            for y in range(pic.size[1]):
                pixel = pic.getpixel((x, y))
                pixel = best_color(pixel)
                pic.putpixel((x, y), pixel)
                '''if pixel[0] < 16*10 and pixel[1] < 16*10 and pixel[2] < 16*10:
                    pic.putpixel((x, y), (16*12+15, 16*12+4, 16*11+2))
                if 16*10 < pixel[0] < 16*13 and 16*10 < pixel[1] < 16*12 and 16*5 < pixel[2] < 16*12:
                    pic.putpixel((x, y), (16*12+13, 16*11+14, 16*11+2))
                elif pixel[0] > 16*7 and (pixel[1] < 150 or pixel[2] < 150):
                    pic.putpixel((x, y), (16*13+8, 16*4, 16*12))
                elif pixel[0] < 150 and pixel[1] < 220 and pixel[2] > 16*10:
                    pic.putpixel((x, y), (16*6+9, 16*9, 16*12+9))
                elif pixel[0] < 128:
                    pic.putpixel((x, y), (0, 0, 0))
                else:
                    pic.putpixel((x, y), (255, 255, 255))'''
    elif mode==2:
        pic=pic.convert("L")
        for x in range(pic.size[0]):
            for y in range(pic.size[1]):
                pixel = pic.getpixel((x, y))
                if pixel > 128:
                    pic.putpixel((x, y), 255)
                else:
                    pic.putpixel((x, y), 0)
    return pic

colist=["C9B112","A4178A","2D5DA1","3298B0","B88168","000000","FFFFFF"]#input colors here
powerlist=[3,3,3,3,3,4,1]#powers of each color

for i in range(len(colist)):
    power=powerlist[i]
    colist[i] = tuple(int(colist[i][j:j+2], 16) for j in (0, 2, 4))
    colist[i] = colist[i] + (power,)

name="pic23.png"#input("Enter the file of the picture: ")
mode=1#int(input("Enter the mode (1 or 2): "))
file=Image.open(name)
print(file)

final=color_analyse(file, mode)
final.show()
final.save("final.png")
