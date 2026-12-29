// ALU - unitatea aritmetico-logica
// Primeste doua valori pe 8 biti si calculeaza rezultatul si flag-urile.
//   Z = 1 daca rezultatul este zero
//   C = transport la ADD, imprumut la SUB (adica a < b), 0 la AND / OR
module alu (
    input  wire [7:0] a,
    input  wire [7:0] b,
    input  wire [1:0] operatie,   // 00 = ADD, 01 = SUB, 10 = AND, 11 = OR
    output reg  [7:0] rezultat,
    output reg        c,
    output wire       z
);
    always @(*) begin
        case (operatie)
            2'b00:   {c, rezultat} = {1'b0, a} + {1'b0, b};
            2'b01:   {c, rezultat} = {1'b0, a} - {1'b0, b};
            2'b10:   {c, rezultat} = {1'b0, a & b};
            default: {c, rezultat} = {1'b0, a | b};
        endcase
    end

    assign z = (rezultat == 8'd0);
endmodule
