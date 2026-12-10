# MaxHaus 81 I · UpFloor · UP-R09 (esboço) — gera pranchas SVG/PNG/PDF e DXF em mm
# Coordenadas = mesmas do MainFloor COMPAT-PB R00 / R100 (x oeste->leste, y sul->norte, mm).
# Fonte do UpFloor: scan Polycam "MaxHaus Upfloor" (GLB, 02/09/2026). O scan vem girado 180°
# em relação ao MainFloor; transformação: X = TX - 1000*x_glb ; Y = TY + 1000*z_glb
import json, sys, math
import ezdxf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Arc, FancyArrowPatch
from matplotlib.backends.backend_pdf import PdfPages

GLB = sys.argv[1]; MAIN = sys.argv[2]; OUT = sys.argv[3]
TX, TY = 4000.0, 4770.0          # ajuste pela escada (ver LEIA-ME)
boxes = {b[0]: b[1:] for b in json.load(open(GLB))}

def T(x, z): return (TX - 1000 * x, TY + 1000 * z)
def rect_of(name):
    x0, y0, z0, x1, y1, z1 = boxes[name]
    a = T(x0, z0); b = T(x1, z1)
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), y1 - y0, y0)

walls = ['GLTF_%d' % i for i in range(1, 31)] + ['GLTF']
low = {'GLTF', 'GLTF_4', 'GLTF_17'}          # muretas ~1,54 m (casa de máquinas?)
W = {n: rect_of(n) for n in walls}

# ---------- MainFloor (COMPAT-PB R00) ----------
md = ezdxf.readfile(MAIN); mm = md.modelspace()
def lw(layer):
    return [[tuple(p[:2]) for p in e.get_points()] for e in mm
            if e.dxf.layer == layer and e.dxftype() == 'LWPOLYLINE']
main_walls = lw('A-PAR-EXIST') + lw('A-PAR-NOVA')
main_win = lw('A-ESQ')
stair_box = (1655, 6640, 4675, 7480)
stair_treads = [1930, 2204, 2479, 2753, 3028, 3302, 3577, 3851, 4126, 4400]
CLAR = (5171, 4790, 7091, 7791); CLAR_FR = (5051, 4670, 7211, 7911)
main_rooms = [(e.dxf.text, e.dxf.insert[0], e.dxf.insert[1]) for e in mm
              if e.dxf.layer == 'A-TXT-AMB']

# ---------- UpFloor interpretado ----------
RED = '#b0342a'; BLUE = '#2a6fb0'; GREY = '#9a9a9a'; DECK = '#8c4a3c'
rooms = [  # nome, sub, x, y
    ('COZINHA GOURMET', 'coberta · 10,4 m² (scan)', 1900, 4900),
    ('TERRAÇO', 'descoberto · placas de concreto · 23,1 m²', 5250, 2300),
    ('BANHO', '3,0 m² · volume em tijolo', 3250, 6150),
    ('HALL', 'escada · 4,4 m²', 830, 7150),
    ('C. MÁQ.?', '1,9 m² · muretas 1,54', 5630, 9050),
]
PCX, PCY = (CLAR[0]+CLAR[2])/2, (CLAR[1]+CLAR[3])/2
POOL_OUT = (PCX-950, PCY-1500, PCX+950, PCY+1500)  # 1,90 x 3,00 informado pelo usuário, centrada na claraboia
POOL_IN = CLAR
DECK_POLY = [(4430, 3850), (7820, 3850), (7820, 9450), (6880, 9450), (6880, 8590), (4430, 8590)]

# ---------- Cozinha gourmet (pedido do usuário 08/12, esquerda->direita = sul->norte, olhando a parede oeste) ----------
KX0 = 130; KD = 700; KY0 = 90
KIT = [  # nome, largura mm, cor, altura mm  (R05, 08/12: nova ordem pedida pelo usuário)
    ('Churrasqueira', 1200, '#d9a38f', 900),
    ('Apoio', 700, '#e8e8e8', 900),
    ('Forno elét. + cooktop 90', 900, '#f0d0d0', 900),
    ('Apoio 2', 400, '#e8e8e8', 900),
    ('Pia · cuba 20×40', 700, '#d6dbe0', 900),
    ('Lava-louças Midea 14', 600, '#cfe0f0', 845),
    ('respiro', 150, '#fff6c8', 900),
    ('Geladeira (do térreo)', 700, '#dfe8d8', 1895),
]
KMOD = []; _y = KY0
for n, w, c, h in KIT:
    KMOD.append((n, _y, _y + w, c, h)); _y += w
KEND = _y
def kmod(prefix):
    return next(m for m in KMOD if m[0].startswith(prefix))
# coifa (R06, pedido 08/12): sobre o cooktop, mesma largura, base 65 acima do tampo, pendurada no teto e afastada do vidro
_f = kmod('Forno')
COIFA_Y = (_f[1], _f[2]); COIFA_X = (180, 780)       # planta: prof. 60, a ~5 cm do vidro
COIFA_BASE, COIFA_TOPO, TETO = 1550, 1750, 2600       # vista: corpo +155→+175, duto até o teto
# ilha (R08, pedido 08/12): 180 × 80 no lugar da mesa existente (scan X 1379–2779, Y 1066–3566, centro Y 2316)
# corredor de 100 até a frente da bancada (X 830) → ilha X 1830–2630, alinhada à borda da cobertura (X 2629)
COB_X = 2629
ILHA = (KX0 + KD + 1000, 2316 - 900, KX0 + KD + 1000 + 800, 2316 + 900)   # x0, y0, x1, y1

SHORT = {'Churrasqueira': 'churrasq.', 'Apoio': 'apoio', 'Forno': 'forno+cooktop', 'Lava': 'LL', 'Pia': 'pia', 'Geladeira': 'gel.'}
def short(n):
    return next((v for k, v in SHORT.items() if n.startswith(k)), n)

