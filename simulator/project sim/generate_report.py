"""
Generates the CE-222 COAL Project report as a Word (.docx) file.
Run:  python generate_report.py
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.section import WD_HEADER_FOOTER
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "CE222_COAL_Project_Report.docx")

NAVY   = RGBColor(0x1C, 0x35, 0x57)
DARK   = RGBColor(0x22, 0x22, 0x22)
GREY   = RGBColor(0x55, 0x55, 0x55)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

# ─────────────────────────────────────────────────────────────
#  Low-level XML helpers
# ─────────────────────────────────────────────────────────────
def set_cell_bg(cell, hex_color):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    tcPr.append(shd)

def set_para_border(para, color='CCCCCC'):
    """Add a thin bottom border under a paragraph (used for horizontal rules)."""
    pPr  = para._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bot  = OxmlElement('w:bottom')
    bot.set(qn('w:val'),   'single')
    bot.set(qn('w:sz'),    '6')
    bot.set(qn('w:space'), '1')
    bot.set(qn('w:color'), color)
    pBdr.append(bot)
    pPr.append(pBdr)

def add_page_number(run):
    """Embed an auto page-number field into an existing run's parent paragraph."""
    fld  = OxmlElement('w:fldChar')
    fld.set(qn('w:fldCharType'), 'begin')
    run._r.append(fld)
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' PAGE '
    run._r.append(instr)
    fld2 = OxmlElement('w:fldChar')
    fld2.set(qn('w:fldCharType'), 'end')
    run._r.append(fld2)

def shade_para(para, hex_fill='F2F2F2'):
    """Apply a paragraph shading (background colour) — used for code blocks."""
    pPr = para._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_fill)
    pPr.append(shd)

def set_col_width(table, col_idx, width_cm):
    for row in table.rows:
        row.cells[col_idx].width = Cm(width_cm)

# ─────────────────────────────────────────────────────────────
#  Content helpers
# ─────────────────────────────────────────────────────────────
def body_para(doc, text, first_line_indent=True):
    """Standard justified body paragraph with optional first-line indent."""
    p   = doc.add_paragraph()
    fmt = p.paragraph_format
    fmt.alignment        = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt.space_after      = Pt(8)
    fmt.space_before     = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    fmt.line_spacing      = 1.15
    if first_line_indent:
        fmt.first_line_indent = Cm(0.75)
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.name = 'Calibri'
    return p

def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # Ensure heading font is set cleanly
    for run in p.runs:
        run.font.name = 'Calibri'
        if level == 1:
            run.font.color.rgb = NAVY
    return p

def add_code(doc, text):
    """Monospaced shaded code block with a left border feel."""
    first = True
    for line in text.strip().splitlines():
        p   = doc.add_paragraph(style='No Spacing')
        fmt = p.paragraph_format
        fmt.left_indent   = Cm(0.8)
        fmt.right_indent  = Cm(0.4)
        fmt.space_after   = Pt(0)
        fmt.space_before  = Pt(2) if first else Pt(0)
        shade_para(p, 'F0F0F0')
        run = p.add_run(line if line.strip() else ' ')
        run.font.name  = 'Courier New'
        run.font.size  = Pt(9)
        run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
        first = False
    # Small gap after the block
    gap = doc.add_paragraph()
    gap.paragraph_format.space_after  = Pt(2)
    gap.paragraph_format.space_before = Pt(0)

def make_table(doc, headers, rows, col_widths=None, header_color='1C3557',
               left_align_cols=None):
    """Styled table with dark header row and alternating row shading."""
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style     = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    hdr_row = tbl.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.text = h
        r = cell.paragraphs[0].runs[0]
        r.bold            = True
        r.font.color.rgb  = WHITE
        r.font.size       = Pt(10)
        r.font.name       = 'Calibri'
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_bg(cell, header_color)

    left_align_cols = left_align_cols or []
    for ri, row_data in enumerate(rows):
        tr = tbl.rows[ri + 1]
        for ci, val in enumerate(row_data):
            cell = tr.cells[ci]
            cell.text = str(val)
            r = cell.paragraphs[0].runs[0]
            r.font.size = Pt(10)
            r.font.name = 'Calibri'
            align = (WD_ALIGN_PARAGRAPH.LEFT
                     if ci in left_align_cols
                     else WD_ALIGN_PARAGRAPH.CENTER)
            cell.paragraphs[0].alignment = align
            if ri % 2 == 1:
                set_cell_bg(cell, 'EBF0F7')

    if col_widths:
        for ci, w in enumerate(col_widths):
            set_col_width(tbl, ci, w)

    return tbl

def rule(doc, color='1C3557'):
    """Horizontal rule."""
    p = doc.add_paragraph()
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.space_before = Pt(4)
    set_para_border(p, color)
    return p

# ─────────────────────────────────────────────────────────────
#  Document & section setup
# ─────────────────────────────────────────────────────────────
doc = Document()

sec = doc.sections[0]
sec.page_width    = Cm(21.0)
sec.page_height   = Cm(29.7)
sec.left_margin   = Cm(3.0)
sec.right_margin  = Cm(2.5)
sec.top_margin    = Cm(2.54)
sec.bottom_margin = Cm(2.54)

