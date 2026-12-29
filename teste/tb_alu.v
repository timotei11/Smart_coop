// Test ALU: toate cele 4 operatii, cu toate perechile posibile de valori
`timescale 1ns/1ps
module tb_alu;
    reg  [7:0] a, b;
    reg  [1:0] op;
    wire [7:0] r;
    wire       c, z;
    integer i, j, k, asteptat, c_asteptat, erori;

    alu dut (.a(a), .b(b), .operatie(op), .rezultat(r), .c(c), .z(z));

    initial begin
        erori = 0;
        for (k = 0; k < 4; k = k + 1)
            for (i = 0; i < 256; i = i + 1)
                for (j = 0; j < 256; j = j + 1) begin
                    a = i; b = j; op = k;
                    #1;
                    c_asteptat = 0;
                    case (k)
                        0: begin asteptat = (i + j) % 256;       c_asteptat = (i + j) > 255; end
                        1: begin asteptat = (i - j + 256) % 256; c_asteptat = i < j; end
                        2: asteptat = i & j;
                        3: asteptat = i | j;
                    endcase
                    if (r !== asteptat[7:0] || c !== c_asteptat[0] || z !== (asteptat == 0)) begin
                        erori = erori + 1;
                        if (erori <= 5)
                            $display("FAIL  op=%0d a=%0d b=%0d rezultat=%0d c=%b z=%b", k, i, j, r, c, z);
                    end
                end
        if (erori == 0) $display("PASS  ALU: 262144 de combinatii");
        $display("TOTAL erori: %0d", erori);
        $finish;
    end
endmodule