def draw_kitchen(ax, fs=4.8, ghost=False):
    for n, y0, y1, c, h in KMOD:
        if ghost:
            ax.add_patch(Rectangle((KX0, y0), KD, y1 - y0, fc='none', ec=RED, lw=.5, ls='--'))
            continue
        ax.add_patch(Rectangle((KX0, y0), KD, y1 - y0, fc=c, ec='#333', lw=.6))
        if 'respiro' in n:
            ax.text(KX0 + KD / 2, (y0 + y1) / 2, 'resp.', fontsize=fs * .8, ha='center', va='center')
        else:
            ax.text(KX0 + KD / 2, (y0 + y1) / 2, '%s %d' % (short(n), (y1 - y0) / 10), fontsize=fs, ha='center', va='center', rotation=90)
    i0, j0, i1, j1 = ILHA
    if ghost:
        ax.add_patch(Rectangle((i0, j0), i1 - i0, j1 - j0, fc='none', ec=RED, lw=.7, ls='--'))
        ax.text((i0 + i1) / 2, (j0 + j1) / 2, 'ilha (UP)', fontsize=5, ha='center', va='center', rotation=90, color=RED)
        ax.text(KX0 + KD / 2, KY0 + 600, 'bancada (UP)', fontsize=5, ha='center', va='center', rotation=90, color=RED)
        return
    ax.add_patch(Rectangle((i0, j0), i1 - i0, j1 - j0, fc='#efe6d6', ec='#333', lw=.6))
    ax.text((i0 + i1) / 2, (j0 + j1) / 2, 'ILHA\n180×80', fontsize=fs, ha='center', va='center', rotation=90)
    ax.add_patch(Rectangle((COIFA_X[0], COIFA_Y[0]), COIFA_X[1] - COIFA_X[0], COIFA_Y[1] - COIFA_Y[0], fc='none', ec='#333', lw=.6, ls=(0, (4, 2))))
    ax.plot([COB_X, COB_X], [86, 4494], color='#666', lw=.6, ls='-.')

def frame(ax, title, sub):
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_xlim(-1500, 10200); ax.set_ylim(-1700, 10600)
    ax.text(-1400, 10350, title, fontsize=13, weight='bold', family='DejaVu Sans')
    ax.text(-1400, 10050, sub, fontsize=7.5, color='#444')
    ax.text(10150, -1600, 'MaxHaus 81 I · UpFloor · UP-R09 · ESBOÇO, NÃO EXECUTIVO · 10/12/2026',
            fontsize=6.5, ha='right', color='#555')

def north(ax, cx=-700, cy=8800):
    a = math.radians(126)  # horário a partir do topo da prancha
    dx, dy = math.sin(a), math.cos(a)
    ax.add_patch(plt.Circle((cx, cy), 330, fill=False, lw=.8))
    ax.annotate('', xy=(cx + 300 * dx, cy + 300 * dy), xytext=(cx - 300 * dx, cy - 300 * dy),
                arrowprops=dict(arrowstyle='-|>', lw=1.2, color='k'))
    ax.text(cx, cy - 520, 'N · 126°', ha='center', fontsize=6.5)

def dim(ax, p, q, txt, off=(0, 0), color='#333', fs=6.5):
    (x0, y0), (x1, y1) = p, q
    x0 += off[0]; x1 += off[0]; y0 += off[1]; y1 += off[1]
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='<->', lw=.6, color=color))
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    if ang > 90 or ang < -90: ang += 180
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, txt, fontsize=fs, ha='center', va='bottom',
            rotation=ang, color=color, bbox=dict(fc='white', ec='none', pad=.5))

def draw_up(ax, full=True, color='#222', lwid=.3):
    for n, (x0, y0, x1, y1, h, base) in W.items():
        if n in low:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec=color, lw=.6, hatch='////'))
        else:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=color, ec=color, lw=lwid))
    if not full: return
    # porta hall -> cozinha (GLTF_34) e vão do banho (GLTF_35)
    x0, y0, x1, y1, *_ = rect_of('GLTF_34')
    ax.add_patch(Rectangle((x0, y0 - 60), x1 - x0, 120, fc='white', ec='none'))
    ax.add_patch(Arc((x0, y0), 2 * (x1 - x0), 2 * (x1 - x0), theta1=270, theta2=360, lw=.6))
    ax.plot([x0, x0], [y0, y0 - (x1 - x0)], lw=.6, color='k')
    x0, y0, x1, y1, *_ = rect_of('GLTF_35')
    ax.add_patch(Rectangle((x0 - 60, y0), 120, y1 - y0, fc='white', ec='none'))
    ax.text(x0 + 90, (y0 + y1) / 2, 'vão 0,65', fontsize=5, rotation=90, ha='left', va='center')
    # janelas altas
    for n, lab in (('GLTF_36', 'janela alta 2,73 × 0,91 (peitoril ~1,63)'),
                   ('GLTF_37', 'janela em fita 5,09 × 0,84 (peitoril ~1,69)')):
        x0, y0, x1, y1, *_ = rect_of(n)
        if x1 - x0 > y1 - y0:
            ax.add_patch(Rectangle((x0, y0 - 50), x1 - x0, 100, fc='white', ec=BLUE, lw=.8))
            ax.text((x0 + x1) / 2, y0 - 230, lab, fontsize=5.5, ha='center', color=BLUE)
        else:
            ax.add_patch(Rectangle((x0 - 50, y0), 100, y1 - y0, fc='white', ec=BLUE, lw=.8))
            ax.text(x0 - 220, (y0 + y1) / 2, lab, fontsize=5.5, rotation=90, ha='center', va='center', color=BLUE)
    # equipamentos do scan
    draw_kitchen(ax)
    for n, lab in (('GLTF_50', 'box'), ('GLTF_53', 'lav.'), ('GLTF_54', 'bacia')):
        x0, y0, x1, y1, *_ = rect_of(n)
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec='#777', lw=.5, ls='-'))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, lab, fontsize=4.8, ha='center', va='center', color='#666')