# Base paragraph style
normal = doc.styles['Normal']
normal.font.name  = 'Calibri'
normal.font.size  = Pt(11)
normal.paragraph_format.space_after = Pt(8)

# ─────────────────────────────────────────────────────────────
#  COVER PAGE
# ─────────────────────────────────────────────────────────────
for _ in range(5):
    doc.add_paragraph()

# University / Institute line
inst_p = doc.add_paragraph()
inst_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = inst_p.add_run('Ghulam Ishaq Khan Institute of Engineering Sciences and Technology')
r.font.size  = Pt(12)
r.font.name  = 'Calibri'
r.font.color.rgb = GREY

dept_p = doc.add_paragraph()
dept_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = dept_p.add_run('Faculty of Computer Science and Engineering')
r.font.size  = Pt(11)
r.font.name  = 'Calibri'
r.font.color.rgb = GREY

rule(doc, '1C3557')

doc.add_paragraph()

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title_p.add_run('16-Bit Processor Simulator')
r.bold           = True
r.font.size      = Pt(28)
r.font.name      = 'Calibri'
r.font.color.rgb = NAVY

sub_p = doc.add_paragraph()
sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub_p.add_run('Design, Implementation, and Testing')
r.italic         = True
r.font.size      = Pt(14)
r.font.name      = 'Calibri'
r.font.color.rgb = GREY

doc.add_paragraph()
rule(doc, '1C3557')
doc.add_paragraph()

for _ in range(3):
    doc.add_paragraph()

details = [
    ('Course Code',     'CE-222 — Computer Organization and Assembly Language'),
    ('Section',         'E'),
    ('Submitted To',    'Course Instructor'),
    ('Department',      'Faculty of Computer Science and Engineering'),
    ('Session',         'Spring 2026'),
]
for label, value in details:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f'{label}:   ')
    r1.bold          = True
    r1.font.size     = Pt(11)
    r1.font.name     = 'Calibri'
    r1.font.color.rgb = NAVY
    r2 = p.add_run(value)
    r2.font.size = Pt(11)
    r2.font.name = 'Calibri'

doc.add_page_break()

# ─────────────────────────────────────────────────────────────
#  HEADER & FOOTER  (applied to all sections after cover)
# ─────────────────────────────────────────────────────────────
# Add a new section so cover page has no header/footer
new_sec = doc.add_section()
new_sec.left_margin   = Cm(3.0)
new_sec.right_margin  = Cm(2.5)
new_sec.top_margin    = Cm(2.54)
new_sec.bottom_margin = Cm(2.54)
new_sec.header_distance = Cm(1.27)
new_sec.footer_distance = Cm(1.27)

header = new_sec.header
header.is_linked_to_previous = False
h_para = header.paragraphs[0]
h_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
h_run = h_para.add_run('16-Bit Processor Simulator  |  CE-222 COAL')
h_run.font.size      = Pt(9)
h_run.font.name      = 'Calibri'
h_run.font.color.rgb = GREY
h_run.italic         = True
set_para_border(h_para, 'AAAAAA')

footer = new_sec.footer
footer.is_linked_to_previous = False
f_para = footer.paragraphs[0]
f_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
f_run = f_para.add_run('Page ')
f_run.font.size = Pt(9)
f_run.font.name = 'Calibri'
f_run.font.color.rgb = GREY
add_page_number(f_run)
r2 = f_para.add_run('  |  FCSE, GIKI')
r2.font.size      = Pt(9)
r2.font.name      = 'Calibri'
r2.font.color.rgb = GREY

# ─────────────────────────────────────────────────────────────
#  TABLE OF CONTENTS
# ─────────────────────────────────────────────────────────────
add_heading(doc, 'Table of Contents', 1)
rule(doc)

toc_items = [
    ('1.',  'Introduction',               '3'),
    ('2.',  'Processor Architecture',     '3'),
    ('3.',  'Instruction Set Architecture', '4'),
    ('4.',  'Addressing Modes',           '5'),
    ('5.',  'Two-Pass Assembler',         '6'),
    ('6.',  'Graphical User Interface',   '7'),
    ('7.',  'Example Programs',           '8'),
    ('8.',  'Fetch-Decode-Execute Cycle', '10'),
    ('9.',  'Testing and Verification',   '11'),
    ('10.', 'Conclusion',                 '12'),
]
for num, title, page in toc_items:
    p = doc.add_paragraph(style='No Spacing')
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(14), WD_ALIGN_PARAGRAPH.RIGHT)
    r1 = p.add_run(f'  {num}   {title}')
    r1.font.size = Pt(11)
    r1.font.name = 'Calibri'
    r2 = p.add_run(f'\t{page}')
    r2.font.size = Pt(11)
    r2.font.name = 'Calibri'

doc.add_page_break()

# ─────────────────────────────────────────────────────────────
#  1.  INTRODUCTION
# ─────────────────────────────────────────────────────────────
add_heading(doc, '1.   Introduction', 1)
rule(doc)

