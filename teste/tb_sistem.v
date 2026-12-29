// Ruleaza programul real (program.hex) si modifica senzorii,
// ca in tabelul din sectiunea 6 a documentatiei, plus cazuri suplimentare.
`timescale 1ns/1ps
module tb_sistem;
    reg        clk = 0, reset = 1;
    reg  [7:0] temperatura = 25, lumina = 200, mancare = 80, apa = 80;
    reg        obstacol = 0, armat = 0, reset_alarma = 0, forteaza = 0;
    wire [1:0] motor;
    wire       ventilator, alarma, led_mancare, led_apa;
    wire [7:0] pozitie;
    integer    erori = 0, i;

    localparam PAS = 40;
    localparam BUCLA = 400;             // cicluri: sigur peste o trecere prin bucla
    localparam DRUM  = 100 * PAS + BUCLA;  // drumul complet al usii

    sistem #(.PAS(PAS)) dut (
        .clk(clk), .reset(reset), .temperatura(temperatura), .lumina(lumina),
        .obstacol(obstacol), .mancare(mancare), .apa(apa), .armat(armat),
        .reset_alarma(reset_alarma), .forteaza(forteaza), .motor(motor),
        .ventilator(ventilator), .alarma(alarma), .led_mancare(led_mancare),
        .led_apa(led_apa), .pozitie(pozitie)
    );

    always #5 clk = ~clk;

    task asteapta(input integer cicluri);
        begin repeat (cicluri) @(negedge clk); end
    endtask

    task verifica(input [8*60-1:0] nume, input conditie);
        if (conditie === 1'b1)
            $display("PASS  %0s", nume);
        else begin
            erori = erori + 1;
            $display("FAIL  %0s  (motor=%0d pozitie=%0d ventilator=%b alarma=%b led=%b%b)",
                     nume, motor, pozitie, ventilator, alarma, led_mancare, led_apa);
        end
    endtask

    task temp(input [7:0] t, input asteptat, input [8*60-1:0] nume);
        begin temperatura = t; asteapta(BUCLA); verifica(nume, ventilator == asteptat); end
    endtask

    task hrana(input [7:0] m, input [7:0] a, input lm, input la, input [8*60-1:0] nume);
        begin
            mancare = m; apa = a; asteapta(BUCLA);
            verifica(nume, led_mancare == lm && led_apa == la);
        end
    endtask

    task apasa_reset;
        begin reset_alarma = 1; asteapta(BUCLA); reset_alarma = 0; asteapta(BUCLA); end
    endtask

    initial begin
        if ($test$plusargs("VCD")) begin
            $dumpfile("sistem.vcd");
            $dumpvars(0, tb_sistem);
        end
        asteapta(3);
        reset = 0;
        asteapta(BUCLA);
        verifica("Pornire ziua: usa deschisa, totul oprit",
                 pozitie == 100 && motor == 0 && !ventilator && !alarma && !led_mancare && !led_apa);

        // 4.1 ventilator
        temp(25, 0, "25 C: ventilator oprit");
        temp(29, 0, "29 C in urcare: ramane oprit");
        temp(30, 0, "30 C: inca oprit");
        temp(31, 1, "31 C: porneste");
        temp(32, 1, "32 C: pornit");
        temp(29, 1, "29 C in coborare: ramane pornit");
        temp(27, 1, "27 C: ramane pornit");
        temp(26, 0, "26 C: se opreste");

        // 4.3 mancare si apa
        hrana(18, 80, 1, 0, "Mancare 18%: LED mancare");
        hrana(22, 80, 1, 0, "Mancare 22% in urcare: LED ramane aprins");
        hrana(25, 80, 1, 0, "Mancare 25%: LED inca aprins");
        hrana(26, 80, 0, 0, "Mancare 26%: LED stins");
        hrana(20, 80, 0, 0, "Mancare 20% in coborare: LED stins");
        hrana(80, 19, 0, 1, "Apa 19%: LED apa");
        hrana(10, 10, 1, 1, "Ambele 10%: ambele LED-uri");
        hrana(80, 80, 0, 0, "Dupa reumplere: LED-uri stinse");

        // 4.2 usa
        armat = 1;
        lumina = 60; asteapta(BUCLA);
        verifica("Lumina 60: usa ramane deschisa", motor == 0 && pozitie == 100);
        obstacol = 1; lumina = 30; asteapta(BUCLA);
        verifica("Seara, obstacol: usa nu se inchide", motor == 0 && pozitie == 100);
        verifica("Usa tinuta deschisa de obstacol: fara alarma", !alarma);
        obstacol = 0; asteapta(BUCLA);
        verifica("Obstacol disparut: incepe inchiderea", motor == 2);
        asteapta(DRUM / 2);
        verifica("Usa e pe drum", pozitie > 10 && pozitie < 90 && !alarma);
        obstacol = 1; asteapta(BUCLA);
        verifica("Obstacol in timpul inchiderii: se redeschide", motor == 1);
        asteapta(DRUM);
        verifica("Redeschisa complet, motor oprit", motor == 0 && pozitie == 100);
        obstacol = 0; asteapta(DRUM + BUCLA);
        verifica("Inchisa complet, motor oprit", motor == 0 && pozitie == 0);
        verifica("Inchidere normala, armat: fara alarma", !alarma);
        lumina = 120; asteapta(BUCLA);
        verifica("Lumina 120: usa ramane inchisa", motor == 0 && pozitie == 0);
        lumina = 121; asteapta(BUCLA);
        verifica("Lumina 121: incepe deschiderea", motor == 1);
        asteapta(DRUM);
        verifica("Dimineata: deschisa complet, motor oprit, fara alarma",
                 motor == 0 && pozitie == 100 && !alarma);

        // 4.4 securitate
        lumina = 20; asteapta(DRUM + BUCLA);
        verifica("Noapte: usa inchisa", pozitie == 0 && motor == 0);
        forteaza = 1; asteapta(2 * BUCLA);
        verifica("Usa fortata noaptea, armat: alarma", alarma);
        verifica("Usa fortata rezista: abia se ridica", pozitie > 0 && pozitie <= 8);
        apasa_reset;
        verifica("Resetare cat usa e inca fortata: alarma porneste iar", alarma);
        forteaza = 0; armat = 0; asteapta(2 * BUCLA);
        verifica("Nu mai e fortata: usa cade la loc", pozitie == 0 && motor == 0);
        verifica("Alarma ramane pornita si dupa dezarmare", alarma);
        armat = 1; apasa_reset;
        verifica("Resetare: alarma oprita, usa inchisa", !alarma && pozitie == 0);
        armat = 0; forteaza = 1; asteapta(2 * BUCLA);
        verifica("Usa fortata, dezarmat: fara alarma", !alarma);
        armat = 1; asteapta(BUCLA);
        verifica("Armat cat usa e fortata: alarma", alarma);
        forteaza = 0; asteapta(BUCLA); apasa_reset;
        verifica("Resetare finala: totul in regula", !alarma && pozitie == 0 && motor == 0);
        lumina = 200; asteapta(DRUM + BUCLA);
        forteaza = 1; asteapta(BUCLA);
        verifica("Tras de usa ziua, cand e deschisa: nimic", !alarma && pozitie == 100);
        lumina = 20; asteapta(DRUM / 2);
        verifica("Fortata in timpul inchiderii: motorul continua", motor == 2 && !alarma);
        asteapta(DRUM);
        verifica("... iar dupa inchidere porneste alarma", alarma && pozitie <= 8);
        forteaza = 0; asteapta(BUCLA); apasa_reset;

        // pornire cu usa inchisa / la jumatate
        reset = 1; asteapta(2);
        reset = 0; dut.u_cotet.pozitie = 0; asteapta(BUCLA);
        verifica("Pornire noaptea cu usa inchisa: ramane inchisa", pozitie == 0 && motor == 0 && !alarma);
        reset = 1; asteapta(2);
        reset = 0; dut.u_cotet.pozitie = 50; asteapta(BUCLA);
        verifica("Pornire cu usa la jumatate: se deschide", motor == 1);
        asteapta(2 * DRUM);
        verifica("... apoi se inchide, fiind noapte", pozitie == 0 && motor == 0 && !alarma);

        verifica("Stiva este curata dupa toate testele", dut.u_cpu.sp >= 8'hDC);

        $display("TOTAL erori: %0d", erori);
        $finish;
    end
endmodule
