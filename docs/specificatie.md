# Specificația procesorului

## 1. Pe scurt

- Date pe 8 biți, instrucțiuni pe 16 biți
- 4 registre: R0-R3
- Memorie de program (256 de instrucțiuni), separată de memoria de date
- PC pornește de la 00h, SP de la DFh
- Fiecare instrucțiune durează 2 cicluri de ceas: CITIRE, apoi EXECUȚIE

## 2. Formatul instrucțiunii

```
 15    12 11   10 9    8 7              0
┌────────┬───────┬──────┬────────────────┐
│ opcode │  mod  │  Rd  │    valoare     │
└────────┴───────┴──────┴────────────────┘
```

| Mod | Operandul este | Exemplu | Cod |
|---|---|---|---|
| 00 | constanta din `valoare` | `CMP R0, 31` | 601F |
| 01 | conținutul adresei din `valoare` | `LOAD R0, [E0h]` | 04E0 |
| 10 | registrul Rs, din ultimii 2 biți | `LOAD R2, R3` | 0A03 |
| 11 | nefolosit | | |

## 3. Instrucțiunile

`op` = constantă, `[adresă]` sau registru.

| Opcode | Instrucțiune | Ce face | Flag-uri |
|---|---|---|---|
| 0 | `LOAD Rd, op` | Rd = op | - |
| 1 | `STORE Rd, [adr]` | memorie[adr] = Rd | - |
| 2 | `ADD Rd, op` | Rd = Rd + op | Z, C = transport |
| 3 | `SUB Rd, op` | Rd = Rd - op | Z, C = împrumut |
| 4 | `AND Rd, op` | Rd = Rd AND op | Z, C = 0 |
| 5 | `OR Rd, op` | Rd = Rd OR op | Z, C = 0 |
| 6 | `CMP Rd, op` | calculează Rd - op, fără să îl păstreze | Z, C = împrumut |
| 7 | `JMP et` | PC = et | - |
| 8 | `JZ et` | salt dacă Z = 1 | - |
| 9 | `JNZ et` | salt dacă Z = 0 | - |
| A | `JC et` | salt dacă C = 1 | - |
| B | `JNC et` | salt dacă C = 0 | - |
| C | `PUSH Rd` | memorie[SP] = Rd, apoi SP = SP - 1 | - |
| D | `POP Rd` | SP = SP + 1, apoi Rd = memorie[SP] | - |
| E | `CALL et` | pune PC pe stivă, apoi PC = et | - |
| F | `RET` | scoate PC de pe stivă | - |

După `CMP a, b`:

| Relație | Z | C | Salt care se execută |
|---|---|---|---|
| a = b | 1 | 0 | JZ, JNC |
| a < b | 0 | 1 | JNZ, JC |
| a > b | 0 | 0 | JNZ, JNC |

## 4. Harta de adrese

| Adresă | Tip | Semnificație |
|---|---|---|
| 00h | RAM | Starea ușii: 0 = deschisă, 1 = se închide, 2 = închisă, 3 = se deschide |
| 01h-DFh | RAM | Liber; stiva crește de la DFh în jos |
| E0h | Senzor | Temperatura (°C) |
| E1h | Senzor | Lumina (0-255) |
| E2h | Senzor | Poziția ușii: bit 0 = complet închisă, bit 1 = complet deschisă |
| E3h | Senzor | Obstacol (1 = da) |
| E4h | Senzor | Mâncare (%) |
| E5h | Senzor | Apă (%) |
| E6h | Senzor | Sistem armat (1 = da) |
| E7h | Senzor | Buton de resetare a alarmei (1 = apăsat) |
| F0h | Ieșire | Motorul ușii: 0 = oprit, 1 = deschide, 2 = închide |
| F1h | Ieșire | Ventilator |
| F2h | Ieșire | Alarmă |
| F3h | Ieșire | LED mâncare |
| F4h | Ieșire | LED apă |

Valorile sunt fără semn, deci temperaturile negative nu pot fi reprezentate.

## 5. Stările ușii

```
              întuneric (< 60) și fără obstacol
   ┌──────────┐ ─────────────────────────► ┌────────────┐
   │ DESCHISĂ │                            │ SE ÎNCHIDE │
   └──────────┘                            └────────────┘
        ▲                      obstacol      │        │
        │ complet deschisă  ┌────────────────┘        │ complet închisă
        │                   ▼                         ▼
   ┌─────────────┐      lumină (> 120)          ┌─────────┐
   │ SE DESCHIDE │ ◄─────────────────────────── │ ÎNCHISĂ │
   └─────────────┘                              └─────────┘
```

Ușa închisă rezistă dacă o forțează cineva: se ridică doar puțin (8%) și cade la loc când
nu mai trage nimeni. Alarma pornește când starea este ÎNCHISĂ, senzorul spune că ușa nu mai
e complet închisă și sistemul este armat. Rămâne pornită până la resetare, chiar dacă
sistemul este dezarmat între timp. Dacă ușa e încă forțată la resetare, alarma pornește din nou.

## 6. Limbajul de asamblare

```
; comentariu
PRAG = 31              ; constantă
ETICHETA: LOAD R0, 10  ; zecimal
          LOAD R0, 1Fh ; hexazecimal (sau 0x1F)
          JMP ETICHETA
```

Atenție: `LOAD R0, STARE` încarcă adresa însăși; `LOAD R0, [STARE]` încarcă ce se
află la acea adresă.

## 7. Diferențe față de documentația din Etapa 1

| Secțiune | Ce s-a adăugat sau s-a schimbat |
|---|---|
| 3 | Adresele E2h, E6h, E7h, F3h, F4h și valorile motorului |
| 3 | Programul și RAM-ul sunt memorii separate (în figură apar împreună) |
| 4.2 | Motorul se oprește și când ușa a ajuns complet deschisă |
| 4.4 | Alarma pornește doar când ușa e forțată, nu și când un obstacol o ține deschisă |
| 4.4 | Ușa forțată rămâne practic închisă; senzorul simte mișcarea și pornește alarma |
| 5 | Formatul pe biți, opcode-urile și regulile pentru flag-uri |