body_para(doc,
    'Building a processor simulator from scratch is one of those exercises that '
    'sounds straightforward on paper but quickly reveals just how many moving parts '
    'a real CPU juggles every clock cycle. This report documents the complete design '
    'and implementation of a 16-bit processor simulator developed for the CE-222 '
    'Computer Organization and Assembly Language course at FCSE, GIKI. The simulator '
    'is modelled after the Mano Machine architecture introduced in the course textbook, '
    'with a number of practical extensions added to make it more useful as a teaching tool.')

body_para(doc,
    'The project is written entirely in Python and is organized around three independent '
    'components that communicate through well-defined interfaces: a processor core that '
    'simulates the fetch-decode-execute cycle, a two-pass assembler that converts Mano '
    'Machine assembly source into machine words, and a graphical interface that lets the '
    'user watch the processor run in real time. Together, these three pieces produce a '
    'working environment where assembly programs can be written, assembled, loaded into '
    'memory, and stepped through instruction by instruction — all without leaving the '
    'application window.')

body_para(doc,
    'One deliberate design decision was to keep the instruction set close to the '
    'textbook specification. Instructions like BSA, ISZ, and the full set of '
    'register-reference operations are all present and behave exactly as described '
    'in Mano\'s book. A few arithmetic extensions — multiplication, division, modulo, '
    'and exponentiation — were added on top of the base set because the project '
    'specification required them. The assembler was then extended to handle both the '
    'classic Mano comma-label syntax and a more modern colon-label style, so existing '
    'textbook programs can be typed in without any modification.')

# ─────────────────────────────────────────────────────────────
#  2.  PROCESSOR ARCHITECTURE
# ─────────────────────────────────────────────────────────────
add_heading(doc, '2.   Processor Architecture', 1)
rule(doc)

body_para(doc,
    'The processor uses a 16-bit word size throughout — instructions, data values, '
    'and memory words are all 16 bits wide. Memory is organized as 1024 words, '
    'addressed by a 10-bit field, giving an address range of 0x000 to 0x3FF. '
    'This is deliberately compact; the constraint forces students to think carefully '
    'about where code and data are placed and how the ORG directive moves the '
    'location counter between regions.')

add_heading(doc, '2.1   Registers', 2)

body_para(doc,
    'Seven internal registers are present. Five of them are 16 bits wide and take '
    'part in the main instruction cycle; the remaining two are 8-bit I/O registers '
    'that sit at the boundary between the processor and its peripheral devices.',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Register', 'Width', 'Full Name', 'Role During Execution'],
    [
        ('PC',   '10-bit', 'Program Counter',      'Always points to the next instruction to be fetched; incremented after each fetch'),
        ('AR',   '10-bit', 'Address Register',     'Holds the effective address calculated during the decode phase'),
        ('IR',   '16-bit', 'Instruction Register', 'Latches the raw instruction word retrieved from memory'),
        ('DR',   '16-bit', 'Data Register',        'Buffers the memory operand once it has been read; feeds into the ALU'),
        ('AC',   '16-bit', 'Accumulator',          'Central working register; both source and destination for nearly all arithmetic and logic operations'),
        ('INPR', ' 8-bit', 'Input Register',       'Captures one byte from the input device; the INP instruction moves it into AC[7:0]'),
        ('OUTR', ' 8-bit', 'Output Register',      'Holds one byte waiting to be sent to the output device; loaded by OUT'),
    ],
    col_widths=[1.8, 1.5, 3.2, 8.0],
    left_align_cols=[2, 3])

doc.add_paragraph()
add_heading(doc, '2.2   Status Flags', 2)

body_para(doc,
    'Eight single-bit flags track conditions that arise during instruction execution. '
    'The first four relate directly to the ALU; the remaining four support the '
    'interrupt and I/O subsystem.',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Flag', 'Name', 'Description'],
    [
        ('E',   'Carry / Extend',    'Carries out of bit 15 during addition, or borrows during subtraction; also participates in the circular shift instructions CIR and CIL'),
        ('L',   'Less-Than',         'Set by a CMP instruction when AC is arithmetically less than the operand'),
        ('G',   'Greater-Than',      'Set by CMP when AC is greater than the operand'),
        ('EQ',  'Equal',             'Set by CMP when AC and the operand are identical; L, G, and EQ are mutually exclusive'),
        ('FGI', 'Input Ready',       'Raised by the input device when a new character is sitting in INPR and waiting to be read'),
        ('FGO', 'Output Ready',      'Raised when OUTR has been consumed and the output device is ready for the next byte'),
        ('IEN', 'Interrupt Enable',  'Global interrupt on/off switch; ION and IOF instructions control this bit'),
        ('R',   'Interrupt Request', 'Set when an interrupt has been accepted; cleared when the service routine returns'),
    ],
    col_widths=[1.4, 2.6, 10.5],
    left_align_cols=[1, 2])

doc.add_paragraph()
add_heading(doc, '2.3   Memory Organisation', 2)

body_para(doc,
    'All 1024 memory words are zero-initialised when the simulator starts. '
    'Programs are loaded by the assembler starting at address 0, though the ORG '
    'directive can place any section of code or data at any address in the valid '
    'range. In practice, a typical program uses the low addresses for instructions '
    'and reserves a block at a higher address — say ORG 100 or ORG 512 — for data '
    'variables and result storage. This mirrors exactly how the Mano Machine programs '
    'in the textbook are structured.')

