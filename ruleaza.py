"""Porneste orice parte a proiectului.

  python ruleaza.py              interfata cu cotetul
  python ruleaza.py test         toate testele
  python ruleaza.py test --vcd   la fel, plus sistem.vcd pentru GTKWave
  python ruleaza.py asambleaza   doar program.asm -> program.hex
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

RADACINA = Path(__file__).resolve().parent
sys.path.insert(0, str(RADACINA / "software"))
sys.path.insert(0, str(RADACINA / "interfata"))
from asamblor import EroareAsamblare, asambleaza_fisier  # noqa: E402

HARDWARE = ["alu", "registre", "control", "cpu", "memorie", "io", "cotet", "sistem"]
PROGRAM = "software/program.hex"


def unealta(nume):
    """Gaseste iverilog / vvp si intoarce inceputul comenzii (o lista).

    Cauta in PATH, apoi in C:\\iverilog\\bin, apoi in WSL (Ubuntu din Windows).
    """
    cale = shutil.which(nume) or shutil.which(nume, path=r"C:\iverilog\bin")
    if cale:
        return [cale]
    wsl = shutil.which("wsl")
    if wsl and subprocess.run([wsl, "-e", "which", nume], stdin=subprocess.DEVNULL,
                              capture_output=True).returncode == 0:
        return [wsl, "-e", nume]
    sys.exit(f"Nu gasesc '{nume}'. Instaleaza Icarus Verilog (vezi README.md).")


def asambleaza():
    try:
        n = asambleaza_fisier(RADACINA / "software" / "program.asm")
    except EroareAsamblare as e:
        sys.exit(f"Eroare in program.asm, {e}")
    print(f"program.asm: {n} instructiuni din 256")


def compileaza(fisier, modul):
    """Compileaza un modul de test impreuna cu hardware-ul. Intoarce comanda de rulare."""
    (RADACINA / "build").mkdir(exist_ok=True)
    iesire = f"build/{modul}.vvp"
    surse = [f"hardware/{h}.v" for h in HARDWARE]
    r = subprocess.run([*unealta("iverilog"), "-g2005", "-Wall", "-Wno-timescale", "-s", modul,
                        "-o", iesire, *surse, fisier], cwd=RADACINA)
    if r.returncode:
        sys.exit("Compilarea a esuat.")
    return [*unealta("vvp"), "-n", iesire, f"+PROG={PROGRAM}"]


def teste(vcd=False):
    ok = True
    print("\n=== Asamblor ===", flush=True)
    ok &= subprocess.run([sys.executable, "teste/test_asamblor.py"], cwd=RADACINA).returncode == 0
    for modul, titlu in [("tb_alu", "ALU"), ("tb_instructiuni", "Instructiuni"),
                         ("tb_sistem", "Sistem complet")]:
        print(f"\n=== {titlu} ===")
        comanda = compileaza(f"teste/{modul}.v", modul)
        if vcd and modul == "tb_sistem":
            comanda.append("+VCD")
        r = subprocess.run(comanda, cwd=RADACINA, capture_output=True, text=True)
        print(r.stdout, r.stderr, sep="", end="")
        ok &= "TOTAL erori: 0" in r.stdout and "FAIL" not in r.stdout
    print("\n" + ("TOATE TESTELE AU TRECUT" if ok else "EXISTA TESTE PICATE"))
    return ok


def interfata():
    from interfata import porneste
    porneste(compileaza("interfata/live.v", "live"), RADACINA)


if __name__ == "__main__":
    os.chdir(RADACINA)
    comanda = sys.argv[1] if len(sys.argv) > 1 else "interfata"
    if comanda not in ("interfata", "test", "asambleaza"):
        sys.exit(__doc__)
    asambleaza()
    if comanda == "test":
        sys.exit(0 if teste("--vcd" in sys.argv) else 1)
    if comanda == "interfata":
        interfata()
