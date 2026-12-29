// Sistemul complet: procesor + memorii + senzori/iesiri + usa cotetului
module sistem #(
    parameter PAS = 40,
    parameter POZITIE_INITIALA = 100
) (
    input  wire       clk,
    input  wire       reset,
    input  wire [7:0] temperatura,
    input  wire [7:0] lumina,
    input  wire       obstacol,
    input  wire [7:0] mancare,
    input  wire [7:0] apa,
    input  wire       armat,
    input  wire       reset_alarma,
    input  wire       forteaza,
    output wire [1:0] motor,
    output wire       ventilator,
    output wire       alarma,
    output wire       led_mancare,
    output wire       led_apa,
    output wire [7:0] pozitie
);
    wire [7:0]  adresa_prog, adresa, date_out, date_ram, date_io;
    wire [15:0] instructiune;
    wire        scrie, usa_inchisa, usa_deschisa;

    // adresele E0h - FFh sunt senzori si iesiri, restul este RAM
    wire [7:0] date_in = (adresa >= 8'hE0) ? date_io : date_ram;

    cpu u_cpu (
        .clk(clk), .reset(reset),
        .adresa_prog(adresa_prog), .instructiune(instructiune),
        .adresa(adresa), .date_out(date_out), .date_in(date_in), .scrie(scrie)
    );

    memorie_program u_prog (.adresa(adresa_prog), .instructiune(instructiune));

    ram u_ram (
        .clk(clk), .scrie(scrie), .adresa(adresa),
        .date_in(date_out), .date_out(date_ram)
    );

    io u_io (
        .clk(clk), .reset(reset), .scrie(scrie), .adresa(adresa),
        .date_in(date_out), .date_out(date_io),
        .temperatura(temperatura), .lumina(lumina),
        .usa_inchisa(usa_inchisa), .usa_deschisa(usa_deschisa),
        .obstacol(obstacol), .mancare(mancare), .apa(apa),
        .armat(armat), .reset_alarma(reset_alarma),
        .motor(motor), .ventilator(ventilator), .alarma(alarma),
        .led_mancare(led_mancare), .led_apa(led_apa)
    );

    cotet #(.PAS(PAS), .POZITIE_INITIALA(POZITIE_INITIALA)) u_cotet (
        .clk(clk), .reset(reset), .motor(motor),
        .obstacol(obstacol), .forteaza(forteaza),
        .pozitie(pozitie), .usa_inchisa(usa_inchisa), .usa_deschisa(usa_deschisa)
    );
endmodule
