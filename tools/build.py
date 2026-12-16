# Aliskanlik takipcisi masaustu widget'ini (Rainmeter skin) uretir.
# Paket hicbir kisisel bilgi icermez: aliskanliklar ve tikler kurulumdan sonra
# yalnizca kullanicinin bilgisayarinda (Rainmeter ayar klasoru) durur.
import os, sys, shutil, zipfile, struct, io
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dil import inc
import tema
from rozet import rozet

FONTS = os.environ.get('FONTS', '/mnt/project-files/masaustu-ortak/web/fonts')
out = '/tmp/al/out'
shutil.rmtree(out, ignore_errors=True)
NAME = 'Alışkanlık Defteri'
SK = 'AliskanlikDefteri'
base = f'{out}/{SK}'
R = '@Resources'
os.makedirs(f'{base}/{R}/Images'); os.makedirs(f'{base}/{R}/Fonts')
for f in os.listdir(FONTS):
    shutil.copy(f'{FONTS}/{f}', f'{base}/{R}/Fonts/{f}')


def w16(path, text):
    open(path, 'w', encoding='utf-16', newline='').write(text.replace('\r\n', '\n').replace('\n', '\r\n'))


w16(f'{base}/{R}/Variables.inc', "[Variables]\nBob=1\nLang=tr\nStartView=\n"
    "; boyut: 100, 125 ya da 150\nSize=\n"
    # ç/ğ/ş gibi harfli Windows kullanıcı adlarında Lua dosya açamazsa kayıtlar burada durur, güncellemede korunur
    + ''.join(f'KV_{SK}_{k}_txt=\n' for k in ('aliskanliklar', 'tema')))
lua = open(f'{HERE}/Aliskanlik.lua', encoding='utf-8').read()
assert '-- @PALETTES@' in lua
w16(f'{base}/{R}/Aliskanlik.lua', lua.replace('-- @PALETTES@', tema.lua_table()))
for lang in ('tr', 'en'):
    w16(f'{base}/{R}/Dil-{lang}.inc', inc(lang))

THEMES = tema.TONES
w16(f'{base}/{R}/Tema.inc', '[Variables]\n' + ''.join(f'{k}={v}\n' for k, v in tema.tema_vars('pastel', 'acik', 'pembe').items()))
SLOTCOL = ['236,150,143', '84,178,232', '96,196,150', '176,104,196', '242,196,72', '240,140,190']


# ---------- cute clipboard icon ----------
def rgb(s): return tuple(int(x) for x in s.split(','))


def icon(style, mode, theme, size=(56, 60)):
    p = tema.pal(style, mode, theme)
    sade = style == 'sade'
    card = rgb(p['Card'])
    rr = 11  # her tasarimda ayni yuvarlaklik
    S = 8
    W, H = 56 * S, 60 * S
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((5 * S, 12 * S, 53 * S, 59 * S), rr * S, fill=(rgb(p['Berry']) if mode == 'acik' else (0, 0, 0)) + (70 if mode == 'acik' else 130,))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2.2 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * S, 8 * S, 52 * S, 57 * S), rr * S, fill=card + (255,), outline=rgb(p['Pink2']), width=int(2 * S))
    # clip
    d.rounded_rectangle((18 * S, 3 * S, 38 * S, 14 * S), 4 * S, fill=rgb(p['Berry']))
    d.rounded_rectangle((24 * S, 6 * S, 32 * S, 9 * S), 1.5 * S, fill=card + (230,))
    # three habit rows: two ticked, one waiting
    for j, y in enumerate((20, 31, 42)):
        box = (11 * S, y * S, 20 * S, (y + 9) * S)
        if j < 2:
            d.rounded_rectangle(box, 3 * S, fill=rgb(p['Pink2']))
            d.line([(13.2 * S, (y + 4.6) * S), (15.2 * S, (y + 6.6) * S), (18.2 * S, (y + 2.4) * S)], fill=rgb(p['OnAcc']), width=int(1.8 * S), joint='curve')
        else:
            d.rounded_rectangle(box, 3 * S, fill=card, outline=rgb(p['Pink2']), width=int(1.6 * S))
        d.rounded_rectangle((24 * S, (y + 3) * S, (44 - 6 * (j == 1)) * S, (y + 6) * S), 1.5 * S, fill=rgb(p['Line'] if sade else p['Pink']))
    if sade:
        return im.resize(size, Image.LANCZOS)
    # sparkle top right
    sx, sy = 50 * S, 6 * S
    d.polygon([(sx, sy - 4 * S), (sx + 1 * S, sy - 1 * S), (sx + 4 * S, sy), (sx + 1 * S, sy + 1 * S), (sx, sy + 4 * S),
               (sx - 1 * S, sy + 1 * S), (sx - 4 * S, sy), (sx - 1 * S, sy - 1 * S)], fill=(255, 214, 102, 255))
    return im.resize(size, Image.LANCZOS)


