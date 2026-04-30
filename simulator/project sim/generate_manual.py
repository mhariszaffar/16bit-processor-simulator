"""
Generates the 16-Bit Processor Simulator User Manual as a Word (.docx) file.
Run:  python generate_manual.py
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "Simulator_User_Manual.docx")

DARK  = RGBColor(0x10, 0x10, 0x10)
GREY  = RGBColor(0x55, 0x55, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY  = RGBColor(0x1C, 0x35, 0x57)

# ── XML helpers ───────────────────────────────────────────────
def _add_field(run, field=' PAGE '):
    for ft, text in [('begin', None), (None, field), ('end', None)]:
        if ft:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), ft)
            run._r.append(el)
        else:
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = text
            run._r.append(el)

def _para_bottom_border(para, color='AAAAAA', sz='4'):
    pPr  = para._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bot  = OxmlElement('w:bottom')
    bot.set(qn('w:val'),   'single')
    bot.set(qn('w:sz'),    sz)
    bot.set(qn('w:space'), '2')
    bot.set(qn('w:color'), color)
    pBdr.append(bot)
    pPr.append(pBdr)

def _remove_borders(tbl):
    tblPr = tbl._tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl._tbl.insert(0, tblPr)
    tblBdr = OxmlElement('w:tblBorders')
    for side in ('top','left','bottom','right','insideH','insideV'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'none')
        tblBdr.append(el)
    tblPr.append(tblBdr)

# ── Document helpers ──────────────────────────────────────────
def _sp(doc, pts=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    p.add_run('').font.size = Pt(pts)

def _body(doc, text, indent=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before      = Pt(0)
    pf.space_after       = Pt(5)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing      = 1.15
    if indent:
        pf.first_line_indent = Cm(0.5)
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    run.font.color.rgb = DARK
    return p

def _h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before   = Pt(14)
    pf.space_after    = Pt(3)
    pf.keep_with_next = True
    run = p.add_run(text)
    run.font.name      = 'Arial'
    run.font.size      = Pt(13)
    run.font.bold      = True
    run.font.color.rgb = DARK
    _para_bottom_border(p, '333333', '8')
    return p

def _h2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before   = Pt(9)
    pf.space_after    = Pt(2)
    pf.keep_with_next = True
    run = p.add_run(text)
    run.font.name      = 'Arial'
    run.font.size      = Pt(11)
    run.font.bold      = True
    run.font.color.rgb = DARK
    return p

def _bullet(doc, text):
    p = doc.add_paragraph(style='List Bullet')
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after  = Pt(2)
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    run.font.color.rgb = DARK
    return p

def _code(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after  = Pt(4)
    pf.left_indent  = Cm(1.0)
    run = p.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    run.font.color.rgb = DARK
    return p

def _note(doc, text):
    """Simple italic note line — no box, no colour."""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(3)
    pf.space_after  = Pt(5)
    pf.left_indent  = Cm(0.5)
    run = p.add_run('Note: ' + text)
    run.font.name   = 'Times New Roman'
    run.font.size   = Pt(10.5)
    run.font.italic = True
    run.font.color.rgb = GREY
    return p

def _table(doc, headers, rows, col_widths, left_cols=None):
    """Plain table — black borders, bold header row, no colours."""
    left_cols = left_cols or []
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row — bold, plain background
    for ci, h in enumerate(headers):
        p = tbl.rows[0].cells[ci].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.name = 'Arial'
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = DARK

    # Data rows — plain, no shading
    for ri, row_data in enumerate(rows):
        for ci, val in enumerate(row_data):
            p = tbl.rows[ri + 1].cells[ci].paragraphs[0]
            p.alignment = (WD_ALIGN_PARAGRAPH.LEFT if ci in left_cols
                           else WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(str(val))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)
            run.font.color.rgb = DARK

    for row in tbl.rows:
        for cell, w in zip(row.cells, col_widths):
            cell.width = Cm(w)

    return tbl

# ═════════════════════════════════════════════════════════════
#  BUILD DOCUMENT
# ═════════════════════════════════════════════════════════════
doc = Document()

for sec in doc.sections:
    sec.top_margin    = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin   = Cm(3.0)
    sec.right_margin  = Cm(2.5)

# ─────────────────────────────────────────────────────────────
#  COVER PAGE
# ─────────────────────────────────────────────────────────────
_sp(doc, 40)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('GHULAM ISHAQ KHAN INSTITUTE')
r.font.name = 'Arial'; r.font.size = Pt(14)
r.font.bold = True; r.font.color.rgb = DARK

p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = p2.add_run('Faculty of Computer Science and Engineering')
r2.font.name = 'Arial'; r2.font.size = Pt(11)
r2.font.color.rgb = GREY

_sp(doc, 6)
_para_bottom_border(p2, '333333', '6')

_sp(doc, 30)

p3 = doc.add_paragraph()
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r3 = p3.add_run('USER MANUAL')
r3.font.name = 'Arial'; r3.font.size = Pt(28)
r3.font.bold = True; r3.font.color.rgb = DARK

_sp(doc, 6)

p4 = doc.add_paragraph()
p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
r4 = p4.add_run('16-Bit Processor Simulator')
r4.font.name = 'Times New Roman'; r4.font.size = Pt(16)
r4.font.color.rgb = DARK

_sp(doc, 4)

p5 = doc.add_paragraph()
p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
r5 = p5.add_run('CE-222 — Computer Organization and Assembly Language')
r5.font.name = 'Times New Roman'; r5.font.size = Pt(11)
r5.font.italic = True; r5.font.color.rgb = GREY

_sp(doc, 36)

# Simple detail list on cover
for k, v in [
    ('Course',        'CE-222 — Computer Organization and Assembly Language'),
    ('Section',       'E  —  FCSE, GIKI'),
    ('Prepared for',  'Lab Instructor / Course Supervisor'),
    ('Architecture',  'Mano Machine  |  16-bit  |  1024-word Memory'),
    ('Version',       '1.0'),
]:
    pd = doc.add_paragraph()
    pd.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rk = pd.add_run(k + ':   ')
    rk.font.name = 'Arial'; rk.font.size = Pt(10)
    rk.font.bold = True; rk.font.color.rgb = DARK
    rv = pd.add_run(v)
    rv.font.name = 'Times New Roman'; rv.font.size = Pt(10)
    rv.font.color.rgb = DARK
    pd.paragraph_format.space_after = Pt(2)

_sp(doc, 12)

p_foot = doc.add_paragraph()
p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
rf = p_foot.add_run('FCSE  ·  GIKI  ·  Topi, KPK, Pakistan')
rf.font.name = 'Arial'; rf.font.size = Pt(9)
rf.font.italic = True; rf.font.color.rgb = GREY

doc.add_page_break()

# ── New section for header & footer ──────────────────────────
cs = doc.add_section()
cs.top_margin    = Cm(2.5)
cs.bottom_margin = Cm(2.5)
cs.left_margin   = Cm(3.0)
cs.right_margin  = Cm(2.5)

hdr = cs.header
hdr.is_linked_to_previous = False
hp = hdr.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = hp.add_run('16-Bit Processor Simulator  —  User Manual  |  CE-222 COAL')
hr.font.name = 'Arial'; hr.font.size = Pt(8)
hr.font.italic = True; hr.font.color.rgb = GREY
_para_bottom_border(hp, 'AAAAAA', '4')

ftr = cs.footer
ftr.is_linked_to_previous = False
fp = ftr.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
_para_bottom_border(fp, 'AAAAAA', '4')
fr = fp.add_run('Page ')
fr.font.name = 'Arial'; fr.font.size = Pt(8); fr.font.color.rgb = GREY
_add_field(fr)
fr2 = fp.add_run('  |  FCSE, GIKI  |  Section E')
fr2.font.name = 'Arial'; fr2.font.size = Pt(8); fr2.font.color.rgb = GREY

# ═════════════════════════════════════════════════════════════
#  PAGE 1  —  Introduction  ·  The Interface
# ═════════════════════════════════════════════════════════════

_h1(doc, '1.   Introduction')

_body(doc,
    'Running a processor instruction by instruction, watching memory cells change and '
    'registers flicker, gives you a kind of understanding that no textbook diagram can '
    'quite match. That\'s exactly what this simulator is built for. It models the Mano '
    'Machine architecture — the same one covered in CE-222 — on your desktop, with a '
    'live memory view, a register panel, and a full Mano-notation assembler all in one '
    'window. No installation, no configuration. Double-click the EXE and you\'re running.')

_body(doc,
    'Memory is 1024 words wide, 16 bits each. Addressing modes? Just two — direct and '
    'indirect, same as Mano\'s textbook describes. Write code in the editor, hit assemble, '
    'and it goes straight into the processor. From there: run it flat-out, or step one '
    'cycle at a time. Your call.',
    indent=True)

_h1(doc, '2.   The Interface')

_body(doc,
    'Open it up and you get three side-by-side panels. The control strip runs along the '
    'very bottom. Here\'s what\'s where:',
    indent=False)

_sp(doc, 3)
_table(doc,
    ['Panel', 'Location', 'What it does'],
    [
        ['Code Editor',   'Left',         'Where you write or load your assembly program. Syntax is highlighted automatically — labels in green, instructions in amber/cyan, directives in red, comments in grey.'],
        ['Main Memory',   'Centre',       '1024 rows, one per memory word. Columns: address (hex), stored value (hex), binary breakdown (mode|opcode|operand), disassembled mnemonic, and original source line.'],
        ['CPU Registers', 'Right-top',    'Live values for PC, AR, IR, DR, AC, INPR, and OUTR in hex, decimal, and binary. A changed register briefly flashes to show it updated.'],
        ['Execution Log', 'Right-bottom', 'A scrolling record of every instruction executed — mnemonic, address, and result. MRI entries in amber, RRI in cyan, errors in red.'],
        ['Control Bar',   'Bottom',       'The four main buttons (RUN / STEP / STOP / RESET) plus a large PC display.'],
    ],
    col_widths=[2.8, 2.2, 10.5],
    left_cols=[0, 1, 2]
)
_sp(doc, 4)

_note(doc,
    'Top-right of the title bar has a small status dot — dark when idle, green while '
    'running, red once halted. The number next to it counts every instruction executed. '
    'It resets when you click RESET.')

# ═════════════════════════════════════════════════════════════
#  PAGE 2  —  Writing Code  ·  Assembling & Running
# ═════════════════════════════════════════════════════════════

_h1(doc, '3.   Writing and Loading Code')

_h2(doc, 'Using the editor')
_body(doc,
    'Click into the editor and type. Line numbers sort themselves out in the thin gutter '
    'strip on the left — nothing to configure. Got a saved file? LOAD FILE brings it in. '
    'SAVE FILE does what it sounds like. CLEAR EDITOR nukes everything if you need a '
    'fresh start.',
    indent=False)

_h2(doc, 'Built-in examples')
_body(doc,
    'Hit EXAMPLES and a small menu appears with five programs. Click one and it drops '
    'straight into the editor. Worth knowing: it replaces whatever\'s already there, no '
    'confirmation. Save your own work first.',
    indent=False)

_sp(doc, 3)
_table(doc,
    ['Example', "What you'll learn"],
    [
        ['Fibonacci Sequence',   'Repeated LDA/ADD/STA to build F(0) through F(4) using only the accumulator.'],
        ['All ALU Operations',   'Every arithmetic and logic instruction back to back: AND, OR, XOR, ADD, SUB, MUL, DIV, MOD, CMP, PWR.'],
        ['Addressing Modes',     'Direct (LDA LABEL) and indirect (LDA I LABEL) on the same data, side by side.'],
        ['Subroutine (BSA)',     'How BSA deposits the return address and BUN I jumps back — the full call/return cycle.'],
        ['Mano Style (MIN-SUB)', 'The classic textbook subtraction: MIN, SUB, and DIF as comma-labelled data words.'],
    ],
    col_widths=[3.8, 11.7],
    left_cols=[0, 1]
)
_sp(doc, 4)

_h2(doc, 'Mano assembly syntax')
_body(doc,
    'Labels always end with a comma — for example, MIN,  DEC  5 declares a label called '
    'MIN. Comments start with / and run to the end of that line; the assembler ignores '
    'everything after the slash. ORG sets the address where the instructions that follow '
    'will be placed in memory. DEC stores a decimal value as a data word and HEX stores '
    'a hexadecimal one; END marks the finish line — the assembler stops as soon as it '
    'hits it. For indirect addressing, put I between the mnemonic and the operand, '
    'like  LDA  I  PTR.',
    indent=False)
_sp(doc, 3)

_code(doc,
'        ORG  0\n'
'        LDA  SUB        / load subtrahend into AC\n'
'        CMA             / bitwise complement\n'
"        INC             / add 1  ->  AC = -SUB (two's complement)\n"
'        ADD  MIN        / AC = MIN - SUB\n'
'        STA  DIF        / store result\n'
'        HLT\n'
'MIN,    DEC  5          / minuend\n'
'SUB,    DEC  3          / subtrahend\n'
'DIF,    HEX  0          / result slot\n'
'        END')

_h1(doc, '4.   Assembling and Running')

_h2(doc, 'Assembling')
_body(doc,
    'Done writing? Click ASSEMBLE & LOAD. Under the hood it runs two sweeps — first '
    'pass collects label positions, second encodes each line into a 16-bit word and '
    'drops it into memory. Works? The view scrolls to your first instruction. Fails? '
    'A red message below the button names the exact line. Fix it, assemble again.',
    indent=False)

_h2(doc, 'Execution controls')
_sp(doc, 3)
_table(doc,
    ['Button', 'What it does'],
    [
        ['RUN',   'Runs continuously until HLT, an error, or STOP. Memory and registers refresh after each instruction.'],
        ['STEP',  'Executes one instruction and pauses. Most useful for tracing — you can watch exactly what changes and why.'],
        ['STOP',  'Pauses mid-run. Processor state is left as-is so you can inspect registers before resuming.'],
        ['RESET', 'Zeros all registers and moves PC to 0. The loaded program stays in memory.'],
    ],
    col_widths=[2.5, 13.0],
    left_cols=[0, 1]
)
_sp(doc, 4)

_note(doc,
    'Big address number on the right of the bottom bar — that\'s the current PC, live. '
    'Whatever it shows, that row in the memory table is highlighted. Hard to lose your '
    'place once you spot it.')

# ═════════════════════════════════════════════════════════════
#  PAGE 3  —  Instruction Quick Reference
# ═════════════════════════════════════════════════════════════

_h1(doc, '5.   Instruction Quick Reference')

_h2(doc, 'Memory-Reference Instructions (MRI)')
_body(doc,
    'Each MRI takes one operand — a label name or a raw address. Want indirect mode? '
    'Slip an  I  between the mnemonic and the label. Nothing else changes.',
    indent=False)
_sp(doc, 3)

_table(doc,
    ['Mnemonic', 'Operation', 'Mnemonic', 'Operation'],
    [
        ['LDA  addr', 'AC <- M[addr]',         'BUN  addr', 'PC <- addr   (jump)'],
        ['STA  addr', 'M[addr] <- AC',          'BSA  addr', 'M[addr]<-PC+1 ; PC<-addr+1 (call)'],
        ['ADD  addr', 'AC <- AC + M[addr]',     'ISZ  addr', 'M[addr]++ ; skip next if zero'],
        ['SUB  addr', 'AC <- AC - M[addr]',     'AND  addr', 'AC <- AC AND M[addr]'],
        ['MUL  addr', 'AC <- AC x M[addr]',     'OR   addr', 'AC <- AC OR  M[addr]'],
        ['DIV  addr', 'AC <- AC / M[addr]',     'XOR  addr', 'AC <- AC XOR M[addr]'],
        ['MOD  addr', 'AC <- AC mod M[addr]',   'CMP  addr', 'Compare AC with M[addr] (flags only)'],
        ['PWR  addr', 'AC <- AC ^ M[addr]',     '',          ''],
    ],
    col_widths=[3.0, 4.8, 3.0, 4.7],
    left_cols=[0, 1, 2, 3]
)

_sp(doc, 5)
_h2(doc, 'Register-Reference Instructions (RRI) and Directives')
_sp(doc, 3)

_table(doc,
    ['RRI', 'Operation', 'Directive', 'Meaning'],
    [
        ['CLA', 'AC <- 0  (clear)',        'ORG  n', 'Set the location counter to address n'],
        ['CLE', 'E <- 0  (clear carry)',   'DEC  n', 'Store the decimal integer n as a data word'],
        ['CMA', 'AC <- NOT AC',            'HEX  n', 'Store the hexadecimal value n as a data word'],
        ['CME', 'E <- NOT E',              'END',    'End of program — assembler stops here'],
        ['INC', 'AC <- AC + 1',            '',       ''],
        ['CIR', 'Rotate AC and E right',   '',       ''],
        ['CIL', 'Rotate AC and E left',    '',       ''],
        ['HLT', 'Stop execution',          '',       ''],
    ],
    col_widths=[1.8, 4.2, 2.6, 6.9],
    left_cols=[0, 1, 2, 3]
)
_sp(doc, 4)

_note(doc,
    'RRI instructions stand alone — no operand, just the mnemonic on its own line. '
    'CLA, HLT, INC — all by themselves. For indirect MRI:  LDA  I  PTR  tells the '
    'CPU to fetch M[M[PTR]] instead of M[PTR].')

# ═════════════════════════════════════════════════════════════
#  PAGE 4  —  Walkthrough  ·  Common Issues
# ═════════════════════════════════════════════════════════════

_h1(doc, '6.   Step-by-Step Walkthrough')

_body(doc,
    'When the simulator opens, a subtraction program is already sitting in the editor — '
    'it computes 5 minus 3 using two\'s complement. Trace through it step by step the '
    'first time. Takes maybe two minutes, and by the end you\'ll have seen the whole '
    'cycle: assemble, execute, read result from memory.',
    indent=False)

_sp(doc, 3)
_table(doc,
    ['Step', 'Action', 'What to observe'],
    [
        ['1', 'Click  ASSEMBLE & LOAD',
         'Status message below the button shows words assembled. Memory view jumps to address 000, instructions appear with disassembly.'],
        ['2', 'Click  STEP  once',
         'LDA SUB executes. AC changes from 0000 to 0003 and flashes briefly. PC moves to 001.'],
        ['3', 'Click  STEP  again',
         'CMA runs. AC flips to FFFC (bitwise complement of 3). Check the Execution Log on the right.'],
        ['4', 'Click  STEP  again',
         'INC adds 1, giving FFFD. That is -3 in 16-bit two\'s complement. Negation done.'],
        ['5', 'Click  STEP  again',
         'ADD MIN adds 5 to -3. AC becomes 0002.'],
        ['6', 'Click  STEP  twice more',
         'STA DIF stores the result. HLT halts the CPU. Status turns red (HALTED), cycle counter reads 6.'],
        ['7', 'Scroll memory to address 009',
         'HEX column for the DIF row shows 0002. That\'s the answer: 5 - 3 = 2.'],
    ],
    col_widths=[0.8, 3.3, 11.4],
    left_cols=[1, 2]
)

_sp(doc, 5)
_h1(doc, '7.   Common Issues')

_sp(doc, 3)
_table(doc,
    ['Problem', 'Most likely cause', 'Fix'],
    [
        ['"Undefined label" error',
         'Label used in an instruction does not match any declaration.',
         'Hunt for typos. Every label used as an operand needs a matching comma declaration somewhere — e.g.  RES,  HEX  0.'],
        ['Program runs forever',
         'HLT is missing or the PC is jumping past it.',
         'Add HLT at the end of your main code. Use STEP to trace where PC goes after the last instruction.'],
        ['Wrong result in AC',
         'Data word has wrong value, or addressing mode confused.',
         'Step through and read AC after each instruction. Cross-check DEC / HEX values against what you intended.'],
        ['Memory does not scroll after Assemble',
         'Window slow to redraw on some machines.',
         'Click GOTO PC in the memory toolbar. It scrolls the table to wherever PC is pointing.'],
        ['EXE blocked by Windows',
         'Unsigned executable flagged as unrecognized.',
         'Right-click the EXE, open Properties, tick Unblock at the bottom, click OK, run again.'],
    ],
    col_widths=[3.2, 4.0, 8.3],
    left_cols=[0, 1, 2]
)

_sp(doc, 6)

# ─────────────────────────────────────────────────────────────
doc.save(OUT)
print(f'Manual written: {OUT}')