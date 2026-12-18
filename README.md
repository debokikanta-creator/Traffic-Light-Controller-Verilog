# Design and FPGA Implementation of a Traffic Light Controller using Verilog HDL

## Project Overview

This project presents the design and software-based FPGA implementation of a four-way traffic light controller using Verilog Hardware Description Language (HDL).

The controller uses a Finite State Machine (FSM) to manage the sequence of red, yellow and green traffic signals for North-South and East-West directions.

The design is simulated, functionally verified, synthesised and implemented for an iCE40 HX8K FPGA target using open-source EDA tools.

**Note:** This project was developed and evaluated using software tools. No physical FPGA board was programmed or tested.

## Objectives

- Design a traffic light controller using Verilog HDL.
- Implement the traffic signal sequence using an FSM.
- Simulate the design using Icarus Verilog.
- Verify signal transitions using a testbench and VCD waveform.
- Visualise the simulation using Python and HTML.
- Synthesise the RTL for an iCE40 FPGA target using Yosys.
- Perform FPGA placement, routing and timing analysis using nextpnr-ice40.

## Traffic Signal Sequence

The controller follows five distinct signal conditions:

| State | North-South | East-West |
|---|---|---|
| NS Green | Green | Red |
| NS Yellow | Yellow | Red |
| All Red | Red | Red |
| EW Green | Red | Green |
| EW Yellow | Red | Yellow |

After East-West yellow, the controller enters another all-red clearance interval and repeats the sequence.

## System Architecture

The project consists of two main workflows.

### 1. Simulation and Verification

Verilog RTL → Testbench → Icarus Verilog → VCD waveform → GTKWave inspection.

The VCD data is also converted into JSON using Python and displayed through an HTML visualisation.

### 2. FPGA Synthesis and Implementation

Verilog RTL → Yosys synthesis → iCE40 JSON netlist → nextpnr-ice40 → FPGA configuration output (`traffic_light.asc`).

## Tools and Technologies

| Tool / Technology | Purpose |
|---|---|
| Verilog HDL | Hardware description |
| Visual Studio Code | Development environment |
| Icarus Verilog | RTL simulation |
| GTKWave | Waveform inspection |
| Python | VCD conversion and verification |
| HTML, CSS and JavaScript | Visual simulation |
| Yosys | FPGA-targeted synthesis |
| nextpnr-ice40 | Placement, routing and timing analysis |
| iCE40 HX8K CT256 | Target FPGA architecture |
| OSS CAD Suite | Open-source EDA toolchain |

## Project Structure

```text
Traffic_Light_Controller/
│
├── RTL/
│   └── traffic_light.v
│
├── Testbench/
│   └── tb_traffic_light.v
│
├── Simulation/
│   ├── traffic_light.vcd
│   ├── traffic_light_sim
│   ├── vcd_to_json.py
│   ├── traffic_data.json
│   ├── verify_traffic_data.py
│   └── traffic_light_fpga.html
│
├── Synthesis/
│   ├── traffic_light_ice40.json
│   ├── traffic_light_netlist.v
│   ├── traffic_light_synth.v
│   └── synthesis_report.txt
│
├── Implementation/
│   ├── traffic_light.asc
│   ├── implementation_report.json
│   └── nextpnr_log.txt
│
├── Report/
│   └── Project_Report.docx
│
└── README.md
```

*Note: The exact files present may vary depending on the generated reports and saved project outputs.*

## Simulation Procedure

Open the project directory in the VS Code terminal.

### Step 1: Compile the Verilog design and testbench

```bash
iverilog -o Simulation/traffic_light_sim RTL/traffic_light.v Testbench/tb_traffic_light.v
```

### Step 2: Run the simulation

```bash
vvp Simulation/traffic_light_sim
```

### Step 3: Generate the VCD waveform

The testbench generates the VCD waveform file:

```text
Simulation/traffic_light.vcd
```

Open the waveform using GTKWave:

```bash
gtkwave Simulation/traffic_light.vcd
```

### Step 4: Convert VCD data to JSON

```bash
python Simulation/vcd_to_json.py
```

### Step 5: Verify the simulation data

```bash
python Simulation/verify_traffic_data.py
```

The verification script checks the expected traffic signal conditions and detects conflicting signal combinations.

## FPGA Synthesis and Implementation

The design targets the iCE40 HX8K FPGA with the CT256 package.

### Yosys synthesis

```bash
yosys -p "read_verilog -sv RTL/traffic_light.v; synth_ice40 -top traffic_light -json Synthesis/traffic_light_ice40.json"
```

### nextpnr implementation

```bash
nextpnr-ice40 --hx8k --package ct256 --json Synthesis/traffic_light_ice40.json --asc Implementation/traffic_light.asc --freq 12
```

These commands assume that the OSS CAD Suite environment is configured correctly.

## Results and Performance

The functional simulation verified five distinct traffic signal conditions.

The verification output reported:

- 61 distinct timestamps checked.
- Five distinct valid traffic signal conditions observed.
- No conflicting signal combinations detected.
- Functional verification passed.

### FPGA implementation results

| Parameter | Result |
|---|---:|
| Target FPGA | iCE40 HX8K |
| Package | CT256 |
| Target frequency | 12 MHz |
| Maximum reported frequency | 116.43 MHz |
| Timing status | PASS |
| LUT usage | 75 / 7680 |
| I/O usage | 8 / 206 |
| Global buffers | 1 / 8 |
| PLL usage | 0 / 2 |
| Block RAM usage | 0 / 32 |
| Implementation errors | 0 |

The maximum frequency is the result reported by nextpnr timing analysis. It is not a physical measurement from an FPGA board.

## Limitations

- The controller uses a predefined traffic signal sequence.
- Real vehicle detection is not implemented.
- Pedestrian crossing control is not included.
- Emergency vehicle priority is not implemented.
- Physical FPGA programming and hardware testing were not performed.
- Power consumption was not measured.

## Future Enhancements

- Add vehicle detection sensors.
- Implement pedestrian crossing control.
- Introduce emergency vehicle priority.
- Implement adaptive traffic signal timing.
- Test the design on a physical FPGA development board.
- Extend the controller for more complex intersections.

## Learning Outcomes

This project provided practical experience in:

- Verilog RTL design.
- Finite State Machine implementation.
- Digital circuit simulation.
- Testbench development.
- VCD waveform analysis.
- Python-based simulation verification.
- FPGA-targeted synthesis.
- FPGA placement, routing and timing analysis.

## Conclusion

The project demonstrates the design and functional verification of a traffic light controller using Verilog HDL.

The RTL design was simulated using Icarus Verilog, verified through waveform analysis and Python-based checks, and synthesised for an iCE40 HX8K FPGA target using Yosys. The design was subsequently processed using nextpnr-ice40, which reported successful timing analysis against the 12 MHz target.

The project demonstrates a complete software-based digital design and FPGA implementation workflow using open-source tools.

---

**Project Title:** Design and FPGA Implementation of a Traffic Light Controller using Verilog HDL

**Domain:** VLSI Design and Digital Electronics

**Language:** Verilog HDL

**Development Environment:** Visual Studio Code and OSS CAD Suite