# her boyut (%100 / %125 / %150) icin resimler kendi klasorunde, tam o boyutta cizilir (bkz. boyut.py)
import boyut
for key, z in boyut.SIZES:
    d = f'{base}/{R}/Images' + ('' if key == '100' else key)
    os.makedirs(d, exist_ok=True)
    px = lambda n: boyut.rpx(n, z)
    for st in tema.STYLES:
        for md in tema.MODES:
            for th in THEMES:
                icon(st, md, th, (px(56), px(60))).save(f'{d}/aliskanlik{tema.img_sfx(st, md, th)}.png')
                # baslik simgesi tam 28x30: Rainmeter buyuk resmi kucultunce bulaniklasir
                icon(st, md, th, (px(28), px(30))).save(f'{d}/aliskanlik-k{tema.img_sfx(st, md, th)}.png')
                if st == 'sade':  # baslik rozeti (Grafit)
                    bas = Image.new('RGBA', (px(28), px(30)), (0, 0, 0, 0))
                    bas.alpha_composite(rozet('pano', tema.TONE['sade', md][th][0], px(28)), (0, px(1)))
                    bas.save(f'{d}/bas{tema.img_sfx(st, md, th)}.png')

# ---------- ini ----------
S = []


def sec(name, **kv):
    S.append(f'[{name}]\n' + '\n'.join(f'{k}={v}' for k, v in kv.items()) + '\n')


OY = 70  # panel starts below the mini icon


def pill(name, group, x, y, w, text, action, fill='#PillF#', hover='#PillH#', color='#HeadInk#', h=28, size=9, stroke='#BodyS#'):
    sec(name + 'Bg', Meter='Shape', X=x, Y=y + OY, Shape=f'Rectangle 0.5,0.5,{w},{h},#PillR# | Fill Color {fill} | Stroke Color {stroke} | StrokeWidth 1',
        MouseOverAction=f'[!SetOption {name}Bg Shape "Rectangle 0.5,0.5,{w},{h},#PillR# | Fill Color {hover} | Stroke Color {stroke} | StrokeWidth 1"][!UpdateMeter {name}Bg][!Redraw]',
        MouseLeaveAction=f'[!SetOption {name}Bg Shape "Rectangle 0.5,0.5,{w},{h},#PillR# | Fill Color {fill} | Stroke Color {stroke} | StrokeWidth 1"][!UpdateMeter {name}Bg][!Redraw]',
        LeftMouseUpAction=action, DynamicVariables=1, Group=group, Hidden=1)
    sec(name, Meter='String', MeterStyle='StyTxt', X=x + w // 2, Y=y + OY + h // 2, StringAlign='CenterCenter', FontWeight='#W8#', FontSize=size,
        FontColor=color, Text=text, Group=group)


def txt(name, group, x, y, text, **kv):
    sec(name, Meter='String', MeterStyle='StyTxt', X=x, Y=y if isinstance(y, str) else y + OY, Text=text, Group=group, **kv)


def script(label, x, y, text, group, size=15, color='#HeadCol#', **kv):
    sec(label, Meter='String', MeterStyle='StyScript', X=x, Y=y if isinstance(y, str) else y + OY, FontSize=f'({size}*#HScale#)', FontColor=color,
        Text=text, Group=group, **kv)


def act(f): return f'[!CommandMeasure MeasureScript "{f}"]'


head = f"""[Rainmeter]
Update=100
AccurateText=1
DynamicWindowSize=1

[Metadata]
Name={NAME}
Information=Su, kitap, spor... Günlük alışkanlıklarını işaretle, serini büyüt.
Version=1.0

[Variables]
Sk={SK}
Lang=tr
@Include=#@#Variables.inc
@Include2=#@#Tema.inc
@Include3=#@#Dil-#Lang#.inc
Badge=
BadgeA=0
BadgeCol=194,24,91
PanelH=500
DateLbl=
FootY=150
ProgW=0
ProgTxt=
Msg=
Status=
BobTxt=
NewName=
NewGoal=
NewCh=
TabAF=229,143,177
TabAT=255,255,255
TabBF=0,0,0,0
TabBT=185,85,127
"""
for k in range(1, 8):
    head += f'W{k}=\n'
