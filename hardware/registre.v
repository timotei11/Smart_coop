// Cele patru registre de 8 biti: R0, R1, R2, R3
// Citirea este imediata, scrierea se face pe frontul de ceas.
module registre (
    input  wire       clk,
    input  wire       reset,
    input  wire       scrie,
    input  wire [1:0] rd,        // registrul principal (citit si scris)
    input  wire [1:0] rs,        // al doilea registru (doar citit)
    input  wire [7:0] date_in,
    output wire [7:0] val_rd,
    output wire [7:0] val_rs
);
    reg [7:0] r [0:3];

    assign val_rd = r[rd];
    assign val_rs = r[rs];

    always @(posedge clk) begin
        if (reset) begin
            r[0] <= 8'd0;
            r[1] <= 8'd0;
            r[2] <= 8'd0;
            r[3] <= 8'd0;
        end else if (scrie)
            r[rd] <= date_in;
    end
endmodule
