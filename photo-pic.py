from PIL import Image, ImageTk
from tkinter import Tk, Canvas, Frame, Label, Button, Scrollbar, colorchooser


def best_color(pix):
    pos=0
    smin=256*3*3
    for i in range(len(colist)):
        s=abs(pix[0]-colist[i][0])+abs(pix[1]-colist[i][1])+abs(pix[2]-colist[i][2])
        s*=colist[i][-1]
        if s<smin:
            smin=s
            pos=i
    return colist[pos][:3]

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

def pic_choose():
    root = Tk()
    root.withdraw()
    try:
        _, selected_color = colorchooser.askcolor(title="选择调色板颜色", parent=root)
    finally:
        root.destroy()
    return selected_color


def pixel_picker(image):
    """Show an image and collect exact RGB values from clicked pixels."""
    rgba = image.convert("RGBA")
    background = Image.new("RGBA", rgba.size, "white")
    background.alpha_composite(rgba)
    rgb_image = background.convert("RGB")
    source_width, source_height = rgb_image.size

    root = Tk()
    root.title("图片选色器")
    window_width = 1120
    window_height = 700
    canvas_width = 780
    canvas_height = 590
    root.geometry("{}x{}".format(window_width, window_height))
    root.resizable(False, False)

    scale = min(canvas_width / source_width, canvas_height / source_height)
    display_width = max(1, round(source_width * scale))
    display_height = max(1, round(source_height * scale))
    image_x = (canvas_width - display_width) // 2
    image_y = (canvas_height - display_height) // 2
    display_image = rgb_image.resize((display_width, display_height), Image.Resampling.NEAREST)
    tk_image = ImageTk.PhotoImage(display_image)

    content = Frame(root)
    content.pack(fill="both", expand=True, padx=10, pady=10)

    image_frame = Frame(content, width=800, height=680)
    image_frame.pack(side="left", padx=10, pady=10)
    image_frame.pack_propagate(False)

    canvas = Canvas(image_frame, width=canvas_width, height=canvas_height,
                    cursor="crosshair", highlightthickness=1,
                    highlightbackground="#cccccc")
    canvas.pack()
    canvas.create_image(image_x, image_y, anchor="nw", image=tk_image)

    status = Label(
        image_frame,
        text="移动鼠标预览颜色；点击像素提取（不进行区域平均）",
        font=("Microsoft YaHei", 10),
    )
    status.pack(pady=(0, 8))

    side = Frame(content, width=280, height=680)
    side.pack(side="right", fill="y", padx=(0, 10), pady=10)
    side.pack_propagate(False)
    Label(side, text="已选颜色", font=("Microsoft YaHei", 11, "bold")).pack(anchor="w")

    list_frame = Frame(side)
    list_frame.pack(fill="x", pady=(5, 5))
    scrollbar = Scrollbar(list_frame)
    scrollbar.pack(side="right", fill="y")
    list_canvas = Canvas(list_frame, width=250, height=500,
                         yscrollcommand=scrollbar.set, highlightthickness=1,
                         highlightbackground="#cccccc")
    list_canvas.pack(side="left")
    scrollbar.configure(command=list_canvas.yview)

    picked = []
    finished = [False]
    selected_row = [-1]

    def source_point(event):
        x = min(display_width - 1, max(0, event.x - image_x))
        y = min(display_height - 1, max(0, event.y - image_y))
        source_x = min(source_width - 1, int(x * source_width / display_width))
        source_y = min(source_height - 1, int(y * source_height / display_height))
        return source_x, source_y

    def describe(pixel):
        return "#{:02X}{:02X}{:02X}  RGB({}, {}, {})".format(*pixel, *pixel)

    def refresh_list():
        list_canvas.delete("all")
        if not picked:
            list_canvas.create_text(125, 20, text="尚未选择颜色", fill="#666666")
            list_canvas.configure(scrollregion=(0, 0, 250, 40))
            return

        row_height = 34
        for index, item in enumerate(picked):
            y = index * row_height
            rgb = item["rgb"]
            fill = "#{:02X}{:02X}{:02X}".format(*rgb)
            if selected_row[0] == index:
                list_canvas.create_rectangle(1, y + 1, 249, y + row_height - 1,
                                             fill="#e8f2ff", outline="#66a3e0")
            list_canvas.create_rectangle(8, y + 7, 28, y + 27, fill=fill, outline="#555555")
            list_canvas.create_text(38, y + 17, anchor="w",
                                    text="{}  ({}, {})".format(fill, item["x"], item["y"]),
                                    font=("Microsoft YaHei", 9))
        list_canvas.configure(scrollregion=(0, 0, 250, len(picked) * row_height))

    def select_row(event):
        canvas_y = list_canvas.canvasy(event.y)
        selected_row[0] = min(len(picked) - 1, max(0, int(canvas_y // 34)))
        refresh_list()

    def choose(event):
        source_x, source_y = source_point(event)
        pixel = rgb_image.getpixel((source_x, source_y))
        if not any(item["rgb"] == pixel for item in picked):
            picked.append({"rgb": pixel, "x": source_x, "y": source_y})
            selected_row[0] = len(picked) - 1
            refresh_list()
            status.configure(
                text="已添加原图像素 ({}, {})  {}".format(source_x, source_y, describe(pixel))
            )

    def preview(event):
        source_x, source_y = source_point(event)
        pixel = rgb_image.getpixel((source_x, source_y))
        status.configure(
            text="原图像素 ({}, {})  {}".format(source_x, source_y, describe(pixel))
        )

    def undo():
        if picked:
            picked.pop()
            selected_row[0] = min(selected_row[0], len(picked) - 1)
            refresh_list()

    def remove_selected():
        if 0 <= selected_row[0] < len(picked):
            picked.pop(selected_row[0])
            selected_row[0] = min(selected_row[0], len(picked) - 1)
            refresh_list()

    def finish():
        if picked:
            finished[0] = True
            root.destroy()

    def cancel(_event=None):
        picked.clear()
        root.destroy()

    Button(side, text="撤销最后一个", command=undo).pack(fill="x", pady=(0, 3))
    Button(side, text="删除选中颜色", command=remove_selected).pack(fill="x", pady=(0, 3))
    Button(side, text="完成取色", command=finish).pack(fill="x", pady=(8, 3))
    Button(side, text="取消", command=cancel).pack(fill="x")

    canvas.bind("<Motion>", preview)
    canvas.bind("<Button-1>", choose)
    list_canvas.bind("<Button-1>", select_row)
    root.bind("<Escape>", cancel)
    root.protocol("WM_DELETE_WINDOW", cancel)

    refresh_list()
    root.mainloop()
    if finished[0]:
        return picked
    return None

colist=["423D36","F84256","90AECD","F990B9","C05F51","7799C9","F8CBCB","DED7D1","000000","FFFFFF"]#input colors here
powerlist=[2,2,3,2,2,2,2,2,2,2]#powers of each color

selected_color = pic_choose()
if selected_color:
    colist.append(selected_color.lstrip("#").upper())
    powerlist.append(2)
                
name=input("Enter the file of the picture: ")
file=Image.open(name)
print(file)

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
        powerlist.append(2)

for i in range(len(colist)):
    power=powerlist[i]
    colist[i] = tuple(int(colist[i][j:j+2], 16) for j in (0, 2, 4))
    colist[i] = colist[i] + (power,)

if picked_pixels:
    print("调色板颜色数:", len(colist))
    print(
        "调色板:", ", ".join("#{0:02X}{1:02X}{2:02X}".format(*color[:3]) for color in colist)
    )

mode=int(input("Enter the mode (1 or 2): "))
final=color_analyse(file, mode)
final.show()
final.save("final.png")
