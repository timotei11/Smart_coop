"""Fereastra mare: tot programul in asamblare sau lista celor 16 instructiuni."""
from desen import ALB, CERNEALA, GALBEN, GALBEN_PAL, LINIE, STINS, VERDE

TITLURI = {0: "Pornire", "BUCLA": "Bucla principala", "FAN": "Ventilator", "USA": "Usa",
           "HRANA": "Mancare si apa", "PAZA": "Securitate"}

INSTRUCTIUNI = [
    ("LOAD", "LOAD R0, [TEMPERATURA]", "Pune in registru o valoare: un numar, un registru sau ce e la o adresa"),
    ("STORE", "STORE R1, [VENTILATOR]", "Scrie registrul la o adresa: in RAM sau la o iesire"),
    ("ADD", "ADD R0, 5", "Aduna"),
    ("SUB", "SUB R0, 5", "Scade"),
    ("AND", "AND R0, 1", "SI logic, bit cu bit (verifica daca un bit este 1)"),
    ("OR", "OR R0, 1", "SAU logic, bit cu bit"),
    ("CMP", "CMP R0, 31", "Compara doua valori si tine minte rezultatul in Z (egal) si C (mai mic)"),
    ("JMP", "JMP BUCLA", "Sare mereu la eticheta"),
    ("JZ", "JZ PAZA_GATA", "Sare daca Z = 1 (la CMP: valorile sunt egale)"),
    ("JNZ", "JNZ PAZA_GATA", "Sare daca Z = 0 (la CMP: valorile sunt diferite)"),
    ("JC", "JC FAN_OFF", "Sare daca C = 1 (la CMP: prima e mai mica)"),
    ("JNC", "JNC FAN_ON", "Sare daca C = 0 (la CMP: prima e mai mare sau egala)"),
    ("PUSH", "PUSH R0", "Pune registrul pe stiva"),
    ("POP", "POP R0", "Ia inapoi ultima valoare de pe stiva"),
    ("CALL", "CALL FAN", "Intra intr-o subrutina si tine minte de unde a plecat"),
    ("RET", "RET", "Iese din subrutina si se intoarce unde a ramas"),
]


def deseneaza(app, urma):
    d = app.d
    d.drept(0, 60, 1280, 700, umple="#e9eee8")
    d.rotund(16, 62, 1264, 690, umple=ALB, contur=LINIE)
    app.buton(28, 70, 218, 98, f"Tot programul ({len(app.program)})",
              lambda: app.arata("program"), activ=app.vedere == "program")
    app.buton(226, 70, 416, 98, "Cele 16 instructiuni", lambda: app.arata("instructiuni"),
              activ=app.vedere == "instructiuni")
    app.buton(1140, 70, 1252, 98, "Inchide (Esc)", lambda: app.arata(None))
    if app.vedere == "program":
        _program(app, urma)
    else:
        _instructiuni(app)


def _program(app, urma):
    d = app.d
    d.drept(432, 78, 446, 90, umple=GALBEN_PAL, contur="#d9b94f")
    d.text(454, 84, "executate la ultima trecere.   Coloane: adresa, cod masina (hex), "
                    "eticheta, instructiune", 13, STINS, ancora="w")
    facute = {e.adresa for e in urma}
    curenta = urma[-1].adresa if urma and app.mod != "normal" else None

    # randurile: titlul fiecarei parti, apoi instructiunile ei
    randuri = []
    for adresa in range(len(app.program)):
        titlu = TITLURI.get(app.nume_la.get(adresa), TITLURI[0] if adresa == 0 else None)
        if titlu:
            randuri.append(titlu)
        randuri.append(adresa)
    pe_coloana = -(-len(randuri) // 3)
    inalt = min(16, 580 / pe_coloana)
    marime = min(12, inalt * 0.86)
    pozitii = [(28 + n // pe_coloana * 412, 105 + n % pe_coloana * inalt)
               for n in range(len(randuri))]
    # intai fundalurile, apoi textul, ca sa nu se acopere
    for r, (x, y) in zip(randuri, pozitii):
        if r == curenta or r in facute:
            d.drept(x - 3, y, x + 392, y + inalt - 0.5,
                    umple=GALBEN if r == curenta else GALBEN_PAL)
    for r, (x, y) in zip(randuri, pozitii):
        m = y + inalt / 2
        if isinstance(r, str):
            d.text(x, m, r, marime + 1, gros=True, ancora="w")
            continue
        _, _, instr, op, _ = app.program[r]
        d.text(x, m, f"{r:02X}  {app.coduri[r]:04X}", marime, STINS, mono=True, ancora="w")
        d.text(x + 74, m, app.nume_la.get(r, ""), marime, VERDE, mono=True, ancora="w")
        d.text(x + 188, m, f"{instr:<5} {', '.join(op)}", marime, CERNEALA, mono=True, ancora="w")


def _instructiuni(app):
    d = app.d
    folosite = [instr for _, _, instr, _, _ in app.program]
    for x, t in ((40, "instructiune"), (180, "exemplu"), (440, "ce face"), (1240, "de cate ori apare in program")):
        d.text(x, 122, t, 12, STINS, ancora="e" if x == 1240 else "w")
    for n, (nume, exemplu, text) in enumerate(INSTRUCTIUNI):
        y = 136 + n * 34
        d.linie(28, y, 1252, y)
        d.text(40, y + 17, nume, 16, VERDE, gros=True, mono=True, ancora="w")
        d.text(180, y + 17, exemplu, 14, mono=True, ancora="w")
        d.text(440, y + 17, text, 15, ancora="w")
        d.text(1240, y + 17, str(folosite.count(nume)), 15, gros=True, ancora="e")
