"""Ajutor de desen: toate coordonatele sunt pentru o fereastra de 1280 x 700
si se inmultesc cu un factor, ca interfata sa incapa pe orice ecran."""
import tkinter.font as tkfont

LATIME, INALTIME = 1280, 700

FUNDAL, ALB, CERNEALA = "#e9eee8", "#ffffff", "#22302f"
STINS, LINIE = "#66736f", "#ccd5ce"
GALBEN, GALBEN_PAL = "#ffcf4d", "#fff4d1"
VERDE, ROSU, GRI = "#2f7d4f", "#c0392b", "#dfe5df"


def amesteca(a, b, t):
    """Culoare intre a si b (t intre 0 si 1)."""
    va = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    vb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(va, vb))


def alege_font(*nume):
    disponibile = set(tkfont.families())
    return next((n for n in nume if n in disponibile), nume[-1])


class Desen:
    def __init__(self, panza):
        self.c, self.k, self.strat = panza, 1.0, ""
        self.normal = alege_font("Segoe UI", "Noto Sans", "DejaVu Sans", "Helvetica")
        self.mono = alege_font("Consolas", "DejaVu Sans Mono", "Courier")

    def incepe(self, strat):
        """Sterge un strat si continua desenul in el."""
        self.c.delete(strat)
        self.strat = strat

    def _p(self, coord):
        return [v * self.k for v in coord]

    def _stil(self, umple, contur, gros):
        return dict(fill=umple, outline=contur, width=gros * self.k if contur else 0,
                    tags=self.strat)

    def drept(self, x1, y1, x2, y2, umple="", contur="", gros=1):
        self.c.create_rectangle(*self._p((x1, y1, x2, y2)), **self._stil(umple, contur, gros))

    def oval(self, x1, y1, x2, y2, umple="", contur="", gros=1):
        self.c.create_oval(*self._p((x1, y1, x2, y2)), **self._stil(umple, contur, gros))

    def poligon(self, *coord, umple="", contur="", gros=1, neted=False):
        self.c.create_polygon(*self._p(coord), smooth=neted, **self._stil(umple, contur, gros))

    def rotund(self, x1, y1, x2, y2, umple="", contur="", r=8, gros=1):
        """Dreptunghi cu colturi rotunjite."""
        p = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y1 + r,
             x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
             x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
        self.poligon(*p, umple=umple, contur=contur, gros=gros, neted=True)

    def linie(self, *coord, culoare=LINIE, gros=1):
        self.c.create_line(*self._p(coord), fill=culoare, width=gros * self.k,
                           capstyle="round", tags=self.strat)

    def arc(self, x1, y1, x2, y2, start, extent, umple):
        self.c.create_arc(*self._p((x1, y1, x2, y2)), start=start, extent=extent,
                          fill=umple, outline="", tags=self.strat)

    def text(self, x, y, text, marime=13, culoare=CERNEALA, gros=False, mono=False,
             ancora="nw", latime=0):
        """Intoarce coordonata y de sub text."""
        font = (self.mono if mono else self.normal, -max(8, round(marime * self.k)),
                "bold" if gros else "normal")
        i = self.c.create_text(x * self.k, y * self.k, text=text, fill=culoare, font=font,
                               anchor=ancora, width=latime * self.k, tags=self.strat)
        return self.c.bbox(i)[3] / self.k
