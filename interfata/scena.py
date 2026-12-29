"""Desenul cotetului. Primeste senzorii si iesirile si le arata."""
import math

from desen import ALB, GALBEN, ROSU, VERDE, amesteca

L, H = 392, 322     # dimensiunea scenei


def deseneaza(d, x0, y0, s, i, cadru, unghi):
    def x(v): return x0 + v
    def y(v): return y0 + v

    zi = min(1, s["lumina"] / 180)
    d.drept(x(0), y(0), x(L), y(H), umple=amesteca("#18213f", "#a8d7ef", zi))
    if s["lumina"] >= 90:
        d.oval(x(325), y(18), x(371), y(64), umple="#ffd34d")
    else:
        for sx, sy in ((30, 30), (80, 62), (120, 22), (255, 28), (300, 74), (22, 95), (365, 110)):
            d.oval(x(sx), y(sy), x(sx + 3), y(sy + 3), umple="#e8ebf5")
        d.oval(x(328), y(20), x(366), y(58), umple="#eceadb")
    d.drept(x(0), y(258), x(L), y(H), umple=amesteca("#1f3f2a", "#83bf66", zi))

    # casa
    d.drept(x(40), y(122), x(352), y(284), umple="#b9793f", contur="#6e4320", gros=2)
    for yy in range(142, 284, 20):
        d.linie(x(42), y(yy), x(350), y(yy), culoare="#a2682f")
    d.poligon(x(20), y(124), x(196), y(40), x(372), y(124), umple="#8c3b2e",
              contur="#5c241b", gros=2)

    _ventilator(d, x(82), y(174), i.ventilator, unghi)
    _usa(d, x, y, s, i)
    _rezervor(d, x(277), y(190), "Mancare", s["mancare"], "#e2b93b", i.led_mancare)
    _rezervor(d, x(326), y(190), "Apa", s["apa"], "#4aa3df", i.led_apa)

    # alarma
    aprins = i.alarma and cadru % 10 < 6
    if aprins:
        for g in range(180, 361, 30):
            cx, cy = math.cos(math.radians(g)), math.sin(math.radians(g))
            d.linie(x(196 + 20 * cx), y(94 + 20 * cy), x(196 + 32 * cx), y(94 + 32 * cy),
                    culoare="#ffb3a7", gros=3)
    d.oval(x(183), y(81), x(209), y(107), umple="#ff4a36" if aprins else "#5b2a22",
           contur="#3a1711", gros=2)
    if i.alarma:
        d.rotund(x(126), y(6), x(266), y(32), umple=ROSU, r=6)
        d.text(x(196), y(19), "ALARMA", 14, ALB, gros=True, ancora="center")


def _ventilator(d, cx, cy, pornit, unghi):
    d.oval(cx - 30, cy - 30, cx + 30, cy + 30, umple="#39424a", contur="#20272c", gros=2)
    for n in range(3):
        d.arc(cx - 25, cy - 25, cx + 25, cy + 25, 120 * n - math.degrees(unghi), 55,
              "#eaf1f4" if pornit else "#87919a")
    d.text(cx, cy + 45, "pornit" if pornit else "oprit", 12, ALB, gros=bool(pornit),
           ancora="center")


def _rezervor(d, cx, sus, nume, nivel, culoare, led):
    if led:
        d.oval(cx - 11, sus - 27, cx + 11, sus - 5, umple="#ffb3a7")
    d.oval(cx - 6, sus - 22, cx + 6, sus - 10, umple="#ff3b28" if led else "#5b4a3d",
           contur="#3b2a1e")
    d.drept(cx - 14, sus, cx + 14, sus + 68, umple="#f4efe4", contur="#5a4632")
    d.drept(cx - 13, sus + 68 - 67 * nivel / 100, cx + 13, sus + 68, umple=culoare)
    d.text(cx, sus + 79, nume, 11, ALB, ancora="center")


def _usa(d, x, y, s, i):
    x1, x2, sus, jos = x(150), x(232), y(180), y(284)
    d.drept(x1, sus, x2, jos, umple="#2a1a10")
    _gaina(d, x(188), y(258))
    if s["obstacol"]:
        d.drept(x(172), y(256), x(212), y(284), umple="#c99a5b", contur="#6b4a22", gros=2)
        d.linie(x(172), y(256), x(212), y(284), culoare="#6b4a22", gros=2)
        d.linie(x(212), y(256), x(172), y(284), culoare="#6b4a22", gros=2)
    margine = jos - (jos - sus) * i.pozitie / 100
    if margine > sus:
        d.drept(x1, sus, x2, margine, umple="#e6bd7a", contur="#7a5426", gros=2)
        for f in (1, 2):
            xx = x1 + (x2 - x1) * f / 3
            d.linie(xx, sus + 2, xx, margine - 2, culoare="#c79a55")
    d.drept(x1, sus, x2, jos, contur="#573618", gros=4)

    text = ["usa oprita", "▲ se ridica", "▼ coboara"][i.motor % 3]
    if i.motor == 0:
        text = {0: "inchisa", 100: "deschisa"}.get(
            i.pozitie, "fortata!" if s["forteaza"] else "intredeschisa")
    if i.motor:
        d.rotund(x(148), y(152), x(234), y(172), umple=VERDE, r=5)
    d.text(x(191), y(162), text, 12, ALB, gros=bool(i.motor), ancora="center")
    if s["forteaza"]:
        _vulpe(d, x(146), y(292))


def _gaina(d, x, y):
    for p in (-4, 5):
        d.linie(x + p, y + 12, x + p, y + 23, culoare="#e39b2d", gros=2)
    d.poligon(x - 17, y, x - 31, y - 16, x - 12, y - 7, umple="#efe9dc")
    d.oval(x - 20, y - 12, x + 17, y + 16, umple="#fffaf0", contur="#d8cfbd")
    d.oval(x + 10, y - 35, x + 19, y - 26, umple=ROSU)
    d.oval(x + 6, y - 29, x + 24, y - 9, umple="#fffaf0", contur="#d8cfbd")
    d.poligon(x + 23, y - 21, x + 32, y - 18, x + 23, y - 14, umple="#e39b2d")
    d.oval(x + 15, y - 23, x + 19, y - 19, umple="#222222")


def _vulpe(d, x, y):
    """Vulpea care forteaza usa (x, y = picioarele, langa usa)."""
    o, i = "#dd7a2f", "#8a4213"
    d.poligon(x - 34, y - 8, x - 62, y - 6, x - 74, y - 34, x - 50, y - 26, umple=o, contur=i,
              neted=True)
    d.oval(x - 6, y - 46, x - 40, y, umple=o, contur=i)
    d.linie(x - 12, y - 34, x + 12, y - 26, culoare=i, gros=6)
    d.linie(x - 12, y - 24, x + 12, y - 14, culoare=i, gros=6)
    d.poligon(x - 4, y - 66, x - 8, y - 86, x - 19, y - 70, umple=o, contur=i)
    d.poligon(x - 24, y - 70, x - 36, y - 84, x - 38, y - 62, umple=o, contur=i)
    d.poligon(x + 8, y - 50, x - 5, y - 70, x - 37, y - 70, x - 38, y - 46, x - 10, y - 42,
              umple=o, contur=i)
    d.oval(x + 11, y - 54, x + 3, y - 46, umple="#222222")
    d.oval(x - 10, y - 62, x - 15, y - 57, umple=GALBEN, contur="#222222")
