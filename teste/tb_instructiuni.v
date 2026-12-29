// Testeaza fiecare instructiune separat.
// Codurile sunt scrise direct in memoria de program, fara asamblor.
`timescale 1ns/1ps
module tb_instructiuni;
    localparam LOAD = 4'h0, STORE = 4'h1, ADD  = 4'h2, SUB = 4'h3,
               AND  = 4'h4, OR    = 4'h5, CMP  = 4'h6, JMP = 4'h7,
               JZ   = 4'h8, JNZ   = 4'h9, JC   = 4'hA, JNC = 4'hB,
               PUSH = 4'hC, POP   = 4'hD, CALL = 4'hE, RET = 4'hF;
    localparam K = 2'd0, M = 2'd1, R = 2'd2;   // constanta, memorie, registru

    reg clk = 0, reset = 1;
    integer erori = 0, n, i;

    sistem dut (
        .clk(clk), .reset(reset),
        .temperatura(8'd25), .lumina(8'd200), .obstacol(1'b0),
        .mancare(8'd80), .apa(8'd80), .armat(1'b0),
        .reset_alarma(1'b0), .forteaza(1'b0)
    );

    always #5 clk = ~clk;

    // incepe un program nou, cu procesorul in reset
    task program_nou;
        begin
            reset = 1;
            for (i = 0; i < 256; i = i + 1) dut.u_prog.mem[i] = 16'd0;
            for (i = 0; i < 224; i = i + 1) dut.u_ram.mem[i] = 8'd0;
            n = 0;
        end
    endtask

    task pune(input [3:0] op, input [1:0] mod, input [1:0] rd, input [7:0] val);
        begin
            dut.u_prog.mem[n] = {op, mod, rd, val};
            n = n + 1;
        end
    endtask

    // executa exact cate instructiuni cerem (2 cicluri fiecare)
    task ruleaza(input integer cate);
        begin
            @(negedge clk); @(negedge clk);
            reset = 0;
            repeat (2 * cate) @(posedge clk);
            #1;
        end
    endtask

    task verifica(input [8*40-1:0] nume, input [7:0] obtinut, input [7:0] asteptat);
        if (obtinut === asteptat)
            $display("PASS  %0s", nume);
        else begin
            erori = erori + 1;
            $display("FAIL  %0s: obtinut %0d, asteptat %0d", nume, obtinut, asteptat);
        end
    endtask

    // un salt conditionat, verificat dupa CMP a, b
    task test_salt(input [8*40-1:0] nume, input [3:0] op, input [7:0] a, input [7:0] b, input sare);
        begin
            program_nou;
            pune(LOAD, K, 0, a); pune(CMP, K, 0, b); pune(op, K, 0, 8'h40);
            ruleaza(3);
            verifica(nume, dut.u_cpu.pc, sare ? 8'h40 : 8'h03);
        end
    endtask

    `define REG(x) dut.u_cpu.u_registre.r[x]
    `define FLAGURI {6'd0, dut.u_cpu.z, dut.u_cpu.c}

    initial begin
        // --- memorie ---
        program_nou;
        pune(LOAD, K, 0, 77); pune(LOAD, R, 1, 0);
        pune(STORE, M, 1, 8'h10); pune(LOAD, M, 2, 8'h10); pune(LOAD, M, 3, 8'hE0);
        ruleaza(5);
        verifica("LOAD constanta", `REG(0), 77);
        verifica("LOAD din registru", `REG(1), 77);
        verifica("STORE in RAM", dut.u_ram.mem[16], 77);
        verifica("LOAD din RAM", `REG(2), 77);
        verifica("LOAD de la senzor (E0h)", `REG(3), 25);

        program_nou;
        pune(LOAD, K, 2, 1); pune(STORE, M, 2, 8'hF1); pune(LOAD, M, 3, 8'hF1);
        ruleaza(3);
        verifica("STORE la iesire (F1h)", dut.ventilator, 1);
        verifica("LOAD de la iesire (F1h)", `REG(3), 1);

        // --- aritmetice / logice, cu cele trei tipuri de operand ---
        program_nou;
        pune(LOAD, K, 0, 200); pune(ADD, K, 0, 100);
        ruleaza(2);
        verifica("ADD cu depasire", `REG(0), 44);
        verifica("ADD: Z=0 C=1", `FLAGURI, 1);

        program_nou;
        pune(LOAD, K, 0, 5); pune(LOAD, K, 1, 7); pune(ADD, R, 0, 1);
        ruleaza(3);
        verifica("ADD registru", `REG(0), 12);

        program_nou;
        pune(LOAD, K, 0, 9); pune(STORE, M, 0, 8'h20); pune(LOAD, K, 3, 30); pune(SUB, M, 3, 8'h20);
        ruleaza(4);
        verifica("SUB din memorie", `REG(3), 21);
        verifica("SUB: Z=0 C=0", `FLAGURI, 0);

        program_nou;
        pune(LOAD, K, 0, 9); pune(SUB, K, 0, 9);
        ruleaza(2);
        verifica("SUB egal: Z=1 C=0", `FLAGURI, 2);

        program_nou;
        pune(LOAD, K, 0, 8'hF3); pune(AND, K, 0, 8'h1F);
        ruleaza(2);
        verifica("AND", `REG(0), 8'h13);

        program_nou;
        pune(LOAD, K, 0, 8'hF0); pune(OR, K, 0, 8'h03);
        ruleaza(2);
        verifica("OR", `REG(0), 8'hF3);

        program_nou;
        pune(LOAD, K, 0, 26); pune(CMP, K, 0, 27);
        ruleaza(2);
        verifica("CMP mai mic: Z=0 C=1", `FLAGURI, 1);
        verifica("CMP nu schimba registrul", `REG(0), 26);

        program_nou;
        pune(LOAD, K, 0, 1); pune(CMP, K, 0, 2); pune(LOAD, K, 0, 0); pune(STORE, M, 0, 8'h10);
        ruleaza(4);
        verifica("LOAD/STORE nu schimba flag-urile", `FLAGURI, 1);

        // --- salturi ---
        program_nou;
        pune(JMP, K, 0, 8'h40);
        ruleaza(1);
        verifica("JMP", dut.u_cpu.pc, 8'h40);
        test_salt("JZ sare la egal",          JZ,  5, 5, 1);
        test_salt("JZ nu sare la diferit",    JZ,  5, 6, 0);
        test_salt("JNZ sare la diferit",      JNZ, 5, 6, 1);
        test_salt("JNZ nu sare la egal",      JNZ, 5, 5, 0);
        test_salt("JC sare la mai mic",       JC,  5, 6, 1);
        test_salt("JC nu sare la egal",       JC,  5, 5, 0);
        test_salt("JNC sare la egal",         JNC, 5, 5, 1);
        test_salt("JNC nu sare la mai mic",   JNC, 5, 6, 0);

        // --- stiva si subrutine ---
        program_nou;
        pune(LOAD, K, 0, 11); pune(LOAD, K, 1, 22);
        pune(PUSH, K, 0, 0); pune(PUSH, K, 1, 0);
        ruleaza(4);
        verifica("PUSH scrie la DFh", dut.u_ram.mem[8'hDF], 11);
        verifica("PUSH scade SP", dut.u_cpu.sp, 8'hDD);

        program_nou;
        pune(LOAD, K, 0, 11); pune(LOAD, K, 1, 22);
        pune(PUSH, K, 0, 0); pune(PUSH, K, 1, 0);
        pune(POP, K, 2, 0); pune(POP, K, 3, 0);
        ruleaza(6);
        verifica("POP: ultimul intrat iese primul", `REG(2), 22);
        verifica("POP: apoi primul intrat", `REG(3), 11);
        verifica("POP reface SP", dut.u_cpu.sp, 8'hDF);

        // CALL la 10h, care apeleaza 20h
        program_nou;
        pune(CALL, K, 0, 8'h10); pune(LOAD, K, 2, 3);
        n = 8'h10; pune(CALL, K, 0, 8'h20); pune(LOAD, K, 1, 2); pune(RET, K, 0, 0);
        n = 8'h20; pune(LOAD, K, 0, 1); pune(RET, K, 0, 0);
        ruleaza(2);
        verifica("CALL salveaza adresa de intoarcere", dut.u_ram.mem[8'hDF], 1);
        verifica("CALL imbricat sare", dut.u_cpu.pc, 8'h20);
        repeat (2 * 5) @(posedge clk);
        #1;
        verifica("RET din subrutina interioara", `REG(1), 2);
        verifica("RET in programul principal", `REG(2), 3);
        verifica("RET reface SP", dut.u_cpu.sp, 8'hDF);

        $display("TOTAL erori: %0d", erori);
        $finish;
    end
endmodule