# ─────────────────────────────────────────────────────────────
#  3.  INSTRUCTION SET ARCHITECTURE
# ─────────────────────────────────────────────────────────────
add_heading(doc, '3.   Instruction Set Architecture', 1)
rule(doc)

body_para(doc,
    'Every machine word that sits in memory is 16 bits wide. When the processor '
    'fetches a word and treats it as an instruction, it reads three distinct fields '
    'that collectively tell it what to do and how to find the operand it needs.')

add_heading(doc, '3.1   Instruction Format', 2)

body_para(doc,
    'The 16 bits are split into three fields as shown in the table below. '
    'The two most-significant bits select the addressing mode; the next four '
    'bits are the opcode; and the remaining ten bits carry the operand — '
    'either a memory address, an immediate constant, or a bitmask, depending '
    'on the instruction type.',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Bit Range', 'Field', 'Width', 'Meaning'],
    [
        ('[15 : 14]', 'Mode',    '2 bits',  'Selects the addressing mode: 00 = Immediate, 01 = Direct, 10 = Indirect, 11 = I/O'),
        ('[13 : 10]', 'Opcode',  '4 bits',  'Identifies the operation; 0x0 through 0xE are memory-reference opcodes; 0xF selects register-reference or I/O'),
        ('[ 9 :  0]', 'Operand', '10 bits', 'A 10-bit memory address, a literal value up to 1023, or a bitmask for register-reference instructions'),
    ],
    col_widths=[2.2, 2.0, 2.0, 8.3],
    left_align_cols=[3])

doc.add_paragraph()
body_para(doc,
    'This encoding is compact by design. Fifteen distinct operations fit into four '
    'opcode bits (0x0 through 0xE), and opcode 0xF is reserved for the two '
    'special instruction classes — register-reference and I/O — which are '
    'distinguished from each other by looking at the mode field. A mode of 00 '
    'with opcode 0xF means a register-reference instruction; a mode of 11 with '
    'opcode 0xF means an I/O instruction. In both cases the 10-bit operand '
    'acts as a bitmask rather than an address, so several micro-operations can '
    'be packed into a single instruction word.')

# ─────────────────────────────────────────────────────────────
#  4.  ADDRESSING MODES
# ─────────────────────────────────────────────────────────────
add_heading(doc, '4.   Addressing Modes', 1)
rule(doc)

body_para(doc,
    'The two mode bits embedded in every instruction determine where the processor '
    'looks for its operand. Getting this right was one of the more careful parts '
    'of the implementation, because the three modes have meaningfully different '
    'timing — immediate costs no memory reads, direct costs one, and indirect '
    'costs two.')
doc.add_paragraph()

make_table(doc,
    ['Mode Bits', 'Mode Name', 'Assembly Syntax', 'How the Operand is Resolved'],
    [
        ('00', 'Immediate', 'LDA #42',    'The 10-bit operand field itself is the value; no memory access is performed at all'),
        ('01', 'Direct',    'LDA ADDR',   'The 10-bit field is treated as an address; the processor reads M[address] to get the operand'),
        ('10', 'Indirect',  'LDA I ADDR', 'The field holds the address of a pointer word; the processor reads M[address] to get an address, then reads M[that address] for the actual operand'),
    ],
    col_widths=[2.0, 2.4, 2.5, 7.6],
    left_align_cols=[3])

doc.add_paragraph()
body_para(doc,
    'Immediate mode is deliberately restricted — it cannot be used with STA, BUN, '
    'BSA, or ISZ. The reason is intuitive: storing a value requires a destination '
    'address, and branching requires a target address; there is no sensible '
    'interpretation of a literal value in those contexts. The assembler enforces '
    'this restriction and reports an error if an immediate operand is attempted '
    'on one of those four instructions.')

body_para(doc,
    'Indirect mode is the most flexible but also the most easily misunderstood. '
    'The pointer word — the intermediate value at M[address] — must contain a '
    'valid address within the 0x000 to 0x3FF range. A common use is building '
    'a subroutine return mechanism: the BSA instruction stores the return address '
    'at a known location (the first word of the subroutine), and BUN I SUBNAME '
    'later reads that stored address and branches to it, effectively returning '
    'to the caller.')

body_para(doc, 'The short program below exercises all three modes in sequence:',
          first_line_indent=False)

add_code(doc, """\
        ORG  0
        LDA  #42        / IMMEDIATE — AC = 42, no memory read
        LDA  DATA       / DIRECT    — AC = M[DATA] = 25
        LDA  I  PTR     / INDIRECT  — AC = M[M[PTR]] = M[DATA] = 25
        HLT
DATA,   DEC  25         / value = 25
PTR,    DEC  5          / pointer -> DATA at address 5
        END""")

# ─────────────────────────────────────────────────────────────
#  5.  TWO-PASS ASSEMBLER
# ─────────────────────────────────────────────────────────────
add_heading(doc, '5.   Two-Pass Assembler', 1)
rule(doc)

body_para(doc,
    'Translating assembly source into machine words is trickier than it first '
    'appears, mainly because of forward references. A branch instruction near '
    'the start of a program might jump to a label that is defined twenty lines '
    'later. At the point the branch is encountered, the assembler does not yet '
    'know what address that label will occupy. The classic solution — and the one '
    'used here — is to make two passes through the source.')

