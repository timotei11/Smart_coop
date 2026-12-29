"""Teste pentru asamblor. Rulare: python teste/test_asamblor.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "software"))
from asamblor import EroareAsamblare, asambleaza  # noqa: E402


class TestAsamblor(unittest.TestCase):
    def cod(self, linie):
        return asambleaza(linie)[0][0]

    def test_codificare(self):
        cazuri = {
            "LOAD R0, [E0h]": 0x04E0, "LOAD R1, 1": 0x0101, "LOAD R2, R3": 0x0A03,
            "STORE R1, [F1h]": 0x15F1, "ADD R0, 0x10": 0x2010, "SUB R3, R1": 0x3B01,
            "AND R0, 2": 0x4002, "OR R1, [5]": 0x5505, "CMP R0, 31": 0x601F,
            "JMP 40h": 0x7040, "JZ 1": 0x8001, "JNZ 1": 0x9001, "JC 1": 0xA001,
            "JNC 1": 0xB001, "PUSH R2": 0xC200, "POP R3": 0xD300,
            "CALL 9": 0xE009, "RET": 0xF000, "  load r0 , 7 ; comentariu": 0x0007,
        }
        for linie, asteptat in cazuri.items():
            with self.subTest(linie):
                self.assertEqual(self.cod(linie), asteptat)

    def test_etichete(self):
        coduri, _ = asambleaza("X = 5\nA: LOAD R0, X\nJMP B\nB:\nJMP a")
        self.assertEqual(coduri, [0x0005, 0x7002, 0x7000])

    def test_erori(self):
        for linie in ["MOV R0, 1", "LOAD R4, 1", "LOAD R0", "LOAD R0, 256", "JMP NICAIERI",
                      "STORE R0, 5", "STORE R0, R1", "LOAD R0, [R1]", "RET 1",
                      "A: RET\nA: RET", "R1 = 5", "ADD: RET", "RET\n" * 257]:
            with self.subTest(linie[:20]):
                with self.assertRaisesRegex(EroareAsamblare, r"linia \d+"):
                    asambleaza(linie)


if __name__ == "__main__":
    unittest.main()
