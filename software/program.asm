; ============================================================
;  Programul cotetului
;  Bucla principala apeleaza cele patru subrutine la infinit.
; ============================================================

; --- senzori ---
TEMPERATURA  = E0h
LUMINA       = E1h
POZITIE_USA  = E2h      ; bit 0 = complet inchisa, bit 1 = complet deschisa
OBSTACOL     = E3h
MANCARE      = E4h
APA          = E5h
ARMAT        = E6h
RESET_ALARMA = E7h

; --- iesiri ---
MOTOR        = F0h      ; 0 = oprit, 1 = deschide, 2 = inchide
VENTILATOR   = F1h
ALARMA       = F2h
LED_MANCARE  = F3h
LED_APA      = F4h

; --- variabile in RAM ---
STARE        = 00h      ; starea usii

; --- praguri (interfata le citeste de aici) ---
CALD         = 31       ; de la 31 in sus porneste ventilatorul
RACORIT      = 27       ; sub 27 se opreste
INTUNERIC    = 60       ; sub 60 usa se inchide
LUMINOS      = 121      ; de la 121 in sus usa se deschide
PUTIN        = 20       ; sub 20% se aprinde LED-ul
DESTUL       = 26       ; de la 26% in sus se stinge

; --- valorile posibile pentru STARE ---
DESCHISA     = 0
SE_INCHIDE   = 1
INCHISA      = 2
SE_DESCHIDE  = 3

; ------------------------------------------------------------
; Pornire: aflam starea usii de la senzori.
; Daca usa e la jumatate, o deschidem ca sa ajunga intr-o stare sigura.
; ------------------------------------------------------------
START:      LOAD  R0, [POZITIE_USA]
            CMP   R0, 1
            JZ    START_INCHISA
            CMP   R0, 2
            JZ    START_DESCHISA
            CALL  DESCHIDE
            JMP   BUCLA
START_INCHISA:
            LOAD  R1, INCHISA
            STORE R1, [STARE]
            JMP   BUCLA
START_DESCHISA:
            LOAD  R1, DESCHISA
            STORE R1, [STARE]

BUCLA:      CALL  FAN
            CALL  USA
            CALL  HRANA
            CALL  PAZA
            JMP   BUCLA

; ------------------------------------------------------------
; 4.1 Ventilatorul: porneste peste 30, se opreste sub 27
; ------------------------------------------------------------
FAN:        LOAD  R0, [TEMPERATURA]
            CMP   R0, CALD            ; T >= 31 ?
            JNC   FAN_ON
            CMP   R0, RACORIT            ; T < 27 ?
            JC    FAN_OFF
            RET                     ; intre 27 si 30: nicio schimbare
FAN_ON:     LOAD  R1, 1
            STORE R1, [VENTILATOR]
            RET
FAN_OFF:    LOAD  R1, 0
            STORE R1, [VENTILATOR]
            RET

; ------------------------------------------------------------
; 4.2 Usa: fiecare stare are propria bucata de cod
; ------------------------------------------------------------
USA:        LOAD  R0, [STARE]
            CMP   R0, DESCHISA
            JZ    USA_DESCHISA
            CMP   R0, SE_INCHIDE
            JZ    USA_SE_INCHIDE
            CMP   R0, INCHISA
            JZ    USA_INCHISA

; se deschide: cand a ajuns sus, oprim motorul
            LOAD  R0, [POZITIE_USA]
            AND   R0, 2
            JZ    USA_GATA
            LOAD  R1, 0
            STORE R1, [MOTOR]
            LOAD  R1, DESCHISA
            STORE R1, [STARE]
USA_GATA:   RET

; deschisa: inchidem daca e intuneric si nu e obstacol
USA_DESCHISA:
            LOAD  R0, [LUMINA]
            CMP   R0, INTUNERIC            ; lumina < 60 ?
            JNC   USA_GATA
            LOAD  R0, [OBSTACOL]
            CMP   R0, 0
            JNZ   USA_GATA
            CALL  INCHIDE
            RET

; se inchide: la obstacol redeschidem, la capat oprim motorul
USA_SE_INCHIDE:
            LOAD  R0, [OBSTACOL]
            CMP   R0, 0
            JNZ   DESCHIDE
            LOAD  R0, [POZITIE_USA]
            AND   R0, 1
            JZ    USA_GATA
            LOAD  R1, 0
            STORE R1, [MOTOR]
            LOAD  R1, INCHISA
            STORE R1, [STARE]
            RET

; inchisa: deschidem cand se lumineaza
USA_INCHISA:
            LOAD  R0, [LUMINA]
            CMP   R0, LUMINOS           ; lumina > 120 ?
            JC    USA_GATA
            ; continua cu DESCHIDE

; porneste motorul in sus (RET-ul de aici se intoarce la cine a apelat)
DESCHIDE:   LOAD  R1, 1
            STORE R1, [MOTOR]
            LOAD  R1, SE_DESCHIDE
            STORE R1, [STARE]
            RET

; porneste motorul in jos
INCHIDE:    LOAD  R1, 2
            STORE R1, [MOTOR]
            LOAD  R1, SE_INCHIDE
            STORE R1, [STARE]
            RET

; ------------------------------------------------------------
; 4.3 Mancare si apa: LED aprins sub 20, stins peste 25
; ------------------------------------------------------------
HRANA:      LOAD  R0, [MANCARE]
            CMP   R0, PUTIN
            JC    MANCARE_PUTINA
            CMP   R0, DESTUL
            JC    VERIFICA_APA      ; intre 20 si 25: nicio schimbare
            LOAD  R1, 0
            STORE R1, [LED_MANCARE]
            JMP   VERIFICA_APA
MANCARE_PUTINA:
            LOAD  R1, 1
            STORE R1, [LED_MANCARE]

VERIFICA_APA:
            LOAD  R0, [APA]
            CMP   R0, PUTIN
            JC    APA_PUTINA
            CMP   R0, DESTUL
            JC    HRANA_GATA
            LOAD  R1, 0
            STORE R1, [LED_APA]
            RET
APA_PUTINA: LOAD  R1, 1
            STORE R1, [LED_APA]
HRANA_GATA: RET

; ------------------------------------------------------------
; 4.4 Securitate: programul stie ca usa e INCHISA, dar senzorul
; spune ca nu mai e => cineva o forteaza. Alarma ramane pornita pana
; la resetare. Daca usa e inca fortata, alarma porneste din nou.
; ------------------------------------------------------------
PAZA:       LOAD  R0, [RESET_ALARMA]
            CMP   R0, 0
            JZ    PAZA_VERIFICA
            LOAD  R1, 0
            STORE R1, [ALARMA]
            RET

PAZA_VERIFICA:
            LOAD  R0, [ARMAT]
            CMP   R0, 0
            JZ    PAZA_GATA         ; dezarmat: nu verificam
            LOAD  R0, [STARE]
            CMP   R0, INCHISA
            JNZ   PAZA_GATA         ; usa nu e inchisa de program
            LOAD  R0, [POZITIE_USA]
            AND   R0, 1
            JNZ   PAZA_GATA         ; senzorul confirma: e inchisa
            LOAD  R1, 1
            STORE R1, [ALARMA]
PAZA_GATA:  RET