def draw_pool(ax, deck=True):
    if deck:
        ax.add_patch(Polygon(DECK_POLY, closed=True, fc='#f3e3dc', ec=DECK, lw=.6, ls='--'))
        for y in range(3900, 9450, 140):
            xs = [x for x in (4430, 7820)]
            x_end = 7820 if y < 8590 else 7820
            x_st = 4430 if y < 8590 else 6880
            ax.plot([x_st, x_end], [y, y], lw=.15, color=DECK, alpha=.6)
        ax.text(4520, 8450, 'DECK (madeira composta)\naté y≈3,85 (marcação 08/12)', fontsize=5.5, color=DECK, va='top')
    x0, y0, x1, y1 = POOL_OUT
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#e9f3f1', ec='#36685f', lw=1.4))
    x0, y0, x1, y1 = POOL_OUT
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#bfe0da', ec='none'))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 250, 'PISCINA', fontsize=8.5, weight='bold', ha='center', color='#1f4a43')
    ax.text((x0 + x1) / 2, (y0 + y1) / 2 - 150, '1,90 × 3,00\nelevada · laterais de vidro\nborda inox\nmesma posição da\nclaraboia do MainFloor',
            fontsize=5.5, ha='center', va='top', color='#1f4a43')

def stair_void(ax):
    x0, y0, x1, y1 = stair_box
    ax.add_patch(Rectangle((x0, y0), min(x1, 4400) - x0, y1 - y0, fc='none', ec=RED, lw=1, ls='--'))
    for t in stair_treads:
        if t < 4400: ax.plot([t, t], [y0, y1], lw=.4, color=RED)
    ax.annotate('', xy=(1720, 7060), xytext=(4300, 7060), arrowprops=dict(arrowstyle='-|>', lw=.8, color=RED))
    ax.text(3000, 7120, 'ESCADA · CHEGA (sobe p/ oeste)', fontsize=5.5, color=RED, ha='center')

# ================= PRANCHA UP-01 =================
def sheet1(ax):
    frame(ax, 'UP-01 · PLANTA BAIXA UPFLOOR (esboço sobre scan Polycam)',
          'Coordenadas do MainFloor (mm). Scan girado 180° e encaixado pela escada. Paredes: scan RoomPlan (±3–5 cm). Piscina 1,90 × 3,00 na posição da claraboia (confirmado). Deck até y≈3,85. Cozinha gourmet R08: bancada 5,10 + ilha 1,80 × 0,80.')
    draw_pool(ax)
    draw_up(ax)
    stair_void(ax)
    for n, s, x, y in rooms:
        ax.text(x, y, n, fontsize=7.5, weight='bold', ha='center')
        ax.text(x, y - 200, s, fontsize=5.5, ha='center', color='#444')
    # guarda-corpo / platibanda (fotos)
    ax.plot([7900, 7900], [100, 9400], lw=2.2, color='#3c7fae', alpha=.5)
    ax.text(8000, 3000, 'guarda-corpo de vidro (fotos) · trecho exato a confirmar', fontsize=5.5, rotation=90, va='center', color='#3c7fae')
    ax.text(5200, -330, 'platibanda opaca ~1,33 m (foto IMG_4883) · lado a confirmar', fontsize=5.5, ha='center', color='#555')
    ax.text(2300, 7900, 'vazio / vizinho\n(mesmo recorte do MainFloor)', fontsize=5.5, ha='center', color='#999')
    # cotas
    dim(ax, (40, -650), (7920, -650), '7,89 (scan) · MainFloor 7,85')
    dim(ax, (-450, 40), (-450, 9550), '9,51 (scan) · MainFloor 9,43')
    dim(ax, (POOL_OUT[2], 5300), (7820, 5300), ('%.2f' % ((7820-POOL_OUT[2])/1000)).replace('.', ','), fs=5.5)
    dim(ax, (4480, 6300), (POOL_OUT[0], 6300), ('%.2f' % ((POOL_OUT[0]-4480)/1000)).replace('.', ','), fs=5.5)
    dim(ax, (6200, POOL_OUT[3]), (6200, 8590), ('%.2f · não encosta' % ((8590-POOL_OUT[3])/1000)).replace('.', ','), fs=5.5)
    # cozinha gourmet (R08)
    dim(ax, (KX0 + KD, ILHA[3] - 300), (ILHA[0], ILHA[3] - 300), '1,00', fs=5.5)
    dim(ax, (ILHA[2] + 150, ILHA[1]), (ILHA[2] + 150, ILHA[3]), '1,80', fs=5.5)
    dim(ax, (KX0 + KD + 80, KY0), (KX0 + KD + 80, KEND), ('bancada %.2f' % ((KEND - KY0) / 1000)).replace('.', ','), fs=5.5)
    ax.text(COB_X + 80, 300, 'borda da cobertura', fontsize=4.8, rotation=90, color='#666', va='bottom')
    ax.text(1060, 2000, 'coifa (teto)', fontsize=4.5, rotation=90, ha='center', va='center', color='#333')
    dim(ax, (POOL_OUT[0], 4400), (POOL_OUT[2], 4400), '1,90', fs=5.5)
    dim(ax, (7550, POOL_OUT[1]), (7550, POOL_OUT[3]), '3,00', fs=5.5)
    north(ax)

