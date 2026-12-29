// Memoria de program: 256 de instructiuni a cate 16 biti
// Fisierul se incarca la pornirea simularii: vvp ... +PROG=cale/program.hex
module memorie_program (
    input  wire [7:0]  adresa,
    output wire [15:0] instructiune
);
    reg [15:0] mem [0:255];
    reg [8*256-1:0] fisier;
    integer i;

    assign instructiune = mem[adresa];

    initial begin
        for (i = 0; i < 256; i = i + 1) mem[i] = 16'd0;
        if ($value$plusargs("PROG=%s", fisier)) $readmemh(fisier, mem);
    end
endmodule

// RAM: adresele 00h - DFh (variabile de la 00h in sus, stiva de la DFh in jos)
module ram (
    input  wire       clk,
    input  wire       scrie,
    input  wire [7:0] adresa,
    input  wire [7:0] date_in,
    output wire [7:0] date_out
);
    reg [7:0] mem [0:223];
    integer i;

    assign date_out = (adresa < 8'hE0) ? mem[adresa] : 8'd0;

    initial for (i = 0; i < 224; i = i + 1) mem[i] = 8'd0;

    always @(posedge clk)
        if (scrie && adresa < 8'hE0) mem[adresa] <= date_in;
endmodule