for r in range(1, 7):
    head += f'R{r}Q=\nR{r}Cnt=\nR{r}N=\nR{r}C=229,143,177\nR{r}F=0\nR{r}K=0\nR{r}Bg=255,255,255\nR{r}S=0\nR{r}SC=246,220,231\nR{r}SI=246,220,231\nR{r}B=\n'
    head += ''.join(f'R{r}D{k}A=0\n' for k in range(1, 8))
for s, col in enumerate(SLOTCOL, 1):
    head += f'S{s}G=\nS{s}GV=\nCol{s}={col}\nS{s}N=\nS{s}D=\nS{s}T=90,42,62\nS{s}X=\nS{s}DA=90\n'
for i in range(1, 6):
    head += f'Sw{i}A=0\n'
for c in range(1, 4):
    head += f'C{c}N=\nC{c}DV=\nC{c}Col=229,143,177\nC{c}Start=\nC{c}Cnt=\nC{c}Msg=\nC{c}Re=\nC{c}Del=\n'
    head += ''.join(f'C{c}D{d}F=255,255,255,0\nC{c}D{d}S=246,220,231,255\nC{c}D{d}T=160,113,134,255\nC{c}D{d}W=1.5\n' for d in range(1, 22))
head += 'ModeIco=☾\n'
S.append(head)

sec('MeasureScript', Measure='Script', ScriptFile='#@#Aliskanlik.lua', UpdateDivider=10)
sec('MeasureBob', Measure='Calc', Formula='(MeasureBob+1)%40')
sec('StyTxt', FontFace='#FontBody#', FontWeight='#W7#', FontSize=10, FontColor='#Ink#', AntiAlias=1, DynamicVariables=1, Hidden=1)
sec('StyScript', FontFace='#FontHead#', FontWeight=600, StringStyle='#HeadStyle#', FontSize=15, FontColor='#Berry#', AntiAlias=1,
    DynamicVariables=1, Hidden=1)

# ---------- mini icon ----------
# tam piksele yuvarla: yarim piksellik kayma resmi bulaniklastirir
bob = '(Round(3*#Bob#*Sin([MeasureBob]*PI/20)))'
sec('MeterMini', Meter='Image', ImageName='#@#Images\\aliskanlik#ImgSfx#.png', X=338, Y=f'(2+{bob})', W=56, H=60, AntiAlias=1,
    DynamicVariables=1, ToolTipText=f'{NAME}: #T_Tooltip#', LeftMouseUpAction=act('Toggle()'))
sec('MeterBadgeBg', Meter='Shape', X=380, Y=0, Shape='Ellipse 10,10,9 | Fill Color #BadgeCol#,#BadgeA# | Stroke Color #Card#,#BadgeA# | StrokeWidth 2',
    DynamicVariables=1, ToolTipText=f'{NAME}: #T_Tooltip#', LeftMouseUpAction=act('Toggle()'))
sec('MeterBadge', Meter='String', MeterStyle='StyTxt', X=390, Y=2, StringAlign='Center', FontWeight='#W9#', FontSize=8, FontColor='255,255,255',
    Text='#Badge#', Hidden=0, ToolTipText=f'{NAME}: #T_Tooltip#', LeftMouseUpAction=act('Toggle()'))

# ---------- panel frame ----------
shp = {'Shape': f'Rectangle 1.5,{OY + 1.5},397,(#PanelH#-3),#PanelR# | Fill Color #Paper# | Stroke Color #Frame# | StrokeWidth #FrameW#',
       'Shape2': f'Rectangle 2,{OY + 2},396,58,#HeadR# | Fill Color #HeadBg# | StrokeWidth 0',
       'Shape3': f'Rectangle 2,{OY + 30},396,30 | Fill Color #HeadBg# | StrokeWidth 0',
       # sade: dalgali kenar yerine ince cizgi
       'Shape4': f'Line 2,{OY + 60},398,{OY + 60} | Stroke Color #HeadLine#,(255-#ScA#) | StrokeWidth 1'}
for n in range(29):
    shp[f'Shape{n + 5}'] = f'Ellipse {7 + n * 14},{OY + 60},7,6 | Fill Color #Pink#,#ScA# | StrokeWidth 0'
sec('MeterBg', Meter='Shape', X=0, Y=0, DynamicVariables=1, Group='Panel', Hidden=1, **shp)
sec('MeterHeadIcon', Meter='Image', ImageName='#@#Images\\#HeadImg#.png', X=14, Y=OY + 13, W=28, H=30, AntiAlias=1,
    DynamicVariables=1, Group='Panel', Hidden=1)