# ================= PRANCHA UP-02 =================
def sheet2(ax):
    frame(ax, 'UP-02 · SOBREPOSIÇÃO MAINFLOOR × UPFLOOR (alinhamento pela escada)',
          'Cinza: MainFloor COMPAT-PB R00. Vermelho: UpFloor (scan girado 180°). Escada e parede norte do hall coincidem; claraboia = fundo da piscina. Tracejado: bancada, ilha e deck do Upfloor (R08).')
    for pts in main_walls:
        ax.add_patch(Polygon(pts, closed=True, fc='#cfcfcf', ec='#9a9a9a', lw=.3))
    for pts in main_win:
        ax.add_patch(Polygon(pts, closed=True, fc='white', ec='#9a9a9a', lw=.3))
    for t, x, y in main_rooms:
        ax.text(x, y, t.lower(), fontsize=5.5, color='#888')
    x0, y0, x1, y1 = stair_box
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#fde3df', ec='k', lw=.8))
    for t in stair_treads: ax.plot([t, t], [y0, y1], lw=.4, color='k')
    x0, y0, x1, y1 = CLAR
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#bfe0da', ec='#36685f', lw=.8))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, 'claraboia\n1,92 × 3,00\n= fundo da\npiscina', ha='center', va='center', fontsize=6, color='#1f4a43')
    for n, (a, b, c, d, h, base) in W.items():
        ax.add_patch(Rectangle((a, b), c - a, d - b, fc='none', ec=RED, lw=.9, ls=':' if n in low else '-'))
    draw_kitchen(ax, ghost=True)
    ax.add_patch(Polygon(DECK_POLY, closed=True, fc='none', ec=DECK, lw=.7, ls='--'))
    ax.text(4520, 4000, 'deck (UP)', fontsize=5, color=DECK)
    x0, y0, x1, y1, *_ = rect_of('GLTF_51')
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec=RED, lw=1.2))
    ax.text(x0, y0 - 180, 'topo da escada no scan', fontsize=5.5, color=RED)
    # residuais
    notes = ['Encaixe (ajuste pela escada):',
             '• parede norte do hall (UP) × parede sul do recorte (MAIN): 7,53 × 7,53 m → 0 cm',
             '• parede leste do hall (UP) × parede do recorte x=4,44 m: 4,44 × 4,44 m → 0 cm',
             '• largura do hall 1,03–1,13 m ⊃ escada 0,84 m; hall 4,35 m ⊃ vazio da escada',
             '• fachada leste: UP 7,84 × MAIN 7,80 → 4 cm  |  fachada oeste: 4 cm',
             '• fachada norte: UP 9,51 × MAIN 9,38 → 13 cm (conferir: platibanda ou deriva do scan)',
             '• norte: scan 54° girado 180° = 126° do MainFloor ✓ (confirma o giro)']
    for i, t in enumerate(notes):
        ax.text(-1400, -700 - i * 150, t, fontsize=5.8, color='#222' if i else RED, weight='bold' if i == 0 else 'normal')
    north(ax)

# ================= PRANCHA UP-03 (mapa mental) =================
def sheet3(ax):
    ax.axis('off'); ax.set_xlim(0, 100); ax.set_ylim(0, 70)
    ax.text(2, 67, 'UP-03 · MAPA MENTAL — o que está claro × o que falta confirmar', fontsize=12, weight='bold')
    ax.add_patch(Rectangle((40, 31), 20, 8, fc='#222', ec='none', zorder=3))
    ax.text(50, 35, 'UPFLOOR\nUP-R09', zorder=4, color='white', ha='center', va='center', fontsize=10, weight='bold')
    branches = [
        ((4, 41, 34, 23), '#2e7d32', 'CLARO ✓', [
            'Contorno = mesmo do MainFloor (giro 180°)',
            'Escada encaixa no hall (erro ~0 cm)',
            'Norte 126° confere após o giro',
            'Piscina 1,90 × 3,00 na posição da claraboia',
            'Piscina elevada, vidro + borda inox, em deck',
            'Cozinha gourmet coberta a oeste',
            'Bancada: churrasq. → apoio → forno/cooktop → apoio 2 → pia → LL → resp. → geladeira',
            'Deck até y≈3,85 (marcação 08/12)', 'Banho no volume de tijolo']),
        ((62, 41, 34, 23), '#2e7d32', 'CLARO ✓ (cont.)', [
            'Terraço descoberto a sudeste, placas de concreto',
            'Guarda-corpo de vidro na fachada leste',
            'Janelas altas: fita 5,09 (oeste) e 2,73 (sul)',
            'Hall da escada → porta 0,89 → cozinha',
            'Pé-direito coberto ~2,60 m']),
        ((4, 4, 34, 22), '#c62828', 'AMBÍGUO / FALTA ?', [
            'Piscina: altura da borda (não escaneada)',
            'Other 3 (1,9 m²): casa de máquinas?',
            'Fechamento escuro cozinha × terraço (vidro? painel?)',
                        'Fachada norte: 13 cm de diferença',
            'Onde fica a platibanda de 1,33 m',
            'Cozinha: respiros, pia 20×40×70, saída da churrasqueira']),
        ((62, 4, 34, 22), '#ef6c00', 'PRÓXIMOS PASSOS', [
            'Medir a altura da piscina acima do deck',
                        'Confirmar uso do Other 3 e do painel preto',
            'Foto zenital/da laje sob a piscina',
            'Depois: CAD UP-R09 + SKP integrado ao R103']),
    ]
    for (x, y, w, h), col, title, items in branches:
        ax.add_patch(Rectangle((x, y), w, h, fc='white', ec=col, lw=1.5))
        ax.text(x + 1, y + h - 2.2, title, color=col, fontsize=9, weight='bold')
        for i, t in enumerate(items):
            ax.text(x + 1.5, y + h - 5 - i * 2.35, '• ' + t, fontsize=6.8)
        cx = x + w / 2; cy = y + h if y < 31 else y
        ax.plot([50, cx], [35, cy], color=col, lw=1, zorder=1)

