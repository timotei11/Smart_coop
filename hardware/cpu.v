// Procesorul pe 8 biti
// Fiecare instructiune dureaza 2 cicluri de ceas:
//   CITIRE   - instructiunea de la adresa PC ajunge in IR, iar PC creste cu 1
//   EXECUTIE - instructiunea din IR este executata
//
// Formatul instructiunii (16 biti):
//   [15:12] opcode   [11:10] mod   [9:8] Rd   [7:0] valoare / adresa / Rs
module cpu (
    input  wire        clk,
    input  wire        reset,
    // memoria de program
    output wire [7:0]  adresa_prog,
    input  wire [15:0] instructiune,
    // RAM + senzori + iesiri
    output wire [7:0]  adresa,
    output wire [7:0]  date_out,
    input  wire [7:0]  date_in,
    output wire        scrie
);
    localparam CITIRE = 1'b0, EXECUTIE = 1'b1;

    reg        stare;
    reg [15:0] ir;
    reg [7:0]  pc;
    reg [7:0]  sp;      // arata mereu spre urmatorul loc liber din stiva
    reg        z, c;

    // campurile instructiunii
    wire [3:0] opcode  = ir[15:12];
    wire [1:0] mod     = ir[11:10];
    wire [1:0] rd      = ir[9:8];
    wire [7:0] valoare = ir[7:0];

    wire       scrie_reg, scrie_flag, salt_operand, salt_stiva;
    wire       stiva_pune, stiva_scoate;
    wire [1:0] sursa_reg, operatie_alu;

    control u_control (
        .executa(stare == EXECUTIE), .opcode(opcode), .z(z), .c(c),
        .scrie_reg(scrie_reg), .sursa_reg(sursa_reg),
        .operatie_alu(operatie_alu), .scrie_flag(scrie_flag),
        .scrie_mem(scrie), .salt_operand(salt_operand), .salt_stiva(salt_stiva),
        .stiva_pune(stiva_pune), .stiva_scoate(stiva_scoate)
    );

    // registrele
    wire [7:0] val_rd, val_rs, rezultat_alu;
    wire       alu_c, alu_z;

    // operandul: constanta, valoare din memorie sau registru
    wire [7:0] operand = (mod == 2'b01) ? date_in :
                         (mod == 2'b10) ? val_rs  : valoare;

    wire [7:0] date_reg = (sursa_reg == 2'b01) ? rezultat_alu :
                          (sursa_reg == 2'b10) ? date_in      : operand;

    registre u_registre (
        .clk(clk), .reset(reset), .scrie(scrie_reg),
        .rd(rd), .rs(valoare[1:0]), .date_in(date_reg),
        .val_rd(val_rd), .val_rs(val_rs)
    );

    alu u_alu (
        .a(val_rd), .b(operand), .operatie(operatie_alu),
        .rezultat(rezultat_alu), .c(alu_c), .z(alu_z)
    );

    // legatura cu memoria
    assign adresa_prog = pc;
    assign adresa   = stiva_pune   ? sp :
                      stiva_scoate ? sp + 8'd1 : valoare;
    // CALL salveaza adresa de intoarcere, restul scriu un registru
    assign date_out = (stiva_pune && salt_operand) ? pc : val_rd;

    always @(posedge clk) begin
        if (reset) begin
            stare <= CITIRE;
            ir    <= 16'd0;
            pc    <= 8'd0;
            sp    <= 8'hDF;     // ultima adresa din RAM
            z     <= 1'b0;
            c     <= 1'b0;
        end else if (stare == CITIRE) begin
            ir    <= instructiune;
            pc    <= pc + 8'd1;
            stare <= EXECUTIE;
        end else begin
            if (salt_operand)      pc <= operand;
            else if (salt_stiva)   pc <= date_in;

            if (stiva_pune)        sp <= sp - 8'd1;
            else if (stiva_scoate) sp <= sp + 8'd1;

            if (scrie_flag) begin
                z <= alu_z;
                c <= alu_c;
            end
            stare <= CITIRE;
        end
    end
endmodule