script('MeterTitle', '#TitleX#', f'({OY}+31)', '#T_Title#', 'Panel', size=19, color='#HeadFg#', StringAlign='LeftCenter')
# baslik dugmeleri: yazi yerine yuvarlak simgeler (koyu/acik mod, ayarlar, kucult)
def icobtn(nm, x, text, action, tip, size=11):
    sh = 'Ellipse 14,14,13.5 | Fill Color {f} | Stroke Color #PillS# | StrokeWidth 1'
    sec(nm + 'Bg', Meter='Shape', X=x, Y=OY + 16, Shape=sh.format(f='#PillF#'),
        MouseOverAction=f'[!SetOption {nm}Bg Shape "{sh.format(f="#PillH#")}"][!UpdateMeter {nm}Bg][!Redraw]',
        MouseLeaveAction=f'[!SetOption {nm}Bg Shape "{sh.format(f="#PillF#")}"][!UpdateMeter {nm}Bg][!Redraw]',
        LeftMouseUpAction=action, ToolTipText=tip, DynamicVariables=1, Group='Panel', Hidden=1)
    sec(nm, Meter='String', MeterStyle='StyTxt', X=x + 14, Y=OY + 30, StringAlign='CenterCenter', FontFace='Segoe UI Symbol', FontWeight=400,
        FontSize=size, FontColor='#HeadFg#', Text=text, ToolTipText=tip, LeftMouseUpAction=action, Group='Panel')
icobtn('BtnMode', 288, '#ModeIco#', act('ToggleMode()'), '#T_ModeTip#')
icobtn('BtnSet', 322, '\u2699', act("Show('set')"), '#T_Settings#', size=12)
icobtn('BtnClose', 356, '\u2013', act("Show('mini')"), '#T_Minimize#')

# ---------- tabs: today / 21 days ----------
sec('MeterTabs', Meter='Shape', X=232, Y=OY + 70, Shape='Rectangle 0,0,154,26,#TabR# | Fill Color #Soft# | Stroke Color #Frame# | StrokeWidth 1.5',
    Shape2='Rectangle 2,2,75,22,#TabR2# | Fill Color #TabAF# | StrokeWidth 0', Shape3='Rectangle 77,2,75,22,#TabR2# | Fill Color #TabBF# | StrokeWidth 0',
    DynamicVariables=1, Group='Tabs', Hidden=1)
for nm, x, t, v, col in [('MeterTabA', 271, '#T_TabToday#', 'main', '#TabAT#'), ('MeterTabB', 347, '#T_Tab21#', 'ch', '#TabBT#')]:
    sec(nm, Meter='String', MeterStyle='StyTxt', X=x, Y=OY + 83, W=75, H=22, StringAlign='CenterCenter', FontSize=8.5, FontWeight='#W9#',
        FontColor=col, Text=t, SolidColor='0,0,0,1', LeftMouseUpAction=act(f"Show('{v}')"), Group='Tabs')

# ---------- MAIN: today's habits ----------
G = 'Main'
script('MeterDate', 16, 72, '#DateLbl#', G)
DOTX = [70 + 20 * k for k in range(7)]
for k in range(7):
    txt(f'MeterW{k + 1}', G, DOTX[k], 106, f'#W{k + 1}#', StringAlign='CenterCenter', FontSize=7, FontWeight='#W8#',
        FontColor='#Berry#' if k == 6 else '#Mute#')
