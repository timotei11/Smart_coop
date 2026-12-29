// Leaga sistemul de interfata Python.
// Citeste de la intrare (stdin) o linie: cei 8 senzori si cate instructiuni sa execute.
// Raspunde cu doua linii:
//   T <hex>  cate 10 octeti pentru fiecare instructiune executata
//   OUT ...  iesirile si pozitia usii
`timescale 1ns/1ps
module live;
    localparam STDIN = 32'h8000_0000, STDOUT = 32'h8000_0001;

    reg        clk = 0, reset = 1;
    reg  [7:0] temperatura = 25, lumina = 200, mancare = 80, apa = 80;
    reg        obstacol = 0, armat = 0, reset_alarma = 0, forteaza = 0;
    wire [1:0] motor;
    wire       ventilator, alarma, led_mancare, led_apa;
    wire [7:0] pozitie;
    reg [8*128-1:0] linie;
    reg [7:0]  adresa, a, b;
    integer    activ, citite, cate;

    sistem #(.PAS(480)) dut (
        .clk(clk), .reset(reset), .temperatura(temperatura), .lumina(lumina),
        .obstacol(obstacol), .mancare(mancare), .apa(apa), .armat(armat),
        .reset_alarma(reset_alarma), .forteaza(forteaza), .motor(motor),
        .ventilator(ventilator), .alarma(alarma), .led_mancare(led_mancare),
        .led_apa(led_apa), .pozitie(pozitie)
    );

    always #5 clk = ~clk;

    initial begin
        repeat (3) @(negedge clk);
        reset = 0;
        activ = 1;
        while (activ != 0) begin
            activ = $fgets(linie, STDIN);
            if (activ != 0) begin
                citite = $sscanf(linie, "%d %d %d %d %d %d %d %d %d",
                                 temperatura, lumina, obstacol, mancare, apa,
                                 armat, reset_alarma, forteaza, cate);
                $write("T ");
                repeat (cate) begin
                    @(negedge clk);              // CITIRE s-a terminat, urmeaza EXECUTIE
                    adresa = dut.u_cpu.pc - 8'd1;
                    a = dut.u_cpu.val_rd;        // valoarea din Rd inainte de executie
                    b = dut.u_cpu.operand;
                    @(negedge clk);              // instructiunea a fost executata
                    $write("%h", {adresa, a, b,
                        dut.u_cpu.u_registre.r[0], dut.u_cpu.u_registre.r[1],
                        dut.u_cpu.u_registre.r[2], dut.u_cpu.u_registre.r[3],
                        dut.u_cpu.sp, dut.u_cpu.pc, 6'd0, dut.u_cpu.z, dut.u_cpu.c});
                end
                $display("");
                $display("OUT %0d %0d %0d %0d %0d %0d %0d",
                         motor, ventilator, alarma, led_mancare, led_apa, pozitie,
                         dut.u_ram.mem[0]);
                $fflush(STDOUT);
            end
        end
        $finish;
    end
endmodule
