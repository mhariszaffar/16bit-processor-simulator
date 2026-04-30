# 🖥️ 16-Bit Processor Simulator

> **CE-222 — Computer Organization and Assembly Language**  
> FCSE, Ghulam Ishaq Khan Institute of Engineering Sciences and Technology (GIKI)  
> Section E | Version 1.0

---

## 👥 Group Members

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/mhariszaffar">
        <img src="https://github.com/mhariszaffar.png" width="100px;" alt="Haris"/>
        <br />
        <b>Muhammad Haris Zafar</b>
      </a>
      <br />
      <a href="https://github.com/mhariszaffar">github.com/mhariszaffar</a>
    </td>
    <td align="center">
      <a href="https://github.com/abdullahk150">
        <img src="https://github.com/abdullahk150.png" width="100px;" alt="Abdullah"/>
        <br />
        <b>Muhammad Abdullah Kaleem</b>
      </a>
      <br />
      <a href="https://github.com/abdullahk150">github.com/abdullahk150</a>
    </td>
    <td align="center">
      <a href="https://github.com/naqi005">
        <img src="https://github.com/naqi005.png" width="100px;" alt="Naqi"/>
        <br />
        <b>Muhammad Naqi Afaq</b>
      </a>
      <br />
      <a href="https://github.com/naqi005">github.com/naqi005</a>
    </td>
    <td align="center">
      <a href="https://github.com/ibrahim-gulzar">
        <img src="https://github.com/ibrahim-gulzar.png" width="100px;" alt="Ibrahim"/>
        <br />
        <b>Muhammad Ibrahim Gulzar</b>
      </a>
      <br />
      <a href="https://github.com/ibrahim-gulzar">github.com/ibrahim-gulzar</a>
    </td>
  </tr>
</table>

---

## 📖 Overview

This project implements a **16-bit processor** inspired by the classical **Mano Machine** architecture, with significant improvements for greater flexibility and capability. It includes:

- A fully designed **16-bit instruction set** with 16 opcodes
- **3 addressing modes** (Immediate, Direct, Indirect) via a 2-bit mode field
- An extended **ALU** supporting MUL, DIV, MOD, PWR, MOV operations
- A **hardwired control unit** based on Chapter 5 of *Computer Systems and Architecture*
- A unified **status register** with arithmetic, comparison, I/O, and control flags
- A desktop **GUI Simulator** — double-click the EXE and start running

---

## 🏗️ Processor Architecture

### Instruction Format (16-bit)

```
 15  14 | 13  12  11  10 | 9  8  7  6  5  4  3  2  1  0
 -------+-----------------+------------------------------
  Mode  |     Opcode      |      Address / Operand
 2 bits |     4 bits      |          10 bits
```

### Addressing Modes

| Mode Bits | Mode | Description |
|-----------|------|-------------|
| `00` | Immediate | Operand is directly in the instruction |
| `01` | Direct | Address field holds the memory address of operand |
| `10` | Indirect | Address field points to another location holding the effective address |
| `11` | I/O | Input/Output instructions; no memory address used |

### Instruction Categories

- **Memory Reference Instructions (MRI)** — Opcodes `0000` to `1110`
- **Register Reference Instructions (RRI)** — Opcode `1111` + Mode `00`
- **Input/Output Instructions (IOI)** — Opcode `1111` + Mode `11`

### Extended ALU Operations

Beyond the standard Mano Machine, this processor adds:

| Instruction | Description |
|-------------|-------------|
| `MUL` | Multiplication |
| `DIV` | Division |
| `MOD` | Modulus |
| `PWR` | Power/Exponentiation |
| `MOV` | Register Move |

---

## 🖥️ Simulator

The simulator runs the processor instruction-by-instruction on your desktop with a live visual interface.

### Interface Layout

```
┌─────────────────┬──────────────────┬───────────────────┐
│                 │                  │  CPU Registers    │
│  Code Editor   │   Main Memory    │  PC AR IR DR AC   │
│  (Assembly)     │  (1024 × 16-bit) │  INPR OUTR        │
│                 │                  ├───────────────────┤
│                 │                  │  Execution Log    │
├─────────────────┴──────────────────┴───────────────────┤
│  [ RUN ]  [ STEP ]  [ STOP ]  [ RESET ]   PC: 0x000   │
└─────────────────────────────────────────────────────────┘
```

### Panels

| Panel | Location | Description |
|-------|----------|-------------|
| **Code Editor** | Left | Write/load assembly. Syntax-highlighted: labels (green), instructions (amber/cyan), directives (red), comments (grey) |
| **Main Memory** | Centre | 1024 rows — shows address, hex value, binary breakdown (mode\|opcode\|operand), mnemonic, and source line |
| **CPU Registers** | Top-Right | Live hex/decimal/binary values for PC, AR, IR, DR, AC, INPR, OUTR. Updated registers flash green |
| **Execution Log** | Bottom-Right | Scrolling record of every executed instruction. MRI = amber, RRI = cyan, errors = red |
| **Control Bar** | Bottom | RUN / STEP / STOP / RESET buttons + PC display + status indicator |

### Running the Simulator

```
1. Double-click the .exe file — no installation required
2. Write assembly in the Code Editor (or click EXAMPLES)
3. Click ASSEMBLE to load your program into memory
4. Click RUN to execute, or STEP to go one cycle at a time
5. Watch registers and memory update in real time
```