txt('MeterLast7', G, DOTX[6] + 16, 106, '#T_Last7#', StringAlign='LeftCenter', FontSize=7, FontColor='#Mute#', FontFace='#FontMono#', StringCase='#Case#')
check = 'Path Chk | StrokeWidth 3 | Stroke Color #OnAcc#,#R{r}K# | Fill Color 0,0,0,0 | StrokeStartCap Round | StrokeEndCap Round | StrokeLineJoin Round'
for r in range(1, 7):
    y = 118 + 56 * (r - 1)
    g = f'R{r}'
    sec(f'MeterR{r}Card', Meter='Shape', X=14, Y=OY + y, Shape=f'Rectangle 0,0,372,50,#CardR# | Fill Color #R{r}Bg# | Stroke Color #Line# | StrokeWidth 1.5',
        DynamicVariables=1, Group=g, Hidden=1, LeftMouseUpAction=act(f'Tick({r})'))
    sec(f'MeterR{r}Tick', Meter='Shape', X=24, Y=OY + y + 10,
        Shape=f'Rectangle 2,2,26,26,#TickR# | Fill Color #R{r}C#,#R{r}F# | Stroke Color #R{r}C# | StrokeWidth 2.5',
        Shape2=check.format(r=r), Chk='9,15.5 | LineTo 13.5,20 | LineTo 21,10.5',
        DynamicVariables=1, Group=g, Hidden=1, LeftMouseUpAction=act(f'Tick({r})'))
    txt(f'MeterR{r}Q', g, 39, y + 25, f'#R{r}Q#', StringAlign='CenterCenter', FontSize=11, FontWeight='#W9#', FontColor=f'#R{r}C#',
        LeftMouseUpAction=act(f'Tick({r})'))
    txt(f'MeterR{r}Cnt', g, 212, y + 36, f'#R{r}Cnt#', StringAlign='LeftCenter', FontSize=8.5, FontWeight='#W9#', FontColor='#Berry#')
    sec(f'MeterR{r}Minus', Meter='Shape', X=252, Y=OY + y + 14, Shape=f'Rectangle 1,1,20,20,#BigR# | Fill Color #Card# | Stroke Color #R{r}C# | StrokeWidth 1.5',
        Shape2=f'Line 6.5,11,15.5,11 | Stroke Color #R{r}C# | StrokeWidth 2.2 | StrokeStartCap Round | StrokeEndCap Round',
        DynamicVariables=1, Group=f'M{r}', Hidden=1, ToolTipText='#T_MinusTip#', LeftMouseUpAction=act(f'Minus({r})'))
    txt(f'MeterR{r}Name', g, 64, y + 16, f'#R{r}N#', W=180, ClipString=1, StringAlign='LeftCenter', FontSize=10.5, FontWeight='#W8#',
        LeftMouseUpAction=act(f'Tick({r})'))
    for k in range(7):
        shp = {'Shape': f'Ellipse 9,9,5.5 | Fill Color #R{r}C#,#R{r}D{k + 1}A# | Stroke Color #R{r}C# | StrokeWidth 1.5'}
        if k == 6:
            shp['Shape2'] = 'Ellipse 9,9,8.5 | Fill Color 0,0,0,0 | Stroke Color #Pink2# | StrokeWidth 1'
        sec(f'MeterR{r}D{k + 1}', Meter='Shape', X=DOTX[k] - 9, Y=OY + y + 27, DynamicVariables=1, Group=g, Hidden=1,
            LeftMouseUpAction=act(f'Dot({r},{k + 1})'), **shp)
    # streak: little flame + number
    sec(f'MeterR{r}Fl', Meter='Shape', X=296, Y=OY + y + 9,
        Shape=f'Path Fl | Fill Color #R{r}SC# | StrokeWidth 0', Fl='8,0 | CurveTo 8,20,17,9,17,16 | CurveTo 8,0,-1,16,-1,9 | ClosePath 1',
        Shape2=f'Ellipse 8,14.5,3.5 | Fill Color #R{r}SI# | StrokeWidth 0',
        DynamicVariables=1, Group=g, Hidden=1, ToolTipText=f'#R{r}B#')
    txt(f'MeterR{r}St', g, 318, y + 19, f'#R{r}S#', StringAlign='LeftCenter', FontSize=14, FontWeight='#W9#', FontColor='#HeadInk#',
        ToolTipText=f'#R{r}B#')
    txt(f'MeterR{r}StL', g, 296, y + 38, '#T_Streak#', StringAlign='LeftCenter', FontSize=7.5, FontColor='#Mute#', FontFace='#FontMono#', StringCase='#Case#')
txt('MeterEmpty', 'Empty', 200, 130, '#T_Empty#', W=360, ClipString=2, StringAlign='CenterCenter', FontSize=9, FontColor='#Mute#')
# footer: today's progress
FY = '(#FootY#+%d)'
txt('MeterProg', 'Foot', 18, FY % (OY + 8), '#ProgTxt#', StringAlign='LeftCenter', FontSize=9, FontWeight='#W9#', FontColor='#Berry#')
script('MeterMsg', 384, FY % (OY - 3), '#Msg#', 'Foot', size=13, StringAlign='Right')
sec('MeterProgBg', Meter='Shape', X=14, Y=FY % (OY + 22),
    Shape='Rectangle 0,0,372,12,#BarR# | Fill Color #Soft# | Stroke Color #Frame# | StrokeWidth 1',
    Shape2='Rectangle 0,0,#ProgW#,12,#BarR# | Fill Color #Pink2# | StrokeWidth 0', DynamicVariables=1, Group='Foot', Hidden=1)

