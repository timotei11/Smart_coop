# Coteț inteligent pentru găini

Un procesor pe 8 biți scris în Verilog, care rulează un program ce controlează un
coteț simulat: ușă, ventilator, mâncare/apă și alarmă.

Proiectarea și testarea calculatoarelor - Buda Timotei-Natanael, Bode Casian-Teodor

## Instalare

1. **Python 3.8+**, cu tkinter (pe Windows este inclus; pe Ubuntu: `sudo apt install python3-tk`)
2. **Icarus Verilog**
   - Windows cu WSL: în Ubuntu, `sudo apt install iverilog`; `ruleaza.py` îl găsește singur, și din PowerShell
   - Ubuntu: `sudo apt install iverilog`
   - macOS: `brew install icarus-verilog`
3. Opțional, **GTKWave**, pentru a vedea semnalele

## Rulare

Din folderul proiectului:

| Comandă | Ce face |
|---|---|
| `python ruleaza.py` | Deschide interfața |
| `python ruleaza.py test` | Rulează toate testele |
| `python ruleaza.py test --vcd` | La fel, plus `sistem.vcd` (se deschide cu `gtkwave sistem.vcd`) |
| `python ruleaza.py asambleaza` | Transformă doar `program.asm` în `program.hex` |

Pe Linux și macOS, folosește `python3`; pe Windows, `py`. `program.asm` este asamblat automat la fiecare rulare.

## Structura

```
hardware/    alu.v        operații aritmetice și logice
             registre.v   R0-R3
             control.v    semnalele de control pentru fiecare opcode
             cpu.v        procesorul: PC, SP, IR, flag-uri + modulele de mai sus
             memorie.v    memoria de program și RAM
             io.v         senzorii și ieșirile, ca adrese de memorie
             cotet.v      modelul fizic al ușii (nu face parte din procesor)
             sistem.v     leagă totul
software/    program.asm  programul cotețului
             asamblor.py  .asm -> .hex și .lst
teste/       tb_alu.v, tb_instructiuni.v, tb_sistem.v, test_asamblor.py
interfata/   interfata.py    fereastra
             scena.py        desenul cotețului
             toate.py        fereastra „Vezi tot programul”
             explicatii.py   traduce instrucțiunile în română
             desen.py        funcții de desen
             simulare.py     trimite senzorii, primește ce a executat procesorul
             live.v          capătul din Verilog al legăturii
docs/        specificatie.md  instrucțiuni, adrese, diferențe față de Etapa 1
```

## Cum circulă datele

```
interfata.py ──senzori──► live.v ──► sistem.v (procesorul rulează program.hex)
             ◄──ieșiri───
```

Interfața nu ia nicio decizie. Liniile de cod colorate sunt cele executate cu adevărat de
procesorul din Verilog. Pragurile stau în `program.asm`: schimbă `CALD = 31` în `CALD = 36`,
repornește, iar cotețul și textele din interfață se schimbă împreună.

## Cum se citește interfața

| Coloană | Ce arată |
|---|---|
| 1. Senzorii | Ce „simte” cotețul. Îi schimbi tu. |
| 2. Procesorul | Programul în asamblare, cu explicația fiecărei linii. Galben = executat, gri = sărit |
| 3. Cotețul | Ce a comandat procesorul, plus un jurnal cu ce s-a întâmplat |

Apasă pe `Ventilator`, `Usa`, `Mancare si apa` sau `Securitate` ca să vezi codul acelei funcții.

| Viteză | Ce face |
|---|---|
| Normal | Cotețul merge în timp real, iar codul arată ultima trecere prin program |
| Incetinit | Câte o instrucțiune pe secundă, aproximativ |
| Pas cu pas | O instrucțiune la fiecare apăsare pe Space; se văd și registrele |

La `Incetinit` și `Pas cu pas` ușa pare că stă pe loc: și timpul cotețului este încetinit.

## Pentru prezentare

1. Apasă `Demonstratie`: rulează singură toate situațiile, cu explicații (puțin peste un minut).
   Sus ai `Pauza` (sau Space) și trei viteze: `Normal`, `Lent`, `Foarte lent`.
2. Apoi mută temperatura între 25, 29 și 33 și arată cum se schimbă drumul prin cod.
3. Apasă `Pas cu pas` și arată cum citește, compară și sare procesorul.
4. Apasă `Vezi tot programul`: apar toate instrucțiunile, cu codul mașină, iar în al doilea
   buton lista celor 16 tipuri de instrucțiuni.
