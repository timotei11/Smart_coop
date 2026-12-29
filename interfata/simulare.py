"""Legatura cu procesorul simulat in Verilog (vezi live.v)."""
import subprocess
from collections import namedtuple

# O instructiune executata: adresa ei, operanzii a si b, apoi starea procesorului dupa ea
Executie = namedtuple("Executie", "adresa a b r0 r1 r2 r3 sp urmatoarea flaguri")
Iesiri = namedtuple("Iesiri", "motor ventilator alarma led_mancare led_apa pozitie stare")

SENZORI = ["temperatura", "lumina", "obstacol", "mancare", "apa",
           "armat", "reset_alarma", "forteaza"]


class Simulare:
    def __init__(self, comanda, director):
        self.proces = subprocess.Popen(comanda, cwd=director, text=True, bufsize=1,
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def _linie(self, inceput):
        while True:
            linie = self.proces.stdout.readline()
            if not linie:
                raise RuntimeError("Simularea Verilog s-a oprit.")
            if linie.startswith(inceput):
                return linie[len(inceput):].strip()

    def ruleaza(self, senzori, cate):
        """Executa 'cate' instructiuni. Intoarce (iesiri, lista de Executie)."""
        valori = [int(senzori[nume]) for nume in SENZORI] + [cate]
        self.proces.stdin.write(" ".join(map(str, valori)) + "\n")
        self.proces.stdin.flush()
        octeti = bytes.fromhex(self._linie("T "))
        urma = [Executie(*octeti[i:i + 10]) for i in range(0, len(octeti), 10)]
        return Iesiri(*map(int, self._linie("OUT ").split())), urma

    def opreste(self):
        try:
            self.proces.stdin.close()
            self.proces.wait(timeout=2)
        except (OSError, subprocess.TimeoutExpired):
            self.proces.kill()