# renk noktalari ana ekranin altinda: ayarlara girmeden renk degisir
for i in range(1, 6):
    sec(f'MeterHSw{i}', Meter='Shape', X=14 + (i - 1) * 24, Y=FY % (OY + 46), DynamicVariables=1, Group='Main', Hidden=1, ToolTipText=f'#DotN{i}#',
        Shape=f'Ellipse 10,10,9 | Fill Color 0,0,0,0 | Stroke Color #Ink#,#Sw{i}A# | StrokeWidth 1.5',
        Shape2=f'Ellipse 10,10,6.5 | Fill Color #Dot{i}# | StrokeWidth 0',
        LeftMouseUpAction=act(f'SetTheme({i})'))
# ---------- SETTINGS ----------
G = 'Set'
sec('MeterSBack', Meter='String', MeterStyle='StyTxt', X=20, Y=OY + 72, FontSize=9, FontWeight='#W8#', FontColor='#Berry#', Text='#T_Back#',
    SolidColor='0,0,0,1', LeftMouseUpAction=act("Show('main')"), Group=G)
script('MeterSL1', 20, 94, '#T_MyHabits#', G)
txt('MeterSInfo', G, 20, 122, '#T_EditInfo#', W=360, H=32, ClipString=2, FontSize=8.5, FontColor='#Mute#')
inp = dict(Measure='Plugin', Plugin='InputText', FontFace='#FontBody#', FontSize=10, FontColor='#Ink#', SolidColor='#Soft#',
           FocusDismiss=1, DynamicVariables=1)
# note: FocusDismiss must stay 1, an InputText box left open freezes the rest of the widget
for s in range(1, 7):
    y = 158 + 40 * (s - 1)
    sec(f'MeterS{s}Dot', Meter='Shape', X=20, Y=OY + y + 7, Shape=f'Ellipse 8,8,7 | Fill Color #Col{s}#,#S{s}DA# | StrokeWidth 0',
        DynamicVariables=1, Group=G, Hidden=1)
    sec(f'MeterS{s}Box', Meter='Shape', X=42, Y=OY + y, Shape='Rectangle 0,0,250,30,#BoxR# | Fill Color #Soft# | Stroke Color #Frame# | StrokeWidth 1.5',
        DynamicVariables=1, Group=G, Hidden=1, LeftMouseUpAction=f'[!CommandMeasure MeasureIn{s} "ExecuteBatch 1"]')
    sec(f'MeterS{s}GBox', Meter='Shape', X=298, Y=OY + y, Shape='Rectangle 0,0,54,30,#BoxR# | Fill Color #Soft# | Stroke Color #Frame# | StrokeWidth 1.5',
        DynamicVariables=1, Group=G, Hidden=1, ToolTipText='#T_GoalTip#', LeftMouseUpAction=f'[!CommandMeasure MeasureGoal{s} "ExecuteBatch 1"]')
    txt(f'MeterS{s}G', G, 325, y + 15, f'#S{s}G#', StringAlign='CenterCenter', FontSize=9, FontWeight='#W9#', FontColor='#Berry#')
    sec(f'MeasureGoal{s}', X=311, Y=OY + y + 3, W=28, H=24, DefaultValue=f'#S{s}GV#',
        Command1='[!SetVariable NewGoal """$UserInput$"""]' + act(f'Goal({s})'), **inp)
    txt(f'MeterS{s}Txt', G, 58, y + 15, f'#S{s}N#', W=225, ClipString=1, StringAlign='LeftCenter', FontSize=9.5, FontWeight='#W8#',
        FontColor=f'#S{s}T#')
    sec(f'MeterS{s}X', Meter='String', MeterStyle='StyTxt', X=384, Y=OY + y + 15, W=38, H=30, StringAlign='RightCenter', FontSize=10,
        FontWeight='#W9#', FontColor='#Red#', Text=f'#S{s}X#', SolidColor='0,0,0,1', ToolTipText='#T_DelTip#',
        LeftMouseUpAction=act(f'Del({s})'), Group=G)
    sec(f'MeasureIn{s}', X=57, Y=OY + y + 3, W=220, H=24, DefaultValue=f'#S{s}D#',
        Command1='[!SetVariable NewName """$UserInput$"""]' + act(f'Rename({s})'), **inp)
txt('MeterSStatus', G, 20, 402, '#Status#', W=360, ClipString=1, FontSize=8.5, FontWeight='#W8#', FontColor='#Red#')
script('MeterSL2', 20, 422, '#T_Look#', G)


def seg(name, y, label, opts):
    txt(name + 'L', G, 20, y + 14, label, StringAlign='LeftCenter', FontSize=9.5)
    x = 150
    for key, text, w, act_, f, t in opts:
        pill(name + key, G, x, y, w, text, act(act_), fill=f, hover=f, color=t)
        x += w + 6