add_heading(doc, '5.1   Pass 1 — Symbol Collection', 2)

body_para(doc,
    'The first pass does not produce any machine code. Its only job is to walk '
    'through every line, track how many words each statement occupies, and record '
    'the address of every label it encounters into a symbol table. By the time '
    'pass 1 finishes, every label in the program is mapped to a concrete address, '
    'regardless of where in the file it appeared.')

body_para(doc,
    'Comment stripping happens first: anything from a semicolon or forward-slash '
    'to the end of the line is discarded. Both delimiter characters are supported '
    'so that textbook programs (which use "/") and modern style (which tends to '
    'use ";") can coexist in the same file. After that, the pass looks for label '
    'prefixes in both supported formats — a trailing comma for Mano style '
    '(e.g. MIN,) and a trailing colon for modern style (e.g. LOOP:) — and stores '
    'the result in the symbol table. ORG directives jump the location counter '
    'to a specified address without emitting a word; all other statements advance '
    'the counter by one.')

add_heading(doc, '5.2   Pass 2 — Code Generation', 2)

body_para(doc,
    'The second pass encodes each instruction into a 16-bit word. For a '
    'memory-reference instruction the assembler combines the two mode bits, '
    'the four-bit opcode, and the resolved 10-bit operand. Label references '
    'are looked up in the symbol table; numeric literals are parsed directly. '
    'If a label is referenced but was never defined, or if an illegal addressing '
    'mode is used, the error is reported with the line number so the programmer '
    'can find it quickly.')

add_heading(doc, '5.3   Dual Syntax Support', 2)

body_para(doc,
    'A deliberate goal of the assembler was to accept programs written in either '
    'the textbook\'s Mano style or a more modern notation without requiring the '
    'programmer to choose one and stick to it. Both styles can even appear in the '
    'same file. The table below shows the main syntactic differences:',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Feature', 'Modern Notation', 'Mano Textbook Notation'],
    [
        ('Label definition',  'LOOP:',        'LOOP,'),
        ('Indirect operand',  'LDA [ADDR]',   'LDA I ADDR'),
        ('Comment character', '; comment',    '/ comment'),
        ('Decimal data',      'DAT 5',        'MIN,  DEC  5'),
        ('Hexadecimal data',  'DAT 0x1A',     'DIF,  HEX  1A'),
        ('Origin directive',  'ORG 0x100',    'ORG  256'),
        ('Program end',       '(implicit)',   'END'),
    ],
    col_widths=[3.5, 4.0, 6.5],
    left_align_cols=[1, 2])

doc.add_paragraph()
add_heading(doc, '5.4   Assembler Directives', 2)

body_para(doc,
    'Five assembler directives control the translation process without '
    'themselves producing executable instructions:',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Directive', 'Argument', 'Effect'],
    [
        ('ORG', 'address',    'Moves the location counter to the specified address; accepts decimal or hex (0x...) values'),
        ('DEC', 'integer',    'Allocates one word and stores the given decimal integer; two\'s complement is applied to negative values'),
        ('HEX', 'hex value',  'Allocates one word and stores the given hexadecimal value (no 0x prefix needed in Mano style)'),
        ('DAT', 'value',      'General-purpose data word; equivalent to DEC for plain numbers, or HEX if the value starts with 0x'),
        ('END', '—',          'Terminates assembly; any lines below this directive are completely ignored'),
    ],
    col_widths=[1.8, 2.4, 10.3],
    left_align_cols=[2])

# ─────────────────────────────────────────────────────────────
#  6.  GRAPHICAL USER INTERFACE
# ─────────────────────────────────────────────────────────────
doc.add_paragraph()
add_heading(doc, '6.   Graphical User Interface', 1)
rule(doc)

body_para(doc,
    'The simulator ships as a standalone Windows executable that opens a '
    'desktop window divided into three vertical panels. No installation is '
    'required — the executable bundles the Python runtime, the tkinter GUI '
    'library, and all the example programs into a single file. The interface '
    'is deliberately laid out so that the three main activities — writing code, '
    'watching memory, and monitoring registers — are all visible at the same time '
    'without switching between views.')

add_heading(doc, '6.1   Left Panel — Code Editor', 2)

body_para(doc,
    'The left panel is a syntax-highlighting assembly editor with a line-number '
    'gutter. As the programmer types, each token category receives a distinct '
    'colour: memory-reference mnemonics appear in amber, register-reference '
    'instructions in cyan, directives in red, label names in green, and comments '
    'in grey. The indirect flag I is highlighted separately in orange to make it '
    'visually obvious when indirect addressing is being used.')

body_para(doc,
    'Above the editor are three file-management buttons — LOAD FILE, SAVE FILE, '
    'and EXAMPLES. The Examples dialog presents five ready-to-run programs that '
    'cover subtraction, the Fibonacci sequence, ALU operations, addressing modes, '
    'and BSA subroutine calls. Clicking one replaces the editor content and '
    'syntax-highlights the new code immediately. Below the editor, '
    'the ASSEMBLE & LOAD button runs the two-pass assembler and, on success, '
    'loads the resulting machine words into processor memory and scrolls the '
    'memory view to the first instruction.')

