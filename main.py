from PIL import Image
from tkinter import Tk, filedialog
from func import *



root = Tk()
root.withdraw()
root.attributes("-topmost", True)
name = filedialog.askopenfilename(
    parent=root,
    title="选择图片",
    filetypes=[
        ("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp"),
        ("所有文件", "*.*"),
    ],
)
root.destroy()

if not name:
    raise SystemExit

file=Image.open(name)
print(file)

mode=int(input("Enter the mode (1 or 2): "))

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
            colist.append(tuple(int(c) for c in rgb))
    
    selected_colors = pic_choose()
    if selected_colors:
        print(selected_colors)
        colist.extend(tuple(int(c) for c in color) for color in selected_colors)

    if len(colist)>2:
        colcs=input("是否自动选择调色板颜色？(y/n): ")
        if colcs=="y":
            detail=int(input("请输入自动选色的精细程度：(10-100,数值越小越精细): "))
            colist=color_auto_set(file,colist,detail)
    else:
        print("调色板颜色数过少，将自动选择调色板颜色。")
        detail=int(input("请输入自动选色的精细程度：(10-100,数值越小越精细): "))
        colist=color_auto_set(file,colist,detail)

    final=RGB_analyse(file,colist)

elif mode == 2:#黑白图片处理
    final=BW_analyse(file)

final.show()
final.save("final.png")
