from PIL import Image, ImageTk
from tkinter import Tk, Canvas, Frame, Label, Button, Scrollbar, colorchooser
def best_color(pix,colist):
    pos=0
    smin=256*3*3
    for i in range(len(colist)):
        s=abs(pix[0]-colist[i][0])+abs(pix[1]-colist[i][1])+abs(pix[2]-colist[i][2])
        if s<smin:
            smin=s
            pos=i
    return colist[pos]

def RGB_analyse(pic,colist):
    pic=pic.convert("RGB")
    for x in range(pic.size[0]):
        for y in range(pic.size[1]):
            pixel = pic.getpixel((x, y))
            pixel = best_color(pixel,colist)
            pic.putpixel((x, y), pixel)
    return pic

def BW_analyse(pic):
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
    root.title("调色板选色器")
    root.geometry("340x320")
    root.resizable(False, False)

    Label(root, text="已选颜色", font=("Microsoft YaHei", 11, "bold")).pack(pady=(10, 5))
    color_list = []
    list_frame = Frame(root)
    list_frame.pack(padx=10)
    scrollbar = Scrollbar(list_frame)
    scrollbar.pack(side="right", fill="y")
    color_canvas = Canvas(
        list_frame,
        width=290,
        height=160,
        yscrollcommand=scrollbar.set,
        highlightthickness=1,
        highlightbackground="#cccccc",
    )
    color_canvas.pack(side="left")
    scrollbar.configure(command=color_canvas.yview)

    def refresh_list():
        color_canvas.delete("all")
        row_height = 32
        for index, rgb in enumerate(color_list):
            y = index * row_height
            fill = "#{:02X}{:02X}{:02X}".format(*rgb)
            color_canvas.create_rectangle(
                8, y + 6, 38, y + 26, fill=fill, outline="#555555"
            )
            color_canvas.create_text(
                48,
                y + 16,
                anchor="w",
                text="{}  RGB{}".format(fill, rgb),
                font=("Microsoft YaHei", 9),
            )
        color_canvas.configure(
            scrollregion=(0, 0, 290, max(160, len(color_list) * row_height))
        )

    def add_color():
        rgb, _ = colorchooser.askcolor(title="选择调色板颜色", parent=root)
        if rgb is not None:
            color = tuple(int(channel) for channel in rgb)
            if color not in color_list:
                color_list.append(color)
                refresh_list()

    def finish():
        root.destroy()

    def cancel(_event=None):
        color_list.clear()
        root.destroy()

    Button(root, text="添加颜色", command=add_color).pack(fill="x", padx=10, pady=(8, 3))
    Button(root, text="完成", command=finish).pack(fill="x", padx=10, pady=3)
    Button(root, text="取消", command=cancel).pack(fill="x", padx=10, pady=(3, 10))
    root.bind("<Escape>", cancel)
    root.protocol("WM_DELETE_WINDOW", cancel)

    root.mainloop()
    return tuple(color_list)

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

def color_auto_set(pic,colist,detail=50):
    coldic={pi: 1 for pi in colist}
    pic=pic.convert("RGB")
    for x in range(pic.size[0]):
        for y in range(pic.size[1]):
            pixel = pic.getpixel((x, y))
            ad=True
            fitcol=[]
            for pi in coldic.keys():
                fit=True
                for i in range(3):
                    if abs(pixel[i]-pi[i])>detail:
                        fit=False
                        break
                if fit:
                    ad=False
                    fitcol=pi
                    break
            if ad:
                coldic[pixel]=1
            else:
                colafter=[(fitcol[i]*coldic[fitcol]+pixel[i])//(coldic[fitcol]+1) for i in range(3)]
                colafter=tuple(int(c) for c in colafter)
                if colafter==fitcol:
                    coldic[fitcol]+=1
                else:
                    coldic[colafter]=coldic[fitcol]+1
                    coldic.pop(fitcol)
    finalist=[]
    lenth=0
    for i in coldic.keys():
        lenth+=coldic[i]
        if coldic[i]>pic.size[0]*pic.size[1]//len(coldic)//2:
            finalist.append(i)
    colist=finalist
    colist=colist_double_check(colist,detail)
    return colist

def colist_double_check(colist,detail=50):
    finlist=[]
    for i in range(len(colist)):
        if i in finlist:
            continue
        for j in range(i+1,len(colist)):
            fit=True
            for k in range(3):
                if abs(colist[i][k]-colist[j][k])>detail:
                    fit=False
                    break
        if not fit:
            finlist.append(colist[i])
    return finlist
