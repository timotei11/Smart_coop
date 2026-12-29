"""Traduce in romana ce face programul: fiecare instructiune si fiecare decizie.

Aici nu se decide nimic. Textele pornesc de la ce a executat deja procesorul.
"""
STARI = ["deschisa", "se inchide", "inchisa", "se deschide"]


def da_nu(v):
    return "da" if v else "nu"


CITIRI = {
    "TEMPERATURA": lambda v: f"Citeste temperatura: {v} °C",
    "LUMINA": lambda v: f"Citeste lumina: {v}",
    "MANCARE": lambda v: f"Citeste mancarea: {v}%",
    "APA": lambda v: f"Citeste apa: {v}%",
    "OBSTACOL": lambda v: f"E un obstacol in usa? {da_nu(v)}",
    "ARMAT": lambda v: f"E sistemul armat? {da_nu(v)}",
    "RESET_ALARMA": lambda v: f"E apasat butonul de resetare? {da_nu(v)}",
    "STARE": lambda v: f"Isi aminteste starea usii: {STARI[v % 4]}",
    "POZITIE_USA": lambda v: "Senzorul usii: " + {
        1: "complet inchisa", 2: "complet deschisa"}.get(v, "undeva la mijloc"),
}
SCRIERI = {
    "VENTILATOR": lambda v: ("Porneste" if v else "Opreste") + " ventilatorul",
    "ALARMA": lambda v: ("Porneste" if v else "Opreste") + " alarma",
    "LED_MANCARE": lambda v: ("Aprinde" if v else "Stinge") + " LED-ul de mancare",
    "LED_APA": lambda v: ("Aprinde" if v else "Stinge") + " LED-ul de apa",
    "MOTOR": lambda v: ["Opreste motorul usii", "Motorul ridica usa",
                        "Motorul coboara usa"][v % 3],
    "STARE": lambda v: f"Tine minte: usa {'e ' if v in (0, 2) else ''}{STARI[v % 4]}",
}


def explica(urma, program):
    """Cate o propozitie pentru fiecare instructiune din urma."""
    texte = []
    provine = {}        # registru -> numele adresei din care a fost citit
    comparatie = None   # (fel, a, b) pentru saltul care urmeaza
    for e in urma:
        _, _, instr, op, _ = program[e.adresa]
        z, c = e.flaguri >> 1 & 1, e.flaguri & 1
        nume = op[-1].strip("[] ").upper() if op else ""
        rd = op[0].upper() if op else ""

        if instr == "LOAD":
            if op[1].startswith("["):
                provine[rd] = nume
                t = CITIRI.get(nume, lambda v: f"Citeste {nume}: {v}")(e.b)
            else:
                provine[rd] = None
                t = f"Pune {e.b} in {rd}"
        elif instr == "STORE":
            t = SCRIERI.get(nume, lambda v: f"Scrie {v} la {nume}")(e.a)
        elif instr == "CMP" and provine.get(rd) == "STARE":
            t = f"E starea „{STARI[e.b % 4]}”? {da_nu(z)}"
            comparatie = ("intrebare", z, 0)
        elif instr == "CMP":
            t = f"Compara {e.a} cu {e.b}: " + ("egal" if z else "mai mic" if c else "mai mare")
            comparatie = ("numere", e.a, e.b)
        elif instr == "AND":
            if provine.get(rd) == "POZITIE_USA":
                t = f"E complet {'inchisa' if e.b == 1 else 'deschisa'}? {da_nu(not z)}"
            else:
                t = f"{e.a} AND {e.b} = {e.a & e.b}"
            comparatie = ("intrebare", not z, 0)
        elif instr in ("JZ", "JNZ", "JC", "JNC"):
            fel, a, b = comparatie or ("intrebare", z, 0)
            if fel == "intrebare":
                motiv = da_nu(a).capitalize()
            elif instr in ("JC", "JNC"):
                motiv = f"{a} {'<' if c else '≥'} {b}"
            else:
                motiv = f"{a} {'=' if z else '≠'} {b}"
            sare = e.urmatoarea != (e.adresa + 1) % 256
            t = f"{motiv}, deci " + (f"sare la {nume}" if sare else "merge mai departe")
        elif instr == "JMP":
            t = f"Sare la {nume}"
        elif instr == "CALL":
            t = f"Intra in subrutina {nume}"
        elif instr == "RET":
            t = "Gata, se intoarce inapoi in program"
        else:
            t = f"{instr}: {e.a}, {e.b}"
        texte.append(t)
    return texte


