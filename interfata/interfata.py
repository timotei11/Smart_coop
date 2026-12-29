"""Interfata cotetului. Se porneste cu: ruleaza.py

  1. Senzorii   - ii schimbi tu
  2. Procesorul - programul in asamblare, executat de procesorul din Verilog
  3. Cotetul    - arata iesirile comandate de procesor

Interfata nu ia nicio decizie, doar afiseaza ce a executat procesorul.
"""
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import scena
import toate
from asamblor import asambleaza, prima_trecere
from desen import (ALB, CERNEALA, FUNDAL, GALBEN, GALBEN_PAL, GRI, INALTIME, LATIME, LINIE,
                   ROSU, STINS, VERDE, Desen)
from explicatii import STARI, concluzie, evenimente, explica
from simulare import Simulare

PERIOADA_MS = 50
INSTRUCTIUNI_PE_CADRU = 200     # la viteza normala
PAUZA_LENT = 0.9                # secunde intre instructiuni la "Incetinit"
VITEZE_DEMO = [("Normal", 1.0), ("Lent", 0.5), ("Foarte lent", 0.25)]
RANDURI = 18                    # cate randuri de cod incap

FUNCTII = [("FAN", "Ventilator"), ("USA", "Usa"), ("HRANA", "Mancare si apa"),
           ("PAZA", "Securitate")]
# ce functie se uita la fiecare senzor
FUNCTIE_SENZOR = {"temperatura": "FAN", "lumina": "USA", "obstacol": "USA", "mancare": "HRANA",
                  "apa": "HRANA", "armat": "PAZA", "forteaza": "PAZA", "reset_alarma": "PAZA"}
INITIAL = {"temperatura": 25, "lumina": 200, "obstacol": 0, "mancare": 80, "apa": 80,
           "armat": 1, "reset_alarma": 0, "forteaza": 0}

# Demonstratia: (text, ce schimbam, cand trecem mai departe)
DEMO = [
    ("E zi si sunt 25 °C. Totul e in regula.", dict(INITIAL), None),
    ("Se face cald: 33 °C. Procesorul porneste ventilatorul.", {"temperatura": 33}, None),
    ("29 °C: ventilatorul ramane pornit, ca sa nu se tot porneasca si opreasca.",
     {"temperatura": 29}, None),
    ("26 °C: s-a racorit destul, ventilatorul se opreste.", {"temperatura": 26}, None),
    ("Mancarea a scazut la 15%: se aprinde LED-ul.", {"mancare": 15}, None),
    ("Am pus mancare: LED-ul se stinge.", {"mancare": 90}, None),
    ("Se lasa seara: usa coboara.", {"lumina": 20}, lambda i: i.pozitie < 45),
    ("Apare ceva in usa! Usa se redeschide.", {"obstacol": 1}, lambda i: i.pozitie == 100),
    ("Obstacolul a disparut: usa se inchide complet.", {"obstacol": 0},
     lambda i: i.pozitie == 0),
    ("O vulpe forteaza usa! Usa rezista, iar alarma porneste.", {"forteaza": 1}, None),
    ("Vulpea a fugit, dar alarma suna pana o opreste cineva.", {"forteaza": 0}, None),
    ("Resetam alarma: s-a facut liniste.", {"reset_alarma": 1}, None),
    ("Dimineata: s-a luminat, usa se deschide.", {"lumina": 200}, lambda i: i.pozitie == 100),
    ("Gata! Acum schimba tu senzorii din stanga.", {}, None),
]