add_heading(doc, '6.2   Centre Panel — Memory View', 2)

body_para(doc,
    'The central panel shows the processor\'s 1024-word memory as a scrollable '
    'table. By default, only addresses that contain non-zero values or that have '
    'a corresponding source line are shown, which keeps the display clean for '
    'typical programs. Checking the ALL WORDS box reveals every address.',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Column', 'What It Shows'],
    [
        ('ADDR',        'Hexadecimal address; the row at the current PC is prefixed with the arrow character ► and highlighted in blue'),
        ('HEX',         'The 16-bit memory word in four hexadecimal digits'),
        ('BINARY',      'The same word in binary, formatted with spaces between the mode field, the opcode, and the operand for readability'),
        ('DISASSEMBLY', 'The word decoded back to its mnemonic form by the built-in disassembler'),
        ('SOURCE',      'The original assembly source line — directly from the editor — that produced this particular word'),
    ],
    col_widths=[2.8, 11.7],
    left_align_cols=[0, 1])

doc.add_paragraph()
body_para(doc,
    'After assembly the memory view scrolls automatically to address 0. '
    'During stepped or continuous execution the highlighted row tracks the '
    'program counter without rebuilding the entire table on every step — '
    'only the two affected rows (the one the PC just left and the one it moved '
    'to) are updated, which keeps the display responsive even at higher execution '
    'speeds. Double-clicking any row opens a small dialog that lets the user '
    'modify the word at that address directly, which is useful for experimenting '
    'with data values without reassembling.')

add_heading(doc, '6.3   Right Panel — Registers and Execution Log', 2)

body_para(doc,
    'The right panel occupies two areas stacked vertically. The upper portion '
    'is the CPU register display, showing PC, AR, IR, DR, AC, INPR, and OUTR. '
    'Each register is presented in three formats side by side: hexadecimal '
    '(in amber, the most prominent), decimal, and binary. When a register\'s '
    'value changes between two consecutive steps, its hexadecimal box briefly '
    'flashes green before returning to amber — a small detail that makes it '
    'much easier to spot which registers were affected by the last instruction.')

body_para(doc,
    'The lower portion is the execution log, a scrolling text area that records '
    'a plain-language description of every instruction the processor has executed. '
    'Log entries are colour-coded by instruction type to make patterns visible '
    'at a glance. The log is capped at 600 entries and trims itself automatically, '
    'so long-running programs do not exhaust memory.')

add_heading(doc, '6.4   Bottom Bar — Execution Controls', 2)

body_para(doc,
    'Four buttons at the bottom of the window control how the processor runs.',
    first_line_indent=False)
doc.add_paragraph()

make_table(doc,
    ['Button', 'Behaviour'],
    [
        ('RUN',   'Launches a background thread that steps the processor continuously until it executes HLT or the user presses STOP. The GUI remains responsive throughout.'),
        ('STEP',  'Executes exactly one instruction, then updates the register display, the memory view, and the log before returning control to the user.'),
        ('STOP',  'Signals the background thread to halt after the current instruction completes. The processor state at that point is fully visible.'),
        ('RESET', 'Clears all registers back to zero and reloads the last assembled program into memory. The memory contents themselves are not erased.'),
    ],
    col_widths=[2.0, 12.5],
    left_align_cols=[1])

doc.add_paragraph()
body_para(doc,
    'The large hexadecimal display at the right end of the bottom bar shows the '
    'current program counter value at all times, even during continuous execution. '
    'The title bar carries a status indicator — a small coloured dot — that '
    'switches between IDLE and RUNNING, and a cycle counter that accumulates '
    'across the lifetime of the current program run.')

# ─────────────────────────────────────────────────────────────
#  7.  EXAMPLE PROGRAMS
# ─────────────────────────────────────────────────────────────
add_heading(doc, '7.   Example Programs', 1)
rule(doc)

body_para(doc,
    'Five complete programs are shipped with the simulator. They were chosen to '
    'cover the main programming techniques relevant to the course: basic data '
    'manipulation, arithmetic, sequential computation, addressing strategies, '
    'and subroutine linkage. All five use the Mano comma-label syntax and '
    'forward-slash comments.')

add_heading(doc, '7.1   Subtraction Using Two\'s Complement', 2)

body_para(doc,
    'This is the program that loads by default when the simulator opens. '
    'It computes DIF = MIN − SUB = 5 − 3 using the standard two\'s complement '
    'negation trick: complement the subtrahend and add one to negate it, '
    'then add the minuend. The result 2 ends up stored in DIF.',
    first_line_indent=False)

add_code(doc, """\
        ORG  0          / DIF = MIN - SUB  (result = 2)
        LDA  SUB        / load subtrahend into AC
        CMA             / complement AC (bitwise NOT)
        INC             / add 1  ->  AC = two's complement of SUB
        ADD  MIN        / AC = MIN - SUB = 5 - 3 = 2
        STA  DIF        / store result
        HLT
MIN,    DEC  5          / minuend
SUB,    DEC  3          / subtrahend
DIF,    HEX  0          / result stored here after HLT
        END""")

add_heading(doc, '7.2   Fibonacci Sequence', 2)