seg('MeterSty', 454, '#T_Style#', [('P', '#T_Pastel#', 76, "SetStyle('pastel')", '#StPF#', '#StPT#'),
                                    ('S', '#T_Sade#', 76, "SetStyle('sade')", '#StSF#', '#StST#')])
seg('MeterMd', 492, '#T_Mode#', [('A', '#T_Light#', 76, "SetMode('acik')", '#MdAF#', '#MdAT#'),
                                  ('K', '#T_Dark#', 76, "SetMode('koyu')", '#MdKF#', '#MdKT#')])
txt('MeterSwL', G, 20, 544, '#T_Colour#', StringAlign='LeftCenter', FontSize=9.5)
for i in range(1, 6):
    sec(f'MeterSw{i}', Meter='Shape', X=146 + 36 * (i - 1), Y=OY + 530,
        Shape=f'Rectangle 3,3,22,22,#SwR# | Fill Color #Dot{i}# | StrokeWidth 0',
        Shape2=f'Rectangle 1,1,26,26,(#SwR#+2) | Fill Color 0,0,0,0 | Stroke Color #Ink#,#Sw{i}A# | StrokeWidth 1.5',
        DynamicVariables=1, Group=G, Hidden=1, ToolTipText=f'#DotN{i}#', LeftMouseUpAction=act(f'SetTheme({i})'))
txt('MeterBobL', G, 20, 584, '#T_Bob#', StringAlign='LeftCenter', FontSize=9.5)
pill('BtnBob', G, 150, 570, 70, '#BobTxt#', act('ToggleBob()'), fill='#Soft#', hover='#Pink#', color='#Berry#')
txt('MeterLangL', G, 20, 622, '#T_Language#', StringAlign='LeftCenter', FontSize=9.5)
pill('BtnLang', G, 150, 608, 90, '#T_LangName#', act('ToggleLang()'), fill='#Soft#', hover='#Pink#', color='#Berry#')
txt('MeterSizeL', G, 20, 660, '#T_Size#', StringAlign='LeftCenter', FontSize=9.5)
for k, x in (('100', 150), ('125', 226), ('150', 302)):
    pill(f'BtnSz{k}', G, x, 646, 70, f'#Sz{k}#', act(f"SetSize('{k}', 'set')"), fill='#Soft#', hover='#Pink#', color='#Berry#')
txt('MeterTip', G, 20, 688, '#T_Tip#', W=360, ClipString=1, FontSize=8, FontColor='#Mute#', FontFace='#FontMono#', StringCase='#Case#')