def sheet4(ax):
    frame(ax, 'UP-04 · COZINHA GOURMET · BANCADA OESTE · PLANTA AMPLIADA',
          'R09 (10/12): nova ordem churrasq. → apoio → forno/cooktop → apoio 2 → pia → lava-louças → respiro → geladeira. Esq.→dir. olhando a parede oeste (= sul → norte). Larguras em cm.')
    ax.set_xlim(-1500, 10200); ax.set_ylim(-1700, 10600)
    # planta ampliada (escala 1,4) à esquerda: girada p/ a sequência ficar da esquerda p/ a direita
    S = 1.25; ox, oy = -1200, 6200
    def P(y, x): return (ox + (y - 0) * S, oy + (x - 0) * S * -1 + 2600)
    # paredes: oeste (x 80..130) vira linha horizontal no topo; sul (y 40) linha vertical à esquerda
    ax.add_patch(Rectangle(P(0, 130), 6400 * S, 100 * S, fc='#222'))
    ax.add_patch(Rectangle((ox, oy + 2600 - 2700 * S), 90 * S, 2830 * S, fc='#222'))
    for n, y0, y1, c, h in KMOD:
        x0, yy = P(y0, 130 + KD)
        ax.add_patch(Rectangle((x0, yy), (y1 - y0) * S, KD * S, fc=c, ec='#333', lw=.7))
        lab = 'resp.\n15' if 'respiro' in n else n.replace(' + ', '\n+ ').replace(' (', '\n(') + '\n%d' % ((y1 - y0) / 10)
        ax.text(x0 + (y1 - y0) * S / 2, yy + KD * S / 2, lab, fontsize=5.5 if y1 - y0 >= 800 else 4.8, ha='center', va='center', rotation=0 if (y1 - y0 >= 800 or 'respiro' in n) else 90)
        dim(ax, (x0, yy - 120), (x0 + (y1 - y0) * S, yy - 120), '%d' % ((y1 - y0) / 10), fs=5)
    cx0, cyy = P(COIFA_Y[0], COIFA_X[1])
    ax.add_patch(Rectangle((cx0, cyy), (COIFA_Y[1] - COIFA_Y[0]) * S, (COIFA_X[1] - COIFA_X[0]) * S, fc='none', ec='#333', lw=.9, ls=(0, (4, 2)), zorder=6))
    ax.text(cx0 + (COIFA_Y[1] - COIFA_Y[0]) * S / 2, cyy + 60, '- - coifa 90×60 (teto)', fontsize=4.6, ha='center', va='bottom', zorder=6)
    # janela em fita e porta do hall
    wy0, wy1 = 1240, 6330
    ax.plot([P(wy0, 130)[0], P(wy1, 130)[0]], [P(0, 180)[1]] * 2, color=BLUE, lw=2.5)
    ax.text(P(3800, 0)[0], P(0, 0)[1] + 40, 'janela em fita 5,09 (peitoril +1,69)', color=BLUE, fontsize=5.5, ha='center')
    dx = P(5510, 0)[0]
    ax.plot([dx, dx], [oy + 2600 - 2000 * S, oy + 2600 - 50], color=RED, lw=.8, ls='--')
    ax.text(dx + 40, oy + 2600 - 1500 * S, 'giro da porta do hall\n(0,89) começa aqui', fontsize=5.5, color=RED)
    xe = P(KEND, 0)[0]
    dim(ax, (P(KY0, 0)[0], oy + 2600 - 1200 * S), (xe, oy + 2600 - 1200 * S), ('total %.2f m' % ((KEND - KY0) / 1000)).replace('.', ','), fs=6.5)
    dim(ax, (xe, oy + 2600 - 1200 * S), (dx, oy + 2600 - 1200 * S), ('sobra %.2f' % ((5510 - KEND) / 1000)).replace('.', ','), fs=6.5, color=RED)
    # mesa existente (sai) e ilha nova
    a, b, c_, d, *_ = rect_of('GLTF_55')
    ax.add_patch(Rectangle(P(b, c_), (d - b) * S, (c_ - a) * S, fc='none', ec='#bbb', ls=':', lw=.6))
    ax.text(P(b + 60, 0)[0], P(0, c_ + 40)[1], 'mesa atual 1,40×2,50 (sai)', fontsize=5, color='#999', va='top')
    i0, j0, i1, j1 = ILHA
    ax.add_patch(Rectangle(P(j0, i1), (j1 - j0) * S, (i1 - i0) * S, fc='#efe6d6', ec='#333', lw=.9, zorder=4))
    ax.text(P((j0 + j1) / 2, 0)[0], P(0, (i0 + i1) / 2)[1], 'ILHA 180 × 80 · sem cuba\n(tampo +90 assumido)', fontsize=6, ha='center', va='center', weight='bold', zorder=5)
    # borda da cobertura / terraço
    ax.plot([P(0, COB_X)[0], P(4494, COB_X)[0]], [P(0, COB_X)[1]] * 2, color='#666', lw=.7, ls='-.')
    ax.text(P(3700, 0)[0], P(0, COB_X)[1] - 170, 'borda da cobertura · terraço descoberto →', fontsize=5.3, color='#666', ha='center')
    ym = 2150
    dim(ax, (P(ym, KX0 + KD)[0], P(ym, KX0 + KD)[1]), (P(ym, i0)[0], P(ym, i0)[1]), 'corredor 100', fs=6, color=RED)
    dim(ax, (P(j0, 0)[0], P(0, i1)[1] - 120), (P(j1, 0)[0], P(0, i1)[1] - 120), '180', fs=6)
    dim(ax, (P(j1 + 120, 0)[0], P(0, i0)[1]), (P(j1 + 120, 0)[0], P(0, i1)[1]), '80', fs=6)
    dim(ax, (P(86, 0)[0], P(0, (i0 + i1) / 2)[1]), (P(j0, 0)[0], P(0, (i0 + i1) / 2)[1]), '%d' % ((j0 - 86) / 10), fs=6)
    ax.text(ox, oy + 2600 + 250, 'Parede oeste no topo; sul à esquerda (mesma ordem da vista frontal UP-05)', fontsize=7.5, weight='bold')
    notes = ['Pontos a confirmar:',
             '• apoio 2 = 40 (o que cabe: sobram só 7 cm até o giro da porta do hall) · apoio 1 = 70 assumido; dá p/ trocar p/ 60 + 50',
             '• apoio 2 separa o cooktop da pia (40): conferir no manual do cooktop a distância mínima lateral',
             '• coifa 90 de ilha pendurada no teto, base +1,55 (65 acima do cooktop), afastada do vidro; saída pelo teto ou depurador',
             '• água/esgoto: pia a ~3,29–3,99 m e lava-louças a ~3,99–4,59 m do canto sul: conferir com a empreiteira',
             '• geladeira a 7 cm do giro da porta do hall: conferir o lado da dobradiça e a abertura da porta da geladeira',
             '• geladeira 74,85 de prof. avança ~5 cm além da bancada de 70',
             '• geladeira = Electrolux do térreo (provável IB54B 69,9×189,5×74,85): fica sob a janela em fita',
             '• churrasqueira: tipo (carvão/elétrica/gás) e saída de fumaça; a janela alta sul fica a ~0,05 do canto',
             '• lava-louças Midea 14 serv. 59,8×60×84,5 à direita da pia: mesma água/esgoto; fica fora da frente da ilha ✓',
             '• ilha 180×80 sem cuba (decisão 08/12): corredor de 100; porta do forno aberta (~50) deixa ~50',
             '• ilha: altura (90 assumida), tomada no piso e banquetas: definir (sem marcenaria nesta revisão)']
    for i, t in enumerate(notes):
        ax.text(-1200, 2600 - i * 300, t, fontsize=7, color=RED if i == 0 else '#222', weight='bold' if i == 0 else 'normal')

