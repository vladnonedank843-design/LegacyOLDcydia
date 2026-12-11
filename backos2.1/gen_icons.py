import os
OUT='icons/BackOS/scalable/apps'
import math
W='#fff'
def gear(cx=64,cy=64,n=8,ro=41,rb=31,rh=12):
    P=lambda r,a:(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)))
    d=''
    for i in range(n):
        a=i*360/n
        pts=[P(rb,a-14),P(ro,a-8),P(ro,a+8),P(rb,a+14)]
        d+=('M' if i==0 else 'L')+'%.2f %.2f '%pts[0]+'L%.2f %.2f L%.2f %.2f L%.2f %.2f '%(pts[1]+pts[2]+pts[3])
        nx=P(rb,a+360/n-14)
        d+='A%d %d 0 0 1 %.2f %.2f '%(rb,rb,nx[0],nx[1])
    d+='Z M%.2f %.2f a%d %d 0 1 0 %d 0 a%d %d 0 1 0 -%d 0Z'%(cx-rh,cy,rh,rh,2*rh,rh,rh,2*rh)
    return f'<path d="{d}" fill="#fff" fill-rule="evenodd" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><circle cx="{cx}" cy="{cy}" r="{rh+9}" fill="none" stroke="#6b7284" stroke-opacity=".28" stroke-width="3"/>'