# ---------- 21 DAYS: a dot for each day ----------
G = 'Ch'
script('MeterChHead', 16, 72, '#T_ChHead#', G)
txt('MeterChInfo', G, 18, 108, '#T_ChInfo#', W=364, ClipString=1, StringAlign='LeftCenter', FontSize=8, FontColor='#Mute#')
for c in range(1, 4):
    y0 = 120 + 128 * (c - 1)
    g = f'C{c}'
    sec(f'MeterC{c}Card', Meter='Shape', X=14, Y=OY + y0, Shape='Rectangle 0,0,372,120,#CardR# | Fill Color #Card# | Stroke Color #Line# | StrokeWidth 1.5',
        Shape2=f'Rectangle 0,14,5,92,2.5 | Fill Color #C{c}Col# | StrokeWidth 0', DynamicVariables=1, Group=g, Hidden=1)
    txt(f'MeterC{c}N', g, 28, y0 + 16, f'#C{c}N#', W=180, ClipString=1, StringAlign='LeftCenter', FontSize=10.5, FontWeight='#W8#',
        SolidColor='0,0,0,1', LeftMouseUpAction=f'[!CommandMeasure MeasureCh{c} "ExecuteBatch 1"]')
    txt(f'MeterC{c}Start', g, 326, y0 + 16, f'#C{c}Start#', StringAlign='RightCenter', FontSize=7.5, FontColor='#Mute#')
    for nm, xx, dd, tt, tip in [('Ea', 344, -1, '‹', '#T_ChEarlier#'), ('La', 370, 1, '›', '#T_ChLater#')]:
        sec(f'MeterC{c}{nm}', Meter='Shape', X=xx - 10, Y=OY + y0 + 6, Shape='Rectangle 0.5,0.5,19,19,(#BigR#*0.95) | Fill Color #Soft# | Stroke Color #Frame# | StrokeWidth 1',
            DynamicVariables=1, Group=g, Hidden=1, ToolTipText=tip, LeftMouseUpAction=act(f'ChShift({c},{dd})'))
        txt(f'MeterC{c}{nm}T', g, xx, y0 + 15, tt, StringAlign='CenterCenter', FontSize=11, FontWeight='#W9#', FontColor='#Berry#',
            ToolTipText=tip, LeftMouseUpAction=act(f'ChShift({c},{dd})'))
    for d in range(1, 22):
        row, col = divmod(d - 1, 7)
        cx, cy = 40 + 28 * col, y0 + 42 + 26 * row
        sec(f'MeterC{c}D{d}', Meter='Shape', X=cx - 12, Y=OY + cy - 12,
            Shape=f'Rectangle 1.5,1.5,21,21,#DotR# | Fill Color #C{c}D{d}F# | Stroke Color #C{c}D{d}S# | StrokeWidth #C{c}D{d}W#',
            DynamicVariables=1, Group=g, Hidden=1, LeftMouseUpAction=act(f'ChDot({c},{d})'))
        txt(f'MeterC{c}D{d}T', g, cx, cy, str(d), StringAlign='CenterCenter', FontSize=7.5, FontWeight='#W9#', FontColor=f'#C{c}D{d}T#',
            LeftMouseUpAction=act(f'ChDot({c},{d})'))
    txt(f'MeterC{c}Cnt', g, 306, y0 + 50, f'#C{c}Cnt#', StringAlign='CenterCenter', FontSize=18, FontWeight='#W9#', FontColor='#HeadInk#')
    txt(f'MeterC{c}CntL', g, 306, y0 + 70, '#T_ChDays#', StringAlign='CenterCenter', FontSize=7.5, FontColor='#Mute#')
    txt(f'MeterC{c}Msg', g, 306, y0 + 88, f'#C{c}Msg#', W=150, ClipString=1, StringAlign='CenterCenter', FontSize=8, FontWeight='#W9#', FontColor='#Berry#')
    txt(f'MeterC{c}Re', g, 268, y0 + 107, f'#C{c}Re#', StringAlign='CenterCenter', FontSize=7.5, FontWeight='#W8#', FontColor='#Mute#',
        SolidColor='0,0,0,1', LeftMouseUpAction=act(f'ChRestart({c})'))
    txt(f'MeterC{c}Del', g, 352, y0 + 107, f'#C{c}Del#', StringAlign='CenterCenter', FontSize=7.5, FontWeight='#W8#', FontColor='#Red#',
        SolidColor='0,0,0,1', LeftMouseUpAction=act(f'ChDel({c})'))
    # empty place: start a new goal
    sec(f'MeterN{c}Card', Meter='Shape', X=14, Y=OY + y0,
        Shape='Rectangle 0,0,372,40,#CardR# | Fill Color #Soft# | Stroke Color #Pink2# | StrokeWidth 1.5 | StrokeDashes 3,2',
        DynamicVariables=1, Group=f'N{c}', Hidden=1, LeftMouseUpAction=f'[!CommandMeasure MeasureCh{c} "ExecuteBatch 1"]')
    txt(f'MeterN{c}T', f'N{c}', 200, y0 + 20, '#T_ChNew#', StringAlign='CenterCenter', FontSize=9, FontWeight='#W8#', FontColor='#Berry#')
    sec(f'MeasureCh{c}', X=26, Y=OY + y0 + 6, W=230, H=24, DefaultValue=f'#C{c}DV#',
        Command1='[!SetVariable NewCh """$UserInput$"""]' + act(f'ChName({c})'), **inp)

ini = '\n'.join(S)
for sfx, txt_ in boyut.variants(ini, crlf=False).items():
    w16(f'{base}/{SK}{sfx}.ini', txt_)

# ---------- package ----------
dest = os.environ.get('DEST', '/mnt/project-files/aliskanlik')
rmskin_ini = (f'[rmskin]\nName={NAME}\nAuthor={NAME}\nVersion=1.0\nMinimumRainmeter=4.5.0\n'
              f'LoadType=Skin\nLoad={SK}\\{SK}.ini\nVariableFiles={SK}\\@Resources\\Variables.inc\n').replace('\n', '\r\n')
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('RMSKIN.ini', rmskin_ini.encode('utf-16'))
    for root, _, files in os.walk(base):
        for f in sorted(files):
            p = os.path.join(root, f)
            z.write(p, 'Skins/' + os.path.relpath(p, out).replace(os.sep, '/'))
data = buf.getvalue()
open(f'{dest}/{SK}.rmskin', 'wb').write(data + struct.pack('<q', len(data)) + b'\x00RMSKIN\x00')
print('ok', len(data), len(S))