def sheet5(ax):
    frame(ax, 'UP-05 · COZINHA GOURMET · VISTA FRONTAL DA BANCADA (parede oeste)',
          'Vista de quem está na cozinha olhando a parede oeste. Medidas em cm. Esboço para conversa com a empreiteira: conferir em obra antes de executar.')
    ax.set_xlim(-1500, 10200); ax.set_ylim(-1700, 10600)
    vx, vy, V = -1000, 4300, 1.5
    wy0, wy1 = 1240, 6330
    L = 6400
    ax.add_patch(Rectangle((vx, vy - 120 * V), L * V, 120 * V, fc='#ddd', ec='#999', lw=.5))
    ax.text(vx + L * V / 2, vy - 60 * V, 'piso acabado ±0', fontsize=6, ha='center', va='center')
    ax.plot([vx, vx + L * V], [vy + 2600 * V] * 2, color='#999', lw=.8, ls='--')
    ax.text(vx + L * V + 60, vy + 2600 * V, 'teto ~+2,60 (scan)', fontsize=6.5, va='center')
    ax.add_patch(Rectangle((vx - 90 * V, vy - 120 * V), 90 * V, 2720 * V, fc='#222'))
    ax.text(vx - 150 * V, vy + 1300 * V, 'parede sul', rotation=90, fontsize=6, ha='right', va='center')
    ax.add_patch(Rectangle((vx + wy0 * V, vy + 1690 * V), (wy1 - wy0) * V, 840 * V, fc='#dbe9f6', ec=BLUE, lw=1))
    ax.text(vx + 4700 * V, vy + 2250 * V, 'JANELA EM FITA EXISTENTE · 509 × 84 · peitoril +169 · topo +253', fontsize=6.5, ha='center', color=BLUE)
    dim(ax, (vx + (wy1 + 80) * V, vy), (vx + (wy1 + 80) * V, vy + 1690 * V), '169', fs=6, color=BLUE)
    dim(ax, (vx + (wy1 + 80) * V, vy + 1690 * V), (vx + (wy1 + 80) * V, vy + 2530 * V), '84', fs=6, color=BLUE)
    dim(ax, (vx, vy + 2700 * V), (vx + wy0 * V, vy + 2700 * V), '%d' % ((wy0 - 40) / 10), fs=6, color=BLUE)
    # bancada / tampo
    TAMPO = (kmod('Apoio')[1], kmod('Lava')[2])
    num = 0
    for n, y0, y1, c, h in KMOD:
        ax.add_patch(Rectangle((vx + y0 * V, vy), (y1 - y0) * V, h * V, fc=c, ec='#333', lw=.8))
        if n.startswith('Pia'):
            num += 1
            ax.text(vx + (y0 + y1) / 2 * V, vy + 600 * V, '%d Pia' % num, fontsize=6.5, ha='center', weight='bold')
        elif 'respiro' in n:
            ax.text(vx + (y0 + y1) / 2 * V, vy + 450 * V, 'RESPIRO', fontsize=5.5, ha='center', va='center', rotation=90)
        else:
            num += 1
            ax.text(vx + (y0 + y1) / 2 * V, vy + 450 * V, '%d\n%s' % (num, n.replace(' + ', '\n+ ').replace(' (', '\n(')),
                    fontsize=6.5, ha='center', va='center', rotation=90 if y1 - y0 < 800 else 0)
        dim(ax, (vx + y0 * V, vy - 330 * V), (vx + y1 * V, vy - 330 * V), '%d' % ((y1 - y0) / 10), fs=6.5)
    ax.add_patch(Rectangle((vx + TAMPO[0] * V, vy + 870 * V), (TAMPO[1] - TAMPO[0]) * V, 30 * V, fc='#777', ec='#333', lw=.5, zorder=5))
    py0, py1 = kmod('Pia')[1], kmod('Pia')[2]; cm = (py0 + py1) / 2
    ax.add_patch(Rectangle((vx + (cm - 200) * V, vy + 700 * V), 400 * V, 200 * V, fc='white', ec='#333', lw=.8, ls='--', zorder=6))
    ax.text(vx + cm * V, vy + 800 * V, 'cuba', fontsize=5.5, ha='center', va='center', zorder=7)
    ax.text(vx + cm * V, vy + 350 * V, 'vão sob a\ncuba: sifão\n+ registros\n(sem eletro-\ndoméstico)', fontsize=5.3, ha='center', va='center', zorder=7)
    ax.text(vx + (TAMPO[0] + TAMPO[1]) / 2 * V, vy + 960 * V, 'tampo contínuo +90 · prof. 70', fontsize=5.5, ha='center')
    # coifa
    c0, c1 = COIFA_Y; cmid = (c0 + c1) / 2
    ax.add_patch(Polygon([(vx + c0 * V, vy + COIFA_BASE * V), (vx + c1 * V, vy + COIFA_BASE * V),
                          (vx + (cmid + 220) * V, vy + COIFA_TOPO * V), (vx + (cmid - 220) * V, vy + COIFA_TOPO * V)],
                         closed=True, fc='#b0b6bc', ec='#333', lw=.9, zorder=8))
    ax.add_patch(Rectangle((vx + (cmid - 150) * V, vy + COIFA_TOPO * V), 300 * V, (TETO - COIFA_TOPO) * V, fc='#c9ced3', ec='#333', lw=.8, zorder=8))
    ax.text(vx + cmid * V, vy + (COIFA_BASE + 90) * V, 'COIFA 90', fontsize=6, ha='center', va='center', weight='bold', zorder=9)
    ax.text(vx + cmid * V, vy + 2200 * V, 'duto', fontsize=5.5, ha='center', va='center', rotation=90, zorder=9)
    dim(ax, (vx + (c0 - 60) * V, vy + 900 * V), (vx + (c0 - 60) * V, vy + COIFA_BASE * V), '65', fs=6.5)
    dim(ax, (vx + c0 * V, vy + (COIFA_BASE - 60) * V), (vx + c1 * V, vy + (COIFA_BASE - 60) * V), '90', fs=6)
    ax.annotate('coifa de ilha pendurada no teto,\nafastada do vidro (a janela fica atrás)\nbase +155 = 65 acima do cooktop\n(manual: 65–75) · saída pelo teto\nou depurador: a definir',
                xy=(vx + (cmid + 150) * V, vy + 2350 * V), xytext=(vx + 3250 * V, vy + 3150 * V), fontsize=5.8, color=RED, va='center',
                arrowprops=dict(arrowstyle='-', lw=.6, color=RED))
    dim(ax, (vx + KMOD[0][1] * V, vy - 600 * V), (vx + KMOD[-1][2] * V, vy - 600 * V), 'total da bancada %d' % ((KEND - KY0) / 10), fs=7)
    dim(ax, (vx + KMOD[-1][2] * V, vy - 600 * V), (vx + 5510 * V, vy - 600 * V), 'livre %d' % ((5510 - KEND) / 10), fs=7, color=RED)
    dim(ax, (vx + (KMOD[1][1] + 90) * V, vy), (vx + (KMOD[1][1] + 90) * V, vy + 900 * V), '90', fs=6.5)
    gy0, gy1 = KMOD[-1][1], KMOD[-1][2]
    dim(ax, (vx + (gy1 - 90) * V, vy), (vx + (gy1 - 90) * V, vy + 1895 * V), '189,5', fs=6, color=RED)
    ax.add_patch(Rectangle((vx + gy0 * V, vy + 1690 * V), (gy1 - gy0) * V, 205 * V, fc='none', ec=RED, lw=1.5))
    ax.text(vx + gy0 * V, vy + 1960 * V, '⚠ geladeira cobre a janela ~20 cm', fontsize=6, color=RED)
    y0, y1 = KMOD[0][1], KMOD[0][2]
    ax.add_patch(Rectangle((vx + y0 * V, vy + 1600 * V), (y1 - y0) * V, 1000 * V, fc='none', ec=RED, lw=1, ls='--'))
    ax.text(vx + (y0 + y1) / 2 * V, vy + 2100 * V, '⚠ coifa/chaminé\nda churrasqueira\n(saída a definir)', fontsize=6, ha='center', va='center', color=RED)
    ax.plot([vx + 5510 * V] * 2, [vy, vy + 2100 * V], color=RED, lw=.8, ls='--')
    ax.text(vx + 5510 * V + 40, vy + 1000 * V, 'início do giro da\nporta do hall (89)', fontsize=6, color=RED)
    cols = [-1200, -150, 350, 2800, 4800, 6400]
    head = ['Módulo', 'Larg.', 'Equipamento / medida', 'Água / esgoto', 'Elétrica / gás', 'Conferência']
    rows = [
        ['1 Churrasqueira', '120', '120 × 70 (informado)', '—', 'iluminação/tomada?', 'saída de fumaça e tipo (carvão/elétr./gás) a definir'],
        ['2 Apoio', '70', 'bancada livre', '—', 'tomada de bancada', 'serve à churrasqueira e ao cooktop ✓ · largura assumida: confirmar'],
        ['3 Forno + cooktop', '90', 'forno elétrico embutido + cooktop 90', '—', 'circuito dedicado do forno', 'cooktop a gás ou indução? (gás = ponto de gás)'],
        ['  Coifa', '90', 'coifa de ilha 90 · base +155 (65 acima)', '—', 'tomada no teto', '⚠ fica na frente da janela: pendurar no teto, afastada do vidro · saída a definir'],
        ['4 Apoio 2', '40', 'bancada livre (o que cabe)', '—', 'tomada de bancada', 'separa cooktop ↔ pia ✓ · ⚠ só 40: preparo apertado · conferir manual do cooktop'],
        ['5 Pia', '70', 'pia 70 · cuba 20 × 40', 'AF + esgoto + sifão', '—', 'vão sob a cuba só p/ sifão e registros ✓ · LL ao lado: mangueiras curtas ✓'],
        ['6 Lava-louças', '60', 'Midea 14 serv. 59,8 × 60 × 84,5', 'AF + esgoto no sifão da pia ao lado', 'tomada dedicada', 'longe do forno ✓ · fora da frente da ilha: porta abre livre ✓'],
        ['  Respiro', '15', '—', '—', '—', 'ventilação da geladeira · separa LL ↔ geladeira ✓'],
        ['7 Geladeira', '70', 'provável Electrolux IB54B 69,9 × 189,5 × 74,85', '—', 'tomada', '⚠ passa o peitoril ~20 cm · ⚠ avança ~5 cm · ⚠ a 7 cm do giro da porta'],
        ['Ilha (frente)', '180', 'ilha 180 × 80, sem cuba · tampo +90 (assumido)', '—', 'tomada no piso?', 'corredor 100 · porta do forno aberta (~50) deixa ~50'],
        ['TOTAL', '%d' % ((KEND - KY0) / 10), 'do canto sul até a geladeira', '', '', 'livre até o giro da porta do hall: %d cm' % ((5510 - KEND) / 10)],
    ]
    y = 2700
    for c, t in zip(cols, head): ax.text(c, y, t, fontsize=7, weight='bold')
    ax.plot([-1200, 10100], [y - 90, y - 90], color='#333', lw=.6)
    for r in rows:
        y -= 330
        for c, t in zip(cols, r):
            ax.text(c, y, t, fontsize=6.4, color=RED if '⚠' in t else '#222', weight='bold' if r[0] == 'TOTAL' else 'normal')
        ax.plot([-1200, 10100], [y - 110, y - 110], color='#ccc', lw=.4)