class Aplicatie:
    def __init__(self, radacina, simulare, sursa):
        self.rad, self.sim = radacina, simulare
        self.program, self.simboluri, self.etichete = prima_trecere(sursa)
        self.coduri = asambleaza(sursa)[0]
        self.nume_la = {}
        for nume, adresa in self.etichete.items():
            self.nume_la.setdefault(adresa, nume)
        # intervalul de adrese al fiecarei functii (BUCLA = programul principal)
        inceput = [self.etichete[f] for f, _ in FUNCTII] + [len(self.program)]
        self.interval = {f: (inceput[n], inceput[n + 1]) for n, (f, _) in enumerate(FUNCTII)}
        self.interval["BUCLA"] = (0, inceput[0])
        self.citire_reset = {a for a, _, ins, op, _ in self.program
                             if ins == "LOAD" and op[1].upper() == "[RESET_ALARMA]"}
        self.scriere_motor = {a for a, _, ins, op, _ in self.program
                              if ins == "STORE" and op[1].upper() == "[MOTOR]"}

        self.senzori = dict(INITIAL)
        self.functie = "FAN"
        self.mod = "normal"             # normal / lent / pas
        self.trecere = []               # instructiunile din trecerea in curs prin bucla
        self.completa = []              # ultima trecere completa
        self.usa_retinuta = ([], 0)     # trecerea in care usa a primit o comanda noua
        self.jurnal = []
        self.demo = None                # numarul pasului din demonstratie
        self.demo_timp = 0              # cat a trecut din pasul curent (secunde)
        self.demo_viteza = 1.0
        self.pauza = False
        self.ultimul_cadru = time.monotonic()
        self.vedere = None              # None / "program" / "instructiuni" (fereastra mare)
        self.cadru = self.unghi = 0
        self.ultima_lenta = 0
        self.zone = {}                  # strat -> [(x1, y1, x2, y2, functie, tragere)]
        self.tras = None
        self.desenat = {}
        self.job = None

        radacina.title("Cotet inteligent - procesor pe 8 biti")
        radacina.configure(bg=FUNDAL)
        k = min(1.6, (radacina.winfo_screenwidth() - 20) / LATIME,
                (radacina.winfo_screenheight() - 90) / INALTIME)
        self.c = tk.Canvas(radacina, width=int(LATIME * k), height=int(INALTIME * k),
                           bg=FUNDAL, highlightthickness=0)
        self.c.pack(fill="both", expand=True)
        self.d = Desen(self.c)
        self.d.k = k
        self.c.bind("<Configure>", self.redimensioneaza)
        self.c.bind("<Button-1>", self.apasa)
        self.c.bind("<B1-Motion>", self.trage)
        self.c.bind("<ButtonRelease-1>", lambda _: setattr(self, "tras", None))
        self.c.bind("<Motion>", self.misca)
        radacina.bind("<space>", lambda _: self.spatiu())
        radacina.bind("<Escape>", lambda _: self.arata(None))
        radacina.protocol("WM_DELETE_WINDOW", self.inchide)

        self.iesiri, urma = self.sim.ruleaza(self.senzori, INSTRUCTIUNI_PE_CADRU)
        self.inregistreaza(urma)
        self.noteaza("bine", "Simularea a pornit")
        self.bucla()

    # ------------------------------------------------------------ simularea
    def ruleaza(self, cate):
        vechi = self.iesiri
        self.iesiri, urma = self.sim.ruleaza(self.senzori, cate)
        self.inregistreaza(urma)
        for fel, text in evenimente(vechi, self.iesiri, self.senzori):
            self.noteaza(fel, text)

    def inregistreaza(self, urma):
        for e in urma:
            if e.adresa == self.etichete["BUCLA"] and self.trecere:
                self.completa = self.trecere
                if any(x.adresa in self.scriere_motor for x in self.trecere):
                    self.usa_retinuta = (self.trecere, time.monotonic() + 3 / self.viteza())
                self.trecere = []
            self.trecere.append(e)
            # butonul de resetare ramane apasat pana il citeste programul
            if e.adresa in self.citire_reset and self.senzori["reset_alarma"]:
                self.senzori["reset_alarma"] = 0
                self.desenat.pop("senzori", None)

    def viteza(self):
        return self.demo_viteza if self.demo is not None else 1.0

    def spatiu(self):
        if self.demo is not None:
            self.pune_pauza()
        else:
            self.urmatoarea()

    def urmatoarea(self):
        if self.mod == "pas":
            self.ruleaza(1)
            self.functie = self.functia_adresei(self.trecere[-1].adresa)

    def mergi_la(self, functie):
        """In modurile lente, ruleaza pana la prima instructiune a functiei."""
        tinta = self.etichete[functie]
        for _ in range(500):
            self.ruleaza(1)
            if self.trecere[-1].adresa == tinta:
                break
        self.functie = functie
        self.ultima_lenta = time.monotonic()

    def functia_adresei(self, adresa):
        return next(f for f, (a, b) in self.interval.items() if a <= adresa < b)

    # ------------------------------------------------------------ comenzi
    def seteaza(self, nume, valoare):
        if self.senzori[nume] == valoare:
            return
        self.senzori[nume] = valoare
        if self.mod == "normal":
            self.functie = FUNCTIE_SENZOR[nume]

    def alege_functie(self, functie):
        if self.mod == "normal":
            self.functie = functie
        else:
            self.mergi_la(functie)

    def alege_mod(self, mod):
        vechi, self.mod = self.mod, mod
        if mod != "normal":
            self.opreste_demo()
            if vechi == "normal":
                self.mergi_la(self.functie if self.functie != "BUCLA" else "FAN")
        elif self.functie == "BUCLA":
            self.functie = "FAN"

    def porneste_demo(self):
        self.alege_mod("normal")
        self.pauza = False
        self.pas_demo(0)

    def opreste_demo(self):
        self.demo, self.pauza = None, False

    def pune_pauza(self):
        self.pauza = not self.pauza

    def alege_viteza_demo(self, viteza):
        self.demo_viteza = viteza

    def pas_demo(self, n):
        self.demo, self.demo_timp = n, 0
        for nume, valoare in DEMO[n][1].items():
            self.seteaza(nume, valoare)

    def avanseaza_demo(self, secunde):
        n = self.demo
        self.demo_timp += secunde * self.demo_viteza
        gata = DEMO[n][2] is None or DEMO[n][2](self.iesiri)
        # obstacolul trebuie sa apara cat usa inca se misca, deci acolo nu asteptam 5 secunde
        minim = 1 if "obstacol" in DEMO[min(n + 1, len(DEMO) - 1)][1] and self.iesiri.motor else 5
        if (self.demo_timp > minim and gata) or self.demo_timp > 14:
            if n + 1 < len(DEMO):
                self.pas_demo(n + 1)
            else:
                self.opreste_demo()

    def arata(self, vedere):
        """Deschide sau inchide (None) fereastra mare cu programul."""
        self.vedere = vedere
        self.c.delete("toate")
        self.zone.pop("toate", None)
        self.desenat.clear()

    def noteaza(self, fel, text):
        self.jurnal.insert(0, (time.strftime("%H:%M:%S"), fel, text))
        del self.jurnal[8:]

    # ------------------------------------------------------------ mouse
    def gaseste(self, ev):
        x, y = ev.x / self.d.k, ev.y / self.d.k
        # fereastra mare le acopera pe celelalte, in afara de randul de sus
        straturi = ["toate"] if self.vedere and y > 58 else list(self.zone)
        for lista in [self.zone.get(strat, []) for strat in straturi]:
            for zona in lista:
                if zona[0] <= x <= zona[2] and zona[1] <= y <= zona[3]:
                    return zona, x
        return None, x

    def apasa(self, ev):
        zona, x = self.gaseste(ev)
        if not zona:
            return
        if zona[5]:
            self.tras = zona[4]
            zona[4](x)
        else:
            zona[4]()

    def trage(self, ev):
        if self.tras:
            self.tras(ev.x / self.d.k)

    def misca(self, ev):
        self.c.config(cursor="hand2" if self.gaseste(ev)[0] else "")

    def zona(self, x1, y1, x2, y2, functie, tragere=False):
        self.zone[self.d.strat].append((x1, y1, x2, y2, functie, tragere))

    def redimensioneaza(self, ev):
        self.d.k = max(0.4, min(ev.width / LATIME, ev.height / INALTIME))
        self.desenat.clear()

    # ------------------------------------------------------------ bucla interfetei
    def bucla(self):
        acum = time.monotonic()
        secunde, self.ultimul_cadru = min(0.5, acum - self.ultimul_cadru), acum
        try:
            if self.pauza:
                self.usa_retinuta = (self.usa_retinuta[0], self.usa_retinuta[1] + secunde)
            elif self.mod == "normal":
                self.ruleaza(int(INSTRUCTIUNI_PE_CADRU * self.viteza()))
            elif self.mod == "lent" and time.monotonic() - self.ultima_lenta > PAUZA_LENT:
                self.ultima_lenta = time.monotonic()
                self.ruleaza(1)
                self.functie = self.functia_adresei(self.trecere[-1].adresa)
        except (OSError, RuntimeError) as e:
            messagebox.showerror("Eroare", str(e))
            self.rad.destroy()
            return
        if not self.pauza:
            if self.demo is not None:
                self.avanseaza_demo(secunde)
            self.cadru += 1
            if self.iesiri.ventilator:
                self.unghi += 0.5 * self.viteza()

        s, i = self.senzori, self.iesiri
        # fiecare strat se redeseneaza doar cand s-a schimbat ceva in el
        self.strat("antet", (self.demo, self.pauza, self.demo_viteza), self.deseneaza_antet)
        self.job = self.rad.after(PERIOADA_MS, self.bucla)
        if self.vedere:
            urma = self.trecere if self.mod != "normal" else self.completa
            self.strat("toate", (self.vedere, self.mod, tuple(urma)),
                       lambda: toate.deseneaza(self, urma))
            return
        self.strat("senzori", tuple(s.values()), self.deseneaza_senzori)
        urma = self.urma_afisata()
        self.strat("procesor", (self.functie, self.mod, i, tuple(s.values()), tuple(urma)),
                   lambda: self.deseneaza_procesor(urma))
        self.strat("cotet", self.cadru, lambda: scena.deseneaza(
            self.d, 872, 100, s, i, self.cadru, self.unghi))
        self.strat("jurnal", tuple(self.jurnal), self.deseneaza_jurnal)

    def strat(self, nume, cheie, deseneaza):
        if nume in self.desenat and self.desenat[nume] == cheie:
            return
        self.desenat[nume] = cheie
        self.zone[nume] = []
        self.d.incepe(nume)
        deseneaza()

    def urma_afisata(self):
        if self.mod != "normal":
            return self.trecere
        if self.functie == "USA" and time.monotonic() < self.usa_retinuta[1]:
            return self.usa_retinuta[0]
        return self.completa

    # ------------------------------------------------------------ desen
    def buton(self, x1, y1, x2, y2, text, functie, activ=False, culoare=None):
        umple = culoare or (CERNEALA if activ else ALB)
        self.d.rotund(x1, y1, x2, y2, umple=umple, contur=umple if culoare or activ else "#9aa7a1",
                      r=6)
        self.d.text((x1 + x2) / 2, (y1 + y2) / 2, text, 13,
                    ALB if activ or culoare else CERNEALA, gros=True, ancora="center")
        self.zona(x1, y1, x2, y2, functie)

    def deseneaza_antet(self):
        d = self.d
        if self.demo is not None:
            d.rotund(16, 10, 820, 52, umple=GALBEN)
            d.text(28, 31, f"{self.demo + 1}/{len(DEMO)}", 13, ancora="w")
            d.text(72, 31, DEMO[self.demo][0], 17, gros=True, ancora="w")
            self.buton(828, 13, 914, 49, "▶ Continua" if self.pauza else "Pauza",
                       self.pune_pauza, culoare=VERDE if self.pauza else None)
            for x1, x2, (text, v) in zip((922, 994, 1048), (990, 1044, 1156), VITEZE_DEMO):
                self.buton(x1, 13, x2, 49, text, lambda v=v: self.alege_viteza_demo(v),
                           activ=v == self.demo_viteza)
            self.buton(1166, 13, 1264, 49, "Opreste", self.opreste_demo, culoare=ROSU)
        else:
            d.text(16, 8, "Cotet inteligent", 22, gros=True)
            d.text(16, 35, "Tu schimbi senzorii, procesorul nostru pe 8 biti ruleaza programul "
                           "si hotaraste, cotetul reactioneaza.", 14, STINS)
            self.buton(1092, 13, 1264, 49, "▶ Demonstratie", self.porneste_demo, culoare=VERDE)

        for x1, x2, nr, titlu, sub in ((16, 266, 1, "Senzorii", "ii schimbi tu"),
                                       (290, 848, 2, "Procesorul", "citeste, compara, hotaraste"),
                                       (872, 1264, 3, "Cotetul", "face ce spune procesorul")):
            d.oval(x1, 66, x1 + 26, 92, umple=CERNEALA)
            d.text(x1 + 13, 79, str(nr), 14, ALB, gros=True, ancora="center")
            d.text(x1 + 34, 79, titlu, 17, gros=True, ancora="w")
            d.text(x1 + (160 if nr == 2 else 134), 79, sub, 13, STINS, ancora="w")
            if nr < 3:
                d.poligon(x2 + 6, 350, x2 + 19, 362, x2 + 6, 374, umple=CERNEALA)
        self.buton(660, 65, 848, 93, "Vezi tot programul", lambda: self.arata("program"))
        d.rotund(16, 100, 266, 686, umple=ALB, contur=LINIE)
        d.rotund(290, 100, 848, 686, umple=ALB, contur=LINIE)
        self.c.tag_lower("antet")

    # --- 1. senzorii
    def deseneaza_senzori(self):
        p, y = self.simboluri, 110
        cald, racorit = p["CALD"] - 1, p["RACORIT"]
        seara, zi = p["INTUNERIC"], p["LUMINOS"] - 1
        putin, destul = p["PUTIN"], p["DESTUL"] - 1
        self.slider(y, "temperatura", "Temperatura", 50, " °C", racorit, cald,
                    f"sub {racorit} opreste, peste {cald} porneste", "#9ccbe8", "#f0a184")
        self.slider(y + 88, "lumina", "Lumina", 255, "", seara, zi,
                    f"sub {seara} e noapte, peste {zi} e zi", "#5b6796", "#ffdf80")
        self.buton(28, y + 164, 136, y + 190, "Noapte", lambda: self.seteaza("lumina", 20))
        self.buton(146, y + 164, 254, y + 190, "Zi", lambda: self.seteaza("lumina", 200))
        limita = f"sub {putin} avertizeaza, peste {destul} e bine"
        self.slider(y + 202, "mancare", "Mancare", 100, "%", putin, destul, limita,
                    "#f0a184", "#a9d5b5")
        self.slider(y + 290, "apa", "Apa", 100, "%", putin, destul, limita, "#f0a184", "#a9d5b5")
        y += 382
        self.d.linie(28, y, 254, y)
        self.comutator(y + 12, "obstacol", "Obstacol in usa")
        self.comutator(y + 46, "forteaza", "O vulpe forteaza usa")
        self.comutator(y + 80, "armat", "Sistem de alarma armat")
        self.buton(28, y + 122, 254, y + 154, "Reseteaza alarma",
                   lambda: self.seteaza("reset_alarma", 1), activ=bool(self.senzori["reset_alarma"]))

    def slider(self, y, nume, titlu, maxim, unitate, jos, sus, nota, cul_jos, cul_sus):
        """Slider cu zone colorate: sub primul prag, intre praguri, peste al doilea."""
        d, x1, x2, v = self.d, 34, 248, self.senzori[nume]

        def loc(val):
            return x1 + (x2 - x1) * val / maxim

        d.text(28, y, titlu, 14, gros=True)
        d.text(254, y - 3, f"{v}{unitate}", 18, gros=True, ancora="ne")
        d.drept(x1, y + 32, loc(jos), y + 40, umple=cul_jos)
        d.drept(loc(jos), y + 32, loc(sus), y + 40, umple="#d3d9d4")
        d.drept(loc(sus), y + 32, x2, y + 40, umple=cul_sus)
        d.oval(loc(v) - 9, y + 27, loc(v) + 9, y + 45, umple=CERNEALA, contur=ALB, gros=2)
        d.text(28, y + 51, nota, 12, STINS)

        def muta(x):
            self.seteaza(nume, round(min(1, max(0, (x - x1) / (x2 - x1))) * maxim))
        self.zona(x1 - 10, y + 22, x2 + 10, y + 50, muta, tragere=True)

    def comutator(self, y, nume, text):
        d, pornit = self.d, self.senzori[nume]
        d.rotund(28, y, 66, y + 22, umple=VERDE if pornit else "#a9b4ae", r=11)
        x = 47 if pornit else 31
        d.oval(x, y + 3, x + 16, y + 19, umple=ALB)
        d.text(76, y + 11, text, 14, ancora="w")
        self.zona(28, y - 4, 254, y + 26,
                  lambda: self.seteaza(nume, 0 if self.senzori[nume] else 1))

    # --- 2. procesorul
    def deseneaza_procesor(self, urma):
        d, i, s = self.d, self.iesiri, self.senzori
        texte = explica(urma, self.program)

        # cele patru functii, cu starea lor
        lipsa = [n for n, led in (("mancare", i.led_mancare), ("apa", i.led_apa)) if led]
        stari = {"FAN": (VERDE if i.ventilator else STINS, "pornit" if i.ventilator else "oprit"),
                 "USA": (VERDE if i.motor else STINS, STARI[i.stare % 4]),
                 "HRANA": (ROSU if lipsa else STINS,
                           "lipsa " + " si ".join(lipsa) if lipsa else "in regula"),
                 "PAZA": (ROSU if i.alarma else STINS,
                          "ALARMA" if i.alarma else "armat" if s["armat"] else "dezarmat")}
        for n, (f, titlu) in enumerate(FUNCTII):
            x = 300 + n * 135
            ales = f == self.functie
            d.rotund(x, 110, x + 130, 158, umple=GALBEN if ales else "#f3f6f2",
                     contur=CERNEALA if ales else LINIE, r=6)
            d.text(x + 10, 115, titlu, 14, gros=True)
            culoare, text = stari[f]
            d.text(x + 10, 135, text, 13, CERNEALA if ales and culoare == STINS else culoare,
                   gros=culoare != STINS)
            self.zona(x, 110, x + 130, 158, lambda f=f: self.alege_functie(f))

        # propozitia principala
        if self.mod == "normal":
            d.text(302, 184, concluzie(self.functie, s, i, self.simboluri), 15, gros=True,
                   ancora="w", latime=536)
        else:
            d.text(302, 173, "Acum:", 13, STINS, ancora="w")
            d.text(302, 192, texte[-1] if texte else "", 17, gros=True, ancora="w")

        self.deseneaza_cod(urma, texte)
        self.deseneaza_registre(urma)

        # viteza
        d.text(302, 664, "Viteza:", 13, STINS, ancora="w")
        for x, latime, mod, text in ((352, 78, "normal", "Normal"), (436, 92, "lent", "Incetinit"),
                                     (534, 100, "pas", "Pas cu pas")):
            self.buton(x, 650, x + latime, 678, text, lambda m=mod: self.alege_mod(m),
                       activ=self.mod == mod)
        if self.mod == "pas":
            self.buton(644, 650, 838, 678, "Urmatoarea (Space) ▶", self.urmatoarea, culoare=VERDE)

    def randuri(self, urma, texte):
        """Randurile de cod: (adresa sau None, text explicativ, fel)."""
        inceput, sfarsit = self.interval[self.functie]
        facute = {e.adresa: t for e, t in zip(urma, texte)}
        curenta = urma[-1].adresa if urma and self.mod != "normal" else None

        def rand(a):
            fel = "curent" if a == curenta else "facut" if a in facute else "sarit"
            return a, facute.get(a, ""), fel

        if self.mod != "normal" or sfarsit - inceput <= RANDURI:
            prim = inceput
            if curenta is not None and sfarsit - inceput > RANDURI:
                prim = min(max(inceput, curenta - RANDURI // 2), sfarsit - RANDURI)
            return [rand(a) for a in range(prim, min(sfarsit, prim + RANDURI))]

        # functie lunga, viteza normala: doar drumul parcurs, in ordinea executiei
        lista, anterior = [], None
        for e, t in zip(urma, texte):
            if inceput <= e.adresa < sfarsit:
                if anterior is not None and e.adresa != anterior + 1:
                    lista.append((None, "", "gol"))
                lista.append((e.adresa, t, "facut"))
                anterior = e.adresa
        return lista

    def deseneaza_cod(self, urma, texte):
        d = self.d
        d.text(302, 211, "eticheta", 11, STINS)
        d.text(408, 211, "program in asamblare", 11, STINS)
        d.text(590, 211, "ce inseamna", 11, STINS)
        d.linie(300, 228, 838, 228)
        lista = self.randuri(urma, texte)
        inalt = min(20, 356 / max(1, len(lista)))
        for n, (adresa, text, fel) in enumerate(lista):
            y = 232 + n * inalt
            mijloc = y + inalt / 2
            if fel == "gol":
                d.text(408, mijloc, "· · ·", 12, STINS, ancora="w")
                continue
            _, _, instr, op, _ = self.program[adresa]
            if fel != "sarit":
                d.drept(300, y, 838, y + inalt - 1,
                        umple=GALBEN if fel == "curent" else GALBEN_PAL)
            culoare = "#929d98" if fel == "sarit" else CERNEALA
            d.text(304, mijloc, self.nume_la.get(adresa, ""), 12,
                   culoare if fel == "sarit" else VERDE, mono=True, ancora="w")
            d.text(408, mijloc, f"{instr:<5} {', '.join(op)}", 12, culoare, mono=True,
                   gros=fel == "curent", ancora="w")
            d.text(590, mijloc, text, 12, culoare, gros=fel == "curent", ancora="w")

    def deseneaza_registre(self, urma):
        d = self.d
        d.linie(300, 592, 838, 592)
        if self.mod == "normal":
            d.drept(302, 603, 316, 613, umple=GALBEN_PAL, contur="#d9b94f")
            d.text(324, 608, "instructiunile executate la ultima trecere prin program", 13,
                   ancora="w")
            d.text(302, 629, "Programul se repeta la nesfarsit. Ca sa-l urmaresti pe rand, "
                             "alege „Pas cu pas”.", 12, STINS, ancora="w")
            return
        if not urma:
            return
        e = urma[-1]
        inainte = urma[-2] if len(urma) > 1 else e
        casete = [("R0", e.r0, inainte.r0, "registru"), ("R1", e.r1, inainte.r1, "registru"),
                  ("R2", e.r2, inainte.r2, "registru"), ("R3", e.r3, inainte.r3, "registru"),
                  ("Z", "da" if e.flaguri & 2 else "nu", "da" if inainte.flaguri & 2 else "nu",
                   "zero / egal?"),
                  ("C", "da" if e.flaguri & 1 else "nu", "da" if inainte.flaguri & 1 else "nu",
                   "mai mic?"),
                  ("PC", f"{e.urmatoarea:02X}h", f"{e.urmatoarea:02X}h", "urmeaza"),
                  ("SP", f"{e.sp:02X}h", f"{inainte.sp:02X}h", "stiva")]
        for n, (nume, val, vechi, nota) in enumerate(casete):
            x = 300 + n * 67.5
            d.rotund(x, 598, x + 64, 644, umple=GALBEN if val != vechi else GRI, r=5)
            d.text(x + 7, 612, nume, 12, STINS if val == vechi else CERNEALA, ancora="w")
            d.text(x + 58, 612, str(val), 15, gros=True, ancora="e")
            d.text(x + 32, 633, nota, 9.5, "#4c5955", ancora="center")

    # --- 3. ce s-a intamplat
    def deseneaza_jurnal(self):
        d = self.d
        d.rotund(872, 432, 1264, 686, umple=ALB, contur=LINIE)
        d.text(884, 440, "Ce s-a intamplat", 14, gros=True)
        y = 466
        for ora, fel, text in self.jurnal:
            culoare = {"bine": VERDE, "atentie": "#d98a1f", "pericol": ROSU}[fel]
            d.oval(886, y + 5, 894, y + 13, umple=culoare)
            d.text(902, y + 2, ora, 11, STINS, mono=True)
            y = d.text(962, y, text, 13, culoare if fel == "pericol" else CERNEALA,
                       gros=fel == "pericol", latime=294) + 6
            if y > 662:
                break

    def inchide(self):
        if self.job:
            self.rad.after_cancel(self.job)
        self.sim.opreste()
        self.rad.destroy()


def porneste(comanda, director):
    if sys.platform == "win32":     # text clar pe ecranele cu scalare
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    sursa = (Path(director) / "software" / "program.asm").read_text(encoding="utf-8")
    simulare = Simulare(comanda, director)
    radacina = tk.Tk()
    try:
        Aplicatie(radacina, simulare, sursa)
        radacina.mainloop()
    finally:
        simulare.opreste()