def concluzie(functie, s, i, prag):
    """O propozitie simpla despre functia aleasa. s = senzori, i = iesiri, prag = constante."""
    if functie == "FAN":
        t, sus, jos = s["temperatura"], prag["CALD"], prag["RACORIT"]
        stare = "pornit" if i.ventilator else "oprit"
        if t >= sus:
            return f"Sunt {t} °C, peste {sus - 1}. Ventilatorul e {stare}."
        if t < jos:
            return f"Sunt {t} °C, sub {jos}. Ventilatorul e {stare}."
        return f"Sunt {t} °C, intre {jos} si {sus - 1}. Ventilatorul ramane cum era: {stare}."

    if functie == "USA":
        lum, seara, zi = s["lumina"], prag["INTUNERIC"], prag["LUMINOS"]
        if i.stare == 0:
            if lum < seara and s["obstacol"]:
                return "E intuneric, dar ceva sta in usa. Usa ramane deschisa."
            return f"Usa e deschisa. Se inchide cand lumina scade sub {seara} (acum e {lum})."
        if i.stare == 1:
            return "Usa se inchide. Daca apare un obstacol, se redeschide."
        if i.stare == 2:
            if i.pozitie:
                return "Usa ar trebui sa fie inchisa, dar senzorul simte ca e ridicata!"
            return f"Usa e inchisa. Se deschide cand lumina trece de {zi - 1} (acum e {lum})."
        return "Usa se deschide. Cand ajunge sus, motorul se opreste."

    if functie == "HRANA":
        parti = []
        for nume, nivel, led in (("Mancare", s["mancare"], i.led_mancare),
                                 ("Apa", s["apa"], i.led_apa)):
            if nivel < prag["PUTIN"]:
                parti.append(f"{nume} {nivel}%: prea putin, LED {'aprins' if led else 'stins'}.")
            elif nivel < prag["DESTUL"]:
                parti.append(f"{nume} {nivel}%: la limita, LED-ul ramane {'aprins' if led else 'stins'}.")
            else:
                parti.append(f"{nume} {nivel}%: destul.")
        return "  ".join(parti)

    fortata = i.stare == 2 and i.pozitie > 0
    if i.alarma and fortata:
        return "Cineva forteaza usa! Usa rezista, iar alarma suna."
    if i.alarma:
        return "Alarma suna pana cand cineva apasa „Reseteaza alarma”."
    if fortata:
        return "Cineva forteaza usa, dar sistemul e dezarmat. Fara alarma."
    if s["armat"]:
        return "Sistemul e armat. Daca cineva forteaza usa inchisa, suna alarma."
    return "Sistemul e dezarmat. Alarma nu porneste."


def evenimente(vechi, nou, s):
    """Ce s-a schimbat intre doua momente: lista de (fel, text)."""
    ev = []
    if nou.ventilator != vechi.ventilator:
        ev.append(("bine", f"{s['temperatura']} °C → ventilatorul a "
                           + ("pornit" if nou.ventilator else "fost oprit")))
    for nume, camp, senzor in (("mancare", "led_mancare", "mancare"), ("apa", "led_apa", "apa")):
        if getattr(nou, camp) != getattr(vechi, camp):
            aprins = getattr(nou, camp)
            ev.append(("atentie" if aprins else "bine",
                       f"{nume.capitalize()} {s[senzor]}% → LED {'aprins' if aprins else 'stins'}"))
    if nou.stare != vechi.stare:
        text = {
            (0, 1): f"S-a intunecat (lumina {s['lumina']}) → usa se inchide",
            (1, 3): "Obstacol in usa → usa se redeschide",
            (1, 2): "Usa s-a inchis complet → motor oprit",
            (2, 3): f"S-a luminat (lumina {s['lumina']}) → usa se deschide",
            (3, 0): "Usa s-a deschis complet → motor oprit",
            (3, 1): "Usa e sus, dar e intuneric → se inchide",
        }.get((vechi.stare, nou.stare), f"Usa: {STARI[nou.stare % 4]}")
        ev.append(("bine", text))
    if nou.alarma != vechi.alarma:
        ev.append(("pericol", "Cineva forteaza usa → ALARMA") if nou.alarma
                  else ("bine", "Buton de resetare → alarma s-a oprit"))
    return ev
