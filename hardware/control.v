// Unitatea de control
// Se uita la opcode si la flag-uri si le spune celorlalte componente ce sa faca.
// Semnalele sunt active doar in starea EXECUTIE (executa = 1).
module control (
    input  wire       executa,
    input  wire [3:0] opcode,
    input  wire       z,
    input  wire       c,
    output reg        scrie_reg,     // scrie in registrul Rd
    output reg  [1:0] sursa_reg,     // 00 = operand, 01 = ALU, 10 = memorie (stiva)
    output reg  [1:0] operatie_alu,
    output reg        scrie_flag,
    output reg        scrie_mem,
    output reg        salt_operand,  // PC <- operand
    output reg        salt_stiva,    // PC <- valoarea din stiva (RET)
    output reg        stiva_pune,    // PUSH / CALL
    output reg        stiva_scoate   // POP / RET
);
    localparam LOAD = 4'h0, STORE = 4'h1, ADD  = 4'h2, SUB = 4'h3,
               AND  = 4'h4, OR    = 4'h5, CMP  = 4'h6, JMP = 4'h7,
               JZ   = 4'h8, JNZ   = 4'h9, JC   = 4'hA, JNC = 4'hB,
               PUSH = 4'hC, POP   = 4'hD, CALL = 4'hE, RET = 4'hF;

    always @(*) begin
        // implicit nu se intampla nimic
        scrie_reg    = 1'b0;
        sursa_reg    = 2'b00;
        operatie_alu = 2'b00;
        scrie_flag   = 1'b0;
        scrie_mem    = 1'b0;
        salt_operand = 1'b0;
        salt_stiva   = 1'b0;
        stiva_pune   = 1'b0;
        stiva_scoate = 1'b0;

        if (executa) begin
            case (opcode)
                LOAD:  scrie_reg = 1'b1;
                STORE: scrie_mem = 1'b1;
                ADD: begin operatie_alu = 2'b00; scrie_reg = 1'b1; sursa_reg = 2'b01; scrie_flag = 1'b1; end
                SUB: begin operatie_alu = 2'b01; scrie_reg = 1'b1; sursa_reg = 2'b01; scrie_flag = 1'b1; end
                AND: begin operatie_alu = 2'b10; scrie_reg = 1'b1; sursa_reg = 2'b01; scrie_flag = 1'b1; end
                OR:  begin operatie_alu = 2'b11; scrie_reg = 1'b1; sursa_reg = 2'b01; scrie_flag = 1'b1; end
                // CMP este un SUB care pastreaza doar flag-urile
                CMP: begin operatie_alu = 2'b01; scrie_flag = 1'b1; end
                JMP: salt_operand = 1'b1;
                JZ:  salt_operand = z;
                JNZ: salt_operand = ~z;
                JC:  salt_operand = c;
                JNC: salt_operand = ~c;
                PUSH: begin stiva_pune = 1'b1; scrie_mem = 1'b1; end
                POP:  begin stiva_scoate = 1'b1; scrie_reg = 1'b1; sursa_reg = 2'b10; end
                CALL: begin stiva_pune = 1'b1; scrie_mem = 1'b1; salt_operand = 1'b1; end
                RET:  begin stiva_scoate = 1'b1; salt_stiva = 1'b1; end
            endcase
        end
    end
endmodule
