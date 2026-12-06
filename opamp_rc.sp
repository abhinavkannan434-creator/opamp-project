* Gheorghe & Marin (2018), Fig. 1, adapted to SKY130 1.8V devices.
* Source paper: https://www.wseas.org/multimedia/journals/circuits/2018/a425101-722.pdf
* This is NOT an exact 180nm reproduction: model/process/supply/bias differ.
* Ports: vin_plus vin_minus vout vdd vss ibias
* Widths and lengths below are interpreted from Fig.1, in micrometres.
* SKY130 device subcircuits order: drain gate source bulk.
.subckt gm18_rc inp inn out vdd vss ibias params: CCOMP=5p RZERO=1k
* PMOS first-stage current-mirror load (M1 diode-connected, M8 mirrored)
XM1 nmirror nmirror vdd vdd sky130_fd_pr__pfet_01v8 w=3 l=1
XM8 nfirst nmirror vdd vdd sky130_fd_pr__pfet_01v8 w=3 l=1
* NMOS differential input pair, shared tail node
XM3 nmirror inn ntail vss sky130_fd_pr__nfet_01v8 w=10 l=0.5
XM7 nfirst inp ntail vss sky130_fd_pr__nfet_01v8 w=10 l=0.5
* NMOS bias mirror: current IBIAS forced into diode-connected M4
XM4 ibias ibias vss vss sky130_fd_pr__nfet_01v8 w=3 l=1
XM5 ntail ibias vss vss sky130_fd_pr__nfet_01v8 w=3 l=1
XM6 out ibias vss vss sky130_fd_pr__nfet_01v8 w=4 l=1
* Second gain stage: PMOS common source device
XM2 out nfirst vdd vdd sky130_fd_pr__pfet_01v8 w=12 l=0.5
* Miller capacitor between first-stage output and final output
R_NULL nfirst ncomp {RZERO}
C_MILLER ncomp out {CCOMP}
.ends gm18_rc
