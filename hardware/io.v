// Senzorii si iesirile, vazute de procesor ca adrese de memorie
module io (
    input  wire       clk,
    input  wire       reset,
    input  wire       scrie,
    input  wire [7:0] adresa,
    input  wire [7:0] date_in,
    output reg  [7:0] date_out,
    // senzori
    input  wire [7:0] temperatura,
    input  wire [7:0] lumina,
    input  wire       usa_inchisa,
    input  wire       usa_deschisa,
    input  wire       obstacol,
    input  wire [7:0] mancare,
    input  wire [7:0] apa,
    input  wire       armat,
    input  wire       reset_alarma,
    // iesiri
    output reg  [1:0] motor,        // 0 = oprit, 1 = deschide, 2 = inchide
    output reg        ventilator,
    output reg        alarma,
    output reg        led_mancare,
    output reg        led_apa
);
    // citire
    always @(*) begin
        case (adresa)
            8'hE0:   date_out = temperatura;
            8'hE1:   date_out = lumina;
            8'hE2:   date_out = {6'd0, usa_deschisa, usa_inchisa};
            8'hE3:   date_out = {7'd0, obstacol};
            8'hE4:   date_out = mancare;
            8'hE5:   date_out = apa;
            8'hE6:   date_out = {7'd0, armat};
            8'hE7:   date_out = {7'd0, reset_alarma};
            8'hF0:   date_out = {6'd0, motor};
            8'hF1:   date_out = {7'd0, ventilator};
            8'hF2:   date_out = {7'd0, alarma};
            8'hF3:   date_out = {7'd0, led_mancare};
            8'hF4:   date_out = {7'd0, led_apa};
            default: date_out = 8'd0;
        endcase
    end

    // scriere (iesirile isi pastreaza valoarea pana la urmatoarea scriere)
    always @(posedge clk) begin
        if (reset) begin
            motor       <= 2'd0;
            ventilator  <= 1'b0;
            alarma      <= 1'b0;
            led_mancare <= 1'b0;
            led_apa     <= 1'b0;
        end else if (scrie) begin
            case (adresa)
                8'hF0: motor       <= date_in[1:0];
                8'hF1: ventilator  <= date_in[0];
                8'hF2: alarma      <= date_in[0];
                8'hF3: led_mancare <= date_in[0];
                8'hF4: led_apa     <= date_in[0];
                default: ;
            endcase
        end
    end
endmodule
