from PIL import Image, ImageDraw, ImageFilter
S = 1024
def grad(size, c1, c2, vertical=True):
    im = Image.new("RGB", (size[0], size[1]))
    px = im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            t = (y / size[1]) if vertical else ((x + y) / (size[0] + size[1]))
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return im
bg = grad((S, S), (84, 210, 255), (14, 78, 200), False)
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle((24, 24, S - 24, S - 24), radius=230, fill=255)
icon = Image.new("RGBA", (S, S), (0, 0, 0, 0)); icon.paste(bg, (0, 0), mask)
# glossy highlight
gl = Image.new("RGBA", (S, S), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
gd.ellipse((-180, -520, S + 180, 430), fill=(255, 255, 255, 70))
gl.putalpha(Image.composite(gl.split()[3], Image.new("L", (S, S), 0), mask))
icon = Image.alpha_composite(icon, gl)
# phone shadow + body
sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((300, 190, 724, 860), radius=90, fill=(5, 30, 90, 120))
icon = Image.alpha_composite(icon, sh.filter(ImageFilter.GaussianBlur(26)))
d = ImageDraw.Draw(icon)
d.rounded_rectangle((292, 160, 732, 844), radius=96, fill=(245, 250, 255, 255))
d.rounded_rectangle((312, 180, 712, 824), radius=80, fill=(12, 30, 70, 255))
scr = grad((364, 600), (120, 225, 255), (40, 110, 235), True)
m2 = Image.new("L", (364, 600), 0); ImageDraw.Draw(m2).rounded_rectangle((0, 0, 363, 599), radius=60, fill=255)
icon.paste(scr, (330, 212), m2)
d.rounded_rectangle((452, 196, 572, 222), radius=13, fill=(12, 30, 70, 255))
# glowing orb with gear-like ring
cx, cy = 512, 520
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=(255, 255, 255, 150))
icon = Image.alpha_composite(icon, glow.filter(ImageFilter.GaussianBlur(30)))
d = ImageDraw.Draw(icon)
d.ellipse((cx - 105, cy - 105, cx + 105, cy + 105), fill=(255, 255, 255, 255))
d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(30, 120, 240, 255))
d.polygon([(cx - 14, cy - 52), (cx + 30, cy - 52), (cx + 4, cy - 8), (cx + 34, cy - 8), (cx - 22, cy + 56), (cx - 6, cy + 8), (cx - 36, cy + 8)], fill=(255, 255, 255, 255))
d.rounded_rectangle((470, 770, 554, 784), radius=7, fill=(255, 255, 255, 230))
icon.save("assets/iDeviceStudio.png")
icon.save("assets/iDeviceStudio.ico", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("icon ok")
