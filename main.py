from PIL import Image
from func import *


'''
name=input("Enter the file of the picture: ")
file=Image.open(name)
print(file)

mode=int(input("Enter the mode (1 or 2): "))
'''
name="reimu.png"
mode=1
file=Image.open(name)
'''
pic=file.convert("RGB")
for x in range(pic.size[0]):
    for y in range(pic.size[1]):
        pixel = pic.getpixel((x, y))
        print(pixel)
'''


if mode == 1:#彩色图片处理
    colist=[]#input colors here
    picked_pixels = pixel_picker(file)
    if picked_pixels:
        print("已选择 {} 种颜色:".format(len(picked_pixels)))
        for item in picked_pixels:
            rgb = item["rgb"]
            print(
                "  原图像素 ({}, {})  #{:02X}{:02X}{:02X}  RGB{}".format(
                    item["x"], item["y"], *rgb, rgb
                )
            )
            colist.append("{:02X}{:02X}{:02X}".format(*rgb))

    selected_color = pic_choose()
    if selected_color:
        colist.append(selected_color.lstrip("#").upper())

    if picked_pixels:
        print("调色板颜色数:", len(colist))
        print(
            "调色板:", ", ".join("#{0:02X}{1:02X}{2:02X}".format(*color[:3]) for color in colist)
        )

    if len(colist)>2:
        colcs=input("是否自动选择调色板颜色？(y/n): ")
        if colcs=="y":
            colist=color_auto_set(file,colist)
            print("自动选择后的调色板颜色数:", len(colist))
            print(
                "自动选择后的调色板:", ", ".join("#{0:02X}{1:02X}{2:02X}".format(*color[:3]) for color in colist)
            )
    else:
        print("调色板颜色数过少，将自动选择调色板颜色。")
        colist=color_auto_set(file,colist)

    print("最终调色板颜色:", colist)
    print(colist)
    final=RGB_analyse(file,colist)

elif mode == 2:#黑白图片处理
    final=BW_analyse(file)

final.show()
final.save("final.png")