def save(fn, name):
    fig = plt.figure(figsize=(16.54, 11.69))  # A3 paisagem
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96]); fn(ax)
    name = 'MaxHaus81_UP-R09_' + name.replace('UP-0', '0')
    for ext in ('svg', 'png', 'pdf'):
        fig.savefig(f'{OUT}/{name}.{ext}', dpi=150 if ext == 'png' else None)
    return fig

figs = [save(sheet1, 'UP-01_Planta_Upfloor'), save(sheet2, 'UP-02_Sobreposicao_Main_Up'),
        save(sheet3, 'UP-03_Mapa_Mental'), save(sheet4, 'UP-04_Cozinha_Gourmet_Planta'), save(sheet5, 'UP-05_Cozinha_Gourmet_Vista_Frontal')]
with PdfPages(f'{OUT}/MaxHaus81_UP-R09_Caderno_A3.pdf') as pdf:
    for f in figs: pdf.savefig(f)

# ================= DXF (mm) =================
doc = ezdxf.new('R2018', setup=True); doc.units = 4; msp = doc.modelspace()
for n, c in (('UP-PAR', 7), ('UP-MURETA', 8), ('UP-ESQ', 5), ('UP-PISCINA', 4), ('UP-DECK', 30),
             ('UP-ESCADA-VAZIO', 1), ('UP-EQUIP', 9), ('UP-TXT', 7), ('REF-MAIN-ESCADA', 1), ('REF-MAIN-CLARAB', 4)):
    doc.layers.add(n, color=c)