---

## 🚀 Installation & Running the Simulator

### Requirements

| Requirement | Details |
|-------------|---------|
| OS | Windows 10 / 11 (64-bit) |
| Installation | ❌ None required |
| Dependencies | ❌ None — fully standalone EXE |

---

### Step 1 — Download the Simulator

Clone the full repository:
```bash
git clone https://github.com/mhariszaffar/16bit-processor-simulator.git
```
Or just download the ZIP from GitHub → **Code → Download ZIP**

---

### Step 2 — Launch the Simulator

Navigate to the `simulator/` folder and double-click:
```
simulator/16bit_simulator.exe
```
> ⚠️ If Windows shows a SmartScreen warning, click **"More info" → "Run anyway"** — this is normal for unsigned EXEs.

---

### Step 3 — Write or Load a Program

**Option A — Type directly:**
- Click in the **Code Editor** (left panel) and start writing assembly

**Option B — Load a file:**
- Click **LOAD FILE** and browse to any `.asm` file from the `examples/` folder

**Option C — Use built-in examples:**
- Click **EXAMPLES** and pick one from the menu (loads instantly)

---

### Step 4 — Assemble the Program

Click the **ASSEMBLE** button.

- ✅ If successful: memory table (centre panel) fills with your instructions
- ❌ If there's an error: it shows in the Execution Log (bottom-right) in red

---

### Step 5 — Run the Program

You have two modes:

| Button | Action |
|--------|--------|
| ▶ **RUN** | Executes the full program at once |
| **STEP** | Executes one clock cycle at a time — good for debugging |
| ⏹ **STOP** | Halts execution mid-run |
| 🔄 **RESET** | Clears all registers and resets PC to 0x000 |

---

### Step 6 — Watch the Output

While running, observe:

- **CPU Registers panel** (top-right) — PC, AC, DR, AR, IR, INPR, OUTR update live. A register **flashes green** when it changes
- **Main Memory panel** (centre) — see instructions and data in hex + binary + mnemonic
- **Execution Log** (bottom-right) — full record of every executed instruction
- **Status dot** (title bar) — 🔵 Idle → 🟢 Running → 🔴 Halted

---

### Quick Start Example (First Run)

1. Open the simulator
2. Click **EXAMPLES → Mano Style (MIN-SUB)**
3. Click **ASSEMBLE**
4. Click **STEP** a few times — watch the AC register change at each step
5. Click **RUN** to finish — check the result stored at `DIF` in the memory table

---

## 📝 Assembly Language Syntax

```asm
/ This is a comment (starts with /)
        ORG  0          / Set start address

        LDA  SUB        / Direct: load from address SUB
        CMA             / Register-reference: complement AC
        INC             / Increment AC
        ADD  MIN        / AC = MIN - SUB (two's complement subtraction)
        STA  DIF        / Store result at address DIF
        HLT             / Halt

MIN,    DEC  5          / Data word: decimal 5
SUB,    DEC  2          / Data word: decimal 2
DIF,    DEC  0          / Data word: result placeholder

        END             / End of program
```

**Key rules:**
- Labels end with a comma — e.g. `MIN,`
- Comments start with `/`
- `ORG` sets the load address
- `DEC` / `HEX` define data words
- `END` terminates assembly
- Indirect addressing: put `I` between mnemonic and operand — e.g. `LDA I PTR`

### Built-in Examples

| Example | What It Demonstrates |
|---------|----------------------|
| Fibonacci Sequence | Repeated LDA/ADD/STA using only the accumulator |
| All ALU Operations | AND, OR, XOR, ADD, SUB, MUL, DIV, MOD, CMP, PWR back to back |
| Addressing Modes | Direct vs. indirect on the same data |
| Subroutine (BSA) | Full call/return cycle with BSA and BUN I |
| Mano Style (MIN-SUB) | Classic textbook subtraction example |

---

## 📁 Repository Structure

```
16-bit-processor-simulator/
│
├── README.md                    ← You are here
│
├── docs/
│   ├── COAL_Report_Project.docx ← Full project report
│   ├── Simulator_Manual.docx    ← Short simulator manual
│   └── Simulator_User_Manual.docx ← Detailed user manual
│
├── presentation/
│   └── COAL_Presentation.pptx  ← Project presentation slides
│
├── simulator/
│   └── 16bit_simulator.exe      ← Compiled simulator (Windows)
│
└── examples/
    ├── fibonacci.asm
    ├── alu_operations.asm
    ├── addressing_modes.asm
    ├── subroutine_bsa.asm
    └── mano_style_subtract.asm
```

---

## 🔧 Memory Specification

| Parameter | Value |
|-----------|-------|
| Word size | 16 bits |
| Memory size | 1024 words |
| Address space | 10-bit (0x000 – 0x3FF) |
| Addressing modes | Immediate, Direct, Indirect, I/O |

---

## 📚 References

- Morris Mano — *Computer Systems Architecture*
- Course: CE-222, Computer Organization and Assembly Language
- FCSE, Ghulam Ishaq Khan Institute (GIKI), Topi, KPK, Pakistan

---

## 📄 License

This project was developed as a course project for CE-222 at GIKI. For academic use only.