# имя иконки: (цвет сверху, цвет снизу, глиф)
I={
'org.gnome.Calculator':('#ffb347','#ff5e3a',f'<rect x="26" y="24" width="76" height="26" rx="8" fill="{W}" fill-opacity=".9"/>'+''.join(f'<rect x="{26+c*27}" y="{60+r*20}" width="22" height="15" rx="5" fill="{W}" fill-opacity="{1 if (r,c)==(2,2) else .55}"/>' for r in range(3) for c in range(3))),
'org.gnome.Terminal':('#3a3f5c','#0d0f1a',f'<path d="M30 42 L56 64 L30 86" fill="none" stroke="#5CFFB0" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><rect x="64" y="82" width="34" height="9" rx="4.5" fill="{W}"/>'),
'org.gnome.Rhythmbox3':('#ff5e8a','#c2185b',f'<path d="M52 82V36l42-10v46" fill="none" stroke="{W}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><circle cx="42" cy="84" r="12" fill="{W}"/><circle cx="84" cy="74" r="12" fill="{W}"/>'),
'vlc':('#7c5cff','#2a1d9e',f'<circle cx="64" cy="64" r="36" fill="none" stroke="{W}" stroke-opacity=".5" stroke-width="7"/><path d="M54 46 L84 64 L54 82Z" fill="{W}" stroke="{W}" stroke-width="6" stroke-linejoin="round"/>'),
'org.gnome.eog':('#37e0a0','#0a8f9e',f'<rect x="24" y="28" width="80" height="72" rx="12" fill="none" stroke="{W}" stroke-width="7"/><circle cx="82" cy="52" r="8" fill="{W}"/><path d="M28 92 L52 64 L68 82 L80 70 L100 92Z" fill="{W}" fill-opacity=".9"/>'),
'org.gnome.Calendar':('#ffffff','#dfe6ff',f'<path d="M0 0H128V46H0Z" fill="#ff4d6d" clip-path="url(#c)"/><text x="64" y="38" font-family="Inter,sans-serif" font-weight="700" font-size="22" fill="#fff" text-anchor="middle">DEC</text><text x="64" y="94" font-family="Inter,sans-serif" font-weight="800" font-size="46" fill="#2a2d3e" text-anchor="middle">11</text>'),
'org.gnome.clocks':('#2c3150','#0b0d1a',f'<circle cx="64" cy="64" r="38" fill="none" stroke="{W}" stroke-width="7"/><path d="M64 38V64L82 74" fill="none" stroke="#6FE3FF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><circle cx="64" cy="64" r="5" fill="{W}"/>'),
'org.gnome.FileRoller':('#e8b25a','#a86a1e',f'<rect x="28" y="26" width="72" height="80" rx="12" fill="{W}" fill-opacity=".92"/>'+''.join(f'<rect x="{58 if i%2==0 else 66}" y="{30+i*10}" width="8" height="6" rx="2" fill="#a86a1e"/>' for i in range(5))+'<rect x="56" y="82" width="20" height="18" rx="5" fill="#a86a1e"/>'),
'org.gnome.DiskUtility':('#9aa3b5','#4a5163',f'<rect x="22" y="40" width="84" height="50" rx="12" fill="{W}"/><circle cx="48" cy="65" r="14" fill="none" stroke="#4a5163" stroke-width="6"/><circle cx="48" cy="65" r="3" fill="#4a5163"/><circle cx="90" cy="65" r="5" fill="#37e08a"/>'),
'gparted':('#25d0c0','#0a7d8f',f'<circle cx="64" cy="64" r="36" fill="{W}" fill-opacity=".35"/><path d="M64 64 L64 28 A36 36 0 1 1 33 82Z" fill="{W}"/><path d="M64 64 L33 82 A36 36 0 0 1 64 28Z" fill="{W}" fill-opacity=".6"/>'),
'org.gnome.SystemMonitor':('#4fd1ff','#1460e0',f'<rect x="22" y="28" width="84" height="72" rx="12" fill="none" stroke="{W}" stroke-opacity=".5" stroke-width="6"/><path d="M28 68 H48 L58 44 L72 90 L82 64 H100" fill="none" stroke="{W}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'),
'hardinfo':('#6a8dff','#2b3ec9',f'<circle cx="64" cy="64" r="38" fill="none" stroke="{W}" stroke-width="7"/><circle cx="64" cy="44" r="6" fill="{W}"/><rect x="58" y="56" width="12" height="34" rx="6" fill="{W}"/>'),
'firefox-esr':('#5ac8ff','#3a5bff',f'<circle cx="64" cy="64" r="37" fill="none" stroke="{W}" stroke-width="7"/><ellipse cx="64" cy="64" rx="15" ry="37" fill="none" stroke="{W}" stroke-width="6"/><path d="M28 64H100M34 46H94M34 82H94" fill="none" stroke="{W}" stroke-width="5" stroke-linecap="round"/>'),
'org.gnome.Nautilus':('#ffd35c','#ff9f1a',f'<path d="M20 44a10 10 0 0 1 10-10h24l10 12h34a10 10 0 0 1 10 10v36a10 10 0 0 1-10 10H30a10 10 0 0 1-10-10Z" fill="{W}" fill-opacity=".95"/><path d="M20 62h88v32a10 10 0 0 1-10 10H30a10 10 0 0 1-10-10Z" fill="#ff9f1a" fill-opacity=".35"/>'),
'org.gnome.Settings':('#a7aebd','#555c6e',gear()),
'org.gnome.tweaks':('#c46bff','#6a22d6',f'<g stroke="{W}" stroke-width="7" stroke-linecap="round"><path d="M28 44H100M28 64H100M28 84H100"/></g><circle cx="48" cy="44" r="9" fill="{W}"/><circle cx="82" cy="64" r="9" fill="{W}"/><circle cx="58" cy="84" r="9" fill="{W}"/>'),
}
os.makedirs(OUT,exist_ok=True)
for n,(a,b,g) in I.items():
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="c"><rect x="4" y="4" width="120" height="120" rx="30"/></clipPath></defs><rect x="4" y="4" width="120" height="120" rx="30" fill="url(#g)"/><rect x="4" y="4" width="120" height="58" rx="30" fill="url(#h)" clip-path="url(#c)"/>{g}<rect x="4.5" y="4.5" width="119" height="119" rx="29.5" fill="none" stroke="#fff" stroke-opacity=".25"/></svg>'''
    open(f'{OUT}/{n}.svg','w').write(s)
open('icons/BackOS/index.theme','w').write('''[Icon Theme]
Name=BackOS
Comment=BackOS icons
Inherits=Adwaita,hicolor
Directories=scalable/apps

[scalable/apps]
Size=128
MinSize=16
MaxSize=512
Type=Scalable
Context=Applications
''')
print(len(I),'icons')
