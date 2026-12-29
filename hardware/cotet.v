// Modelul usii cotetului (nu face parte din procesor, simuleaza lumea reala)
// pozitie: 0 = complet inchisa, 100 = complet deschisa
// Usa se misca un pas la fiecare PAS cicluri de ceas.
module cotet #(
    parameter PAS = 40,
    parameter POZITIE_INITIALA = 100,
    parameter JOC = 8              // cat poate fi ridicata usa inchisa, cu forta
) (
    input  wire       clk,
    input  wire       reset,
    input  wire [1:0] motor,       // 0 = oprit, 1 = deschide, 2 = inchide
    input  wire       obstacol,
    input  wire       forteaza,    // cineva trage de usa
    output reg  [7:0] pozitie,
    output wire       usa_inchisa,
    output wire       usa_deschisa
);
    integer numarator;

    assign usa_inchisa  = (pozitie == 8'd0);
    assign usa_deschisa = (pozitie == 8'd100);

    always @(posedge clk) begin
        if (reset) begin
            pozitie   <= POZITIE_INITIALA;
            numarator <= 0;
        end else if (numarator < PAS - 1)
            numarator <= numarator + 1;
        else begin
            numarator <= 0;
            if (motor == 2'd1) begin
                if (pozitie < 8'd100) pozitie <= pozitie + 8'd1;
            end else if (motor == 2'd2 && !obstacol) begin
                // un obstacol tine fizic usa pe loc
                if (pozitie > 8'd0) pozitie <= pozitie - 8'd1;
            end else if (motor == 2'd0 && pozitie <= JOC) begin
                // usa inchisa rezista: poate fi ridicata doar putin,
                // iar cand nu mai trage nimeni cade la loc
                if (forteaza && pozitie < JOC)        pozitie <= pozitie + 8'd1;
                else if (!forteaza && pozitie > 8'd0) pozitie <= pozitie - 8'd1;
            end
        end
    end
endmodule