body_para(doc,
    'Computes F(0) through F(4) — the values 0, 1, 1, 2, 3 — and stores '
    'each result at a labelled location starting at address 100. The approach '
    'is deliberately unrolled rather than looped, which makes each step '
    'individually visible in the memory view during single-step execution.',
    first_line_indent=False)

add_code(doc, """\
        ORG  0
        CLA             / F(0) = 0
        STA  F0
        LDA  ONE        / F(1) = 1
        STA  F1
        LDA  F0
        ADD  F1
        STA  F2         / F(2) = F(0) + F(1) = 1
        LDA  F1
        ADD  F2
        STA  F3         / F(3) = F(1) + F(2) = 2
        LDA  F2
        ADD  F3
        STA  F4         / F(4) = F(2) + F(3) = 3
        HLT
ONE,    DEC  1
        ORG  100
F0,     DEC  0  /  ...  F4, DEC  0
        END""")

add_heading(doc, '7.3   ALU Operations', 2)

body_para(doc,
    'This program exercises all ten arithmetic and logic operations in sequence: '
    'ADD, SUB, MUL, DIV, MOD, PWR, AND, OR, XOR, and CMP. Every operand pair '
    'is stored under a named label rather than passed as an immediate value, '
    'which keeps the instruction stream short and makes the data easy to spot '
    'in the memory view. Results accumulate in a separate block starting at '
    'address 512. Running this program and then scrolling the memory view to '
    '0x200 gives a clear snapshot of all ten computed values at once.')

add_heading(doc, '7.4   Addressing Modes Demonstration', 2)

body_para(doc,
    'A short program that performs three successive loads, one in each '
    'addressing mode, and stores each result at a named location. '
    'Immediate mode loads the literal value 42 directly from the instruction. '
    'Direct mode fetches the value 25 sitting at the label DATA. '
    'Indirect mode goes through a pointer word (PTR) whose value is the address '
    'of the target, retrieving 99 via a two-level memory access. '
    'Stepping through this program one instruction at a time while watching '
    'the AC register update is a concise demonstration of how the three modes differ.')

add_heading(doc, '7.5   Subroutine Call with BSA', 2)

body_para(doc,
    'Demonstrates the branch-and-save-address mechanism that the Mano Machine '
    'uses for subroutine calls. The main program loads the value 5 into the '
    'accumulator, then calls the ADD10 subroutine. BSA writes the return address '
    'into the first word of the subroutine (the slot labelled ADD10), then jumps '
    'to ADD10+1 where the subroutine body begins. After adding 10, the subroutine '
    'returns using an indirect branch through the ADD10 slot, which now holds '
    'the return address. The final result 15 is then stored in RES.',
    first_line_indent=False)

add_code(doc, """\
        ORG  0
        LDA  VAL        / AC = 5
        BSA  ADD10      / save return address at ADD10; jump to ADD10+1
        STA  RES        / AC = 15; store result
        HLT
VAL,    DEC  5          / input value
RES,    DEC  0          / result stored here
ADD10,  HEX  0          / return address slot  (written by BSA)
        ADD  TEN        / AC = AC + 10
        BUN  I  ADD10   / indirect return through the slot
TEN,    DEC  10
        END""")

# ─────────────────────────────────────────────────────────────
#  8.  FETCH-DECODE-EXECUTE CYCLE
# ─────────────────────────────────────────────────────────────
doc.add_paragraph()
add_heading(doc, '8.   Fetch-Decode-Execute Cycle', 1)
rule(doc)

body_para(doc,
    'Every call to the processor\'s step() method carries the processor through '
    'one complete instruction cycle. The cycle is the same regardless of which '
    'instruction is being executed — what changes is only what happens during '
    'the execute phase at the end.')

add_heading(doc, '8.1   Fetch', 2)

body_para(doc,
    'The processor reads the memory word at the address currently held in PC '
    'and latches it into IR. PC is then incremented so it points to the word '
    'immediately after the one just fetched. At this point the processor has '
    'the raw 16-bit instruction in hand but has not yet looked at what it means.',
    first_line_indent=False)

add_code(doc, """\
IR  <-  M[PC]
PC  <-  PC + 1""")

add_heading(doc, '8.2   Decode', 2)

body_para(doc,
    'The three fields of IR are separated. The mode bits go to the control '
    'logic, the opcode selects which operation will run, and the 10-bit operand '
    'is loaded into AR. No memory access happens during decode; that waits '
    'for the execute phase.',
    first_line_indent=False)

add_code(doc, """\
mode    <-  IR[15:14]
opcode  <-  IR[13:10]
AR      <-  IR[9:0]""")

add_heading(doc, '8.3   Execute', 2)

body_para(doc,
    'What happens during execution depends on the instruction type. For a '
    'memory-reference instruction the addressing mode is resolved first, before '
    'the actual operation runs:',
    first_line_indent=False)

add_code(doc, """\
if mode == IMMEDIATE :  DR  <-  AR            (value is in the instruction)
if mode == DIRECT    :  DR  <-  M[AR]         (one memory read)
if mode == INDIRECT  :  AR  <-  M[AR]         (fetch pointer)
                        DR  <-  M[AR]         (fetch operand through pointer)""")

