"""Asamblor pentru procesorul pe 8 biti.

Transforma un fisier .asm in:
  .hex - codurile citite de procesor (256 de linii, cate una pe instructiune)
  .lst - aceleasi coduri langa codul sursa, util la depanare

Folosire: python software/asamblor.py software/program.asm
"""
import re
import sys
from pathlib import Path

OPCODE = {
    "LOAD": 0x0, "STORE": 0x1, "ADD": 0x2, "SUB": 0x3,
    "AND": 0x4, "OR": 0x5, "CMP": 0x6, "JMP": 0x7,
    "JZ": 0x8, "JNZ": 0x9, "JC": 0xA, "JNC": 0xB,
    "PUSH": 0xC, "POP": 0xD, "CALL": 0xE, "RET": 0xF,
}
CU_DOI_OPERANZI = {"LOAD", "STORE", "ADD", "SUB", "AND", "OR", "CMP"}
SALTURI = {"JMP", "JZ", "JNZ", "JC", "JNC", "CALL"}
CU_REGISTRU = {"PUSH", "POP"}

MOD_CONSTANTA, MOD_ADRESA, MOD_REGISTRU = 0, 1, 2
DIMENSIUNE = 256

NUME = r"[A-Za-z_][A-Za-z0-9_]*"


class EroareAsamblare(Exception):
    pass


def numar(text):
    """Intoarce valoarea unui numar (31, 1Fh, 0x1F) sau None daca nu e numar."""
    if re.fullmatch(r"\d+", text):
        return int(text)
    if re.fullmatch(r"[0-9A-Fa-f]+[hH]", text):
        return int(text[:-1], 16)
    if re.fullmatch(r"0[xX][0-9A-Fa-f]+", text):
        return int(text, 16)
    return None


def registru(text):
    m = re.fullmatch(r"[Rr]([0-3])", text)
    return int(m.group(1)) if m else None


def adauga_simbol(simboluri, nume, valoare):
    nume = nume.upper()
    if nume in OPCODE or registru(nume) is not None or numar(nume) is not None:
        raise EroareAsamblare(f"numele '{nume}' este rezervat")
    if nume in simboluri:
        raise EroareAsamblare(f"numele '{nume}' este definit de doua ori")
    simboluri[nume] = valoare


def valoare(text, simboluri):
    """Un numar sau un nume (eticheta / constanta), intre 0 si 255."""
    v = numar(text)
    if v is None:
        if text.upper() not in simboluri:
            raise EroareAsamblare(f"nu cunosc '{text}'")
        v = simboluri[text.upper()]
    if not 0 <= v <= 255:
        raise EroareAsamblare(f"valoarea {text} nu incape pe 8 biti (0-255)")
    return v


def codifica(instr, operanzi, simboluri):
    """O instructiune -> un numar pe 16 biti."""
    asteptati = 2 if instr in CU_DOI_OPERANZI else 0 if instr == "RET" else 1
    if len(operanzi) != asteptati:
        raise EroareAsamblare(
            f"{instr} are nevoie de {asteptati} operanzi, a primit {len(operanzi)}")

    mod = rd = val = 0
    if instr in CU_DOI_OPERANZI or instr in CU_REGISTRU:
        rd = registru(operanzi[0])
        if rd is None:
            raise EroareAsamblare(f"primul operand trebuie sa fie R0-R3, nu '{operanzi[0]}'")

    if instr in CU_DOI_OPERANZI:
        op = operanzi[1]
        m = re.fullmatch(r"\[\s*([^\[\]]+?)\s*\]", op)
        if m:
            if registru(m.group(1)) is not None:
                raise EroareAsamblare("adresarea prin registru, [R0], nu exista")
            mod, val = MOD_ADRESA, valoare(m.group(1), simboluri)
        elif instr == "STORE":
            raise EroareAsamblare("STORE are nevoie de o adresa intre paranteze: STORE R0, [F1h]")
        elif registru(op) is not None:
            mod, val = MOD_REGISTRU, registru(op)
        else:
            mod, val = MOD_CONSTANTA, valoare(op, simboluri)
    elif instr in SALTURI:
        val = valoare(operanzi[0], simboluri)

    return OPCODE[instr] << 12 | mod << 10 | rd << 8 | val


def prima_trecere(sursa):
    """Afla adresa fiecarei instructiuni si etichete.

    Intoarce (instructiuni, simboluri, etichete). O folosesc asamblorul si interfata.
    """
    simboluri, etichete = {}, {}
    instructiuni = []   # (adresa, nr_linie, instr, operanzi, text)
    linii = sursa.splitlines()

    for nr, linie in enumerate(linii, 1):
        text = linie.split(";")[0].strip()
        try:
            m = re.fullmatch(rf"({NUME})\s*=\s*(\S+)", text)
            if m:
                adauga_simbol(simboluri, m.group(1), valoare(m.group(2), simboluri))
                continue
            m = re.match(rf"({NUME})\s*:\s*", text)
            if m:
                adauga_simbol(simboluri, m.group(1), len(instructiuni))
                etichete[m.group(1).upper()] = len(instructiuni)
                text = text[m.end():]
            if not text:
                continue
            parti = text.split(None, 1)
            instr = parti[0].upper()
            if instr not in OPCODE:
                raise EroareAsamblare(f"instructiune necunoscuta '{parti[0]}'")
            operanzi = [o.strip() for o in parti[1].split(",")] if len(parti) > 1 else []
            if len(instructiuni) == DIMENSIUNE:
                raise EroareAsamblare(f"programul are peste {DIMENSIUNE} de instructiuni")
            instructiuni.append((len(instructiuni), nr, instr, operanzi, linie.strip()))
        except EroareAsamblare as e:
            raise EroareAsamblare(f"linia {nr}: {e}") from None

    return instructiuni, simboluri, etichete


def asambleaza(sursa):
    """Intoarce (coduri, listing). Arunca EroareAsamblare cu numarul liniei."""
    instructiuni, simboluri, _ = prima_trecere(sursa)
    coduri, listing = [], []
    for adresa, nr, instr, operanzi, text in instructiuni:
        try:
            cod = codifica(instr, operanzi, simboluri)
        except EroareAsamblare as e:
            raise EroareAsamblare(f"linia {nr}: {e}") from None
        coduri.append(cod)
        listing.append(f"{adresa:02X}  {cod:04X}  {text}")
    return coduri, listing


def asambleaza_fisier(cale):
    cale = Path(cale)
    coduri, listing = asambleaza(cale.read_text(encoding="utf-8"))
    complet = coduri + [0] * (DIMENSIUNE - len(coduri))
    cale.with_suffix(".hex").write_text(
        "\n".join(f"{c:04X}" for c in complet) + "\n", encoding="ascii")
    cale.with_suffix(".lst").write_text("\n".join(listing) + "\n", encoding="utf-8")
    return len(coduri)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Folosire: python asamblor.py fisier.asm")
    try:
        n = asambleaza_fisier(sys.argv[1])
    except (EroareAsamblare, OSError) as e:
        sys.exit(f"Eroare: {e}")
    print(f"OK: {n} instructiuni din {DIMENSIUNE}")