def R(x0, y0, x1, y1, L): msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={'layer': L})
for n, (a, b, c, d, h, base) in W.items(): R(a, b, c, d, 'UP-MURETA' if n in low else 'UP-PAR')
for n in ('GLTF_34', 'GLTF_35', 'GLTF_36', 'GLTF_37'):
    a, b, c, d, *_ = rect_of(n); msp.add_line((a, b), (c, d), dxfattribs={'layer': 'UP-ESQ'})
for n in ('GLTF_50', 'GLTF_53', 'GLTF_54', 'GLTF_51'):  # mesa GLTF_55 sai (R08: ilha)
    a, b, c, d, *_ = rect_of(n); R(a, b, c, d, 'UP-EQUIP')
R(*POOL_OUT, 'UP-PISCINA')
doc.layers.add('UP-COZINHA', color=6)
doc.layers.add('UP-COIFA', color=8, linetype='DASHED')
R(COIFA_X[0], COIFA_Y[0], COIFA_X[1], COIFA_Y[1], 'UP-COIFA')
doc.layers.add('UP-ILHA', color=2)
R(*ILHA, 'UP-ILHA')
msp.add_text('ILHA 180x80', dxfattribs={'layer': 'UP-ILHA', 'height': 60, 'rotation': 90}).set_placement(((ILHA[0] + ILHA[2]) / 2, (ILHA[1] + ILHA[3]) / 2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
msp.add_text('COIFA 90 (proj., base +155)', dxfattribs={'layer': 'UP-COIFA', 'height': 50, 'rotation': 90}).set_placement((COIFA_X[1] + 60, (COIFA_Y[0] + COIFA_Y[1]) / 2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
for n, y0, y1, c, h in KMOD:
    R(KX0, y0, KX0 + KD, y1, 'UP-COZINHA'); msp.add_text(n, dxfattribs={'layer': 'UP-COZINHA', 'height': 60, 'rotation': 90}).set_placement((KX0 + KD / 2, (y0 + y1) / 2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
msp.add_lwpolyline(DECK_POLY, close=True, dxfattribs={'layer': 'UP-DECK'})
R(1655, 6640, 4400, 7480, 'UP-ESCADA-VAZIO'); R(*stair_box, 'REF-MAIN-ESCADA'); R(*CLAR, 'REF-MAIN-CLARAB')
for n, s, x, y in rooms:
    msp.add_text(n, dxfattribs={'layer': 'UP-TXT', 'height': 120}).set_placement((x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
doc.saveas(f'{OUT}/MaxHaus81_UP-R09_Planta_Upfloor.dxf')
print('ok')