body_para(doc,
    'Once the operand is in DR the ALU or control logic performs the '
    'selected operation — adding DR to AC, storing AC to memory at AR, '
    'updating the program counter for a branch, and so on. Register-reference '
    'instructions skip the memory access entirely and operate directly on '
    'the accumulator and flag bits. I/O instructions transfer bytes between '
    'AC and the INPR/OUTR registers. After every execute phase the '
    'cycle counter increments by one and the execution log records a '
    'brief description of what just happened.')

# ─────────────────────────────────────────────────────────────
#  9.  TESTING AND VERIFICATION
# ─────────────────────────────────────────────────────────────
add_heading(doc, '9.   Testing and Verification', 1)
rule(doc)

body_para(doc,
    'The project includes a suite of 43 automated unit tests written with '
    'Python\'s unittest framework. Each test assembles a small program, runs '
    'it on the processor, and checks that the resulting register values, '
    'memory contents, and flags match what is expected. Running the entire '
    'suite takes about two seconds on a modern laptop, which makes it '
    'practical to run after every significant change to the source code.')

doc.add_paragraph()
make_table(doc,
    ['Test Category', 'Count', 'Coverage'],
    [
        ('Arithmetic operations', '6',  'ADD, SUB, MUL, DIV, MOD, PWR — each tested with concrete operand pairs and known results'),
        ('Carry and borrow flags', '2', 'E flag after overflow in addition and underflow in subtraction'),
        ('Logic operations',       '3', 'AND, OR, XOR across typical bit patterns'),
        ('Register-reference',     '5', 'CLA, CMA, INC, CIR, CIL — checking both the accumulator result and the E flag'),
        ('CMP flags',              '3', 'One test each for L=1, G=1, and EQ=1 to verify mutual exclusivity'),
        ('Memory access',          '4', 'LDA and STA in direct and indirect modes; ISZ skip-on-zero behaviour'),
        ('Control flow',           '3', 'BUN unconditional branch, BSA return address storage, ISZ branch'),
        ('Addressing modes',       '3', 'Immediate, direct, and indirect loads that each produce a different AC value'),
        ('I/O operations',         '2', 'INP transfers INPR into AC; OUT copies AC to OUTR'),
        ('Assembler',              '6', 'Label resolution, forward references, Mano syntax, directives, and error messages'),
        ('Integration tests',      '6', 'Complete programs: two\'s complement subtraction, Fibonacci, BSA subroutine'),
    ],
    col_widths=[4.0, 1.4, 9.1],
    left_align_cols=[0, 2])

doc.add_paragraph()
body_para(doc,
    'All 43 tests pass. The test suite is straightforward to run from the '
    'project directory:')

add_code(doc, 'python -m pytest test_processor.py -v')

body_para(doc,
    'A few of the tests were non-trivial to get right. The carry flag test '
    'required loading the maximum 16-bit value from memory rather than using '
    'immediate mode, because the immediate operand field is only 10 bits wide '
    'and cannot hold a value larger than 1023. Similarly, the CIR test had to '
    'use a starting value whose least-significant bit was 1, so that the bit '
    'shifted out would actually set E — an easy mistake to make if the test '
    'is not thought through carefully.')

# ─────────────────────────────────────────────────────────────
#  10.  CONCLUSION
# ─────────────────────────────────────────────────────────────
add_heading(doc, '10.   Conclusion', 1)
rule(doc)

body_para(doc,
    'The simulator covers the full scope of the CE-222 project specification. '
    'The processor core runs all fifteen memory-reference instructions, the '
    'eight register-reference operations, and the six I/O instructions. '
    'The four extended arithmetic operations — multiplication, division, '
    'modulo, and exponentiation — are implemented and tested alongside '
    'the base instruction set. The assembler handles both Mano textbook '
    'syntax and modern notation, resolves forward references correctly, '
    'and produces helpful error messages that point to the offending line number.')

body_para(doc,
    'What turned out to be the most educational part of the project was not '
    'the processor itself but the assembler. Writing a two-pass assembler '
    'forces a much deeper understanding of how labels work, why forward '
    'references require two passes, and what the assembler actually does with '
    'each directive. The decision to support both syntax styles also meant '
    'working through exactly what makes the two notations different and how '
    'to detect each without ambiguity.')

body_para(doc,
    'The graphical interface went through several iterations before settling '
    'on the current three-panel layout. Early versions refreshed the entire '
    'memory table on every step, which caused visible lag at higher execution '
    'speeds. Switching to an incremental update strategy — patching only the '
    'two rows affected by each PC change — reduced the GUI update time enough '
    'that the display stays smooth even when stepping through tight loops.')

body_para(doc,
    'Looking ahead, there are a few natural extensions that would make the '
    'simulator more complete: a proper interrupt handler that responds to the '
    'FGI and FGO flags, a pipelining model that overlaps fetch and execute '
    'for consecutive instructions, and a cache layer that makes memory access '
    'latency visible. Any of these could be added on top of the current '
    'architecture without restructuring the existing code.')

# ─────────────────────────────────────────────────────────────
#  Save
# ─────────────────────────────────────────────────────────────
doc.save(OUT)
print(f'Report written: {OUT}')