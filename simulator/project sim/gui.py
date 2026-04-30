"""
16-bit Processor Simulator — GUI Frontend
CE-222 COAL Project · FCSE · GIKI
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
import os
import sys
import re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from processor import Processor
from assembler import Assembler, AssemblerError

# ───────────────────────────────────────────────────────────
#  COLOUR PALETTE  —  Professional Dark
# ───────────────────────────────────────────────────────────
BG_ROOT    = '#1E1E2E'
BG_PANEL   = '#252535'
BG_WIDGET  = '#181828'
BG_ALT     = '#20202E'
BG_PC      = '#1C3557'

FG_TEXT    = '#CDD6F4'
FG_DIM     = '#585B70'
FG_BRIGHT  = '#FFFFFF'
FG_ACCENT  = '#89B4FA'
FG_AMBER   = '#F9E2AF'
FG_GREEN   = '#A6E3A1'
FG_RED     = '#F38BA8'
FG_CYAN    = '#89DCEB'
FG_MAGENTA = '#CBA6F7'
FG_ORANGE  = '#FAB387'

BORDER     = '#383850'
BORDER_DIM = '#2A2A40'

FONT_CODE  = ('Courier New', 9)
FONT_SM    = ('Courier New', 8)
FONT_MD    = ('Courier New', 10, 'bold')
FONT_LG    = ('Courier New', 13, 'bold')
FONT_XL    = ('Courier New', 20, 'bold')


# ───────────────────────────────────────────────────────────
#  Register Row
# ───────────────────────────────────────────────────────────
class RegRow(tk.Frame):
    def __init__(self, parent, name, bits=16, **kw):
        super().__init__(parent, bg=BG_PANEL, **kw)
        self._bits = bits
        self._prev = None

        tk.Label(self, text=f'{name:<5}', font=FONT_SM,
                 bg=BG_PANEL, fg=FG_DIM, width=5, anchor='w').pack(side='left', padx=(6, 2))

        self._hex_var = tk.StringVar(value='0000')
        self._hex_lbl = tk.Label(self, textvariable=self._hex_var, font=FONT_LG,
                                  bg=BG_WIDGET, fg=FG_AMBER,
                                  width=5, anchor='center', padx=4, pady=1)
        self._hex_lbl.pack(side='left', padx=2)

        self._dec_var = tk.StringVar(value='     0')
        tk.Label(self, textvariable=self._dec_var, font=FONT_SM,
                 bg=BG_PANEL, fg=FG_DIM, width=7, anchor='e').pack(side='left', padx=2)

        self._bin_var = tk.StringVar(value='0' * bits)
        tk.Label(self, textvariable=self._bin_var,
                 font=('Courier New', 7), bg=BG_PANEL, fg=BORDER,
                 width=bits + bits // 4, anchor='center').pack(side='left', padx=4)

    def update(self, val: int):
        val &= 0xFFFF
        self._hex_var.set(f'{val:04X}')
        self._dec_var.set(f'{val:6d}')
        b = f'{val:0{self._bits}b}'
        self._bin_var.set(' '.join(b[i:i+4] for i in range(0, len(b), 4)))
        if self._prev is not None and self._prev != val:
            self._hex_lbl.config(fg=FG_GREEN)
            self.after(200, lambda: self._hex_lbl.config(fg=FG_AMBER))
        self._prev = val


# ───────────────────────────────────────────────────────────
#  Main GUI
# ───────────────────────────────────────────────────────────
class ProcessorGUI:

    DEFAULT_CODE = """        ORG  0          / Subtraction: DIF = MIN - SUB
        LDA  SUB        / Load subtrahend (3) into AC
        CMA             / Complement AC
        INC             / Negate: 2's complement
        ADD  MIN        / AC = MIN - SUB = 5 - 3 = 2
        STA  DIF        / Store result
        HLT
MIN,    DEC  5          / Minuend
SUB,    DEC  3          / Subtrahend
DIF,    HEX  0          / Result stored here
        END
"""

    EXAMPLES = {
        'Fibonacci Sequence':   'fibonacci',
        'All ALU Operations':   'arithmetic_demo',
        'Addressing Modes':     'addressing_modes',
        'Subroutine (BSA)':     'subroutine',
        'Mano Style (MIN-SUB)': 'mano_style',
    }

    _MRI = {'AND','OR','XOR','ADD','SUB','MUL','DIV','PWR',
            'LDA','STA','BUN','BSA','ISZ','MOD','CMP'}
    _RRI = {'CLA','CLE','CMA','CME','CIR','CIL','INC','HLT'}
    _IOR = {'INP','OUT','SKI','SKO','ION','IOF'}
    _DIRECTIVES = {'ORG', 'DAT', 'DEC', 'HEX', 'END'}

    def __init__(self, root: tk.Tk):
        self.root       = root
        self.cpu        = Processor()
        self.asm        = Assembler()
        self.running    = False
        self._thread    = None
        self._run_delay = 0.05
        self._prog      = []
        self._src_map   = []
        self._last_pc   = -1

        root.title('16-Bit Processor Simulator  —  CE-222 COAL  —  FCSE GIKI')
        root.geometry('1440x900')
        root.minsize(1200, 760)
        root.configure(bg=BG_ROOT)

        self._style()
        self._build()
        self._editor_insert(self.DEFAULT_CODE)
        self._refresh()

    # ───────────────────────────────────────────────
    #  TTK Style
    # ───────────────────────────────────────────────
    def _style(self):
        s = ttk.Style()
        s.theme_use('default')
        s.configure('Mem.Treeview',
                    background=BG_ROOT, foreground=FG_DIM,
                    fieldbackground=BG_ROOT, font=('Courier New', 9),
                    rowheight=19, borderwidth=0, relief='flat')
        s.configure('Mem.Treeview.Heading',
                    background=BG_PANEL, foreground=FG_ACCENT,
                    font=('Courier New', 9, 'bold'), relief='flat')
        s.map('Mem.Treeview',
              background=[('selected', BG_PC)],
              foreground=[('selected', FG_BRIGHT)])

    # ───────────────────────────────────────────────
    #  Layout
    # ───────────────────────────────────────────────
    def _build(self):
        self._build_titlebar()

        main = tk.Frame(self.root, bg=BG_ROOT)
        main.pack(fill='both', expand=True, padx=6, pady=(2, 3))

        left = tk.Frame(main, bg=BG_ROOT, width=330)
        left.pack(side='left', fill='both', padx=(0, 4))
        left.pack_propagate(False)

        ctr = tk.Frame(main, bg=BG_ROOT)
        ctr.pack(side='left', fill='both', expand=True, padx=4)

        right = tk.Frame(main, bg=BG_ROOT, width=370)
        right.pack(side='left', fill='both', padx=(4, 0))
        right.pack_propagate(False)

        self._build_left(left)
        self._build_centre(ctr)
        self._build_right(right)
        self._build_bottombar()

    # ───────────────────────────────────────────────
    def _build_titlebar(self):
        bar = tk.Frame(self.root, bg=BG_PANEL, height=36)
        bar.pack(fill='x')
        bar.pack_propagate(False)
        tk.Frame(bar, bg=BORDER, height=1).pack(side='bottom', fill='x')

        tk.Label(bar, text='16-BIT PROCESSOR SIMULATOR',
                 font=('Courier New', 13, 'bold'),
                 bg=BG_PANEL, fg=FG_ACCENT).pack(side='left', padx=12)

        tk.Label(bar, text='CE-222  COAL  ·  FCSE, GIKI',
                 font=('Courier New', 9), bg=BG_PANEL, fg=FG_DIM).pack(side='left')

        right_bar = tk.Frame(bar, bg=BG_PANEL)
        right_bar.pack(side='right', padx=10)

        self._halt_lbl = tk.Label(right_bar, text='',
                                   font=('Courier New', 9, 'bold'),
                                   bg=BG_PANEL, fg=FG_RED, width=10)
        self._halt_lbl.pack(side='right', padx=6)

        self._cycle_lbl = tk.Label(right_bar, text='CYCLES: 000000',
                                    font=('Courier New', 9),
                                    bg=BG_PANEL, fg=FG_DIM)
        self._cycle_lbl.pack(side='right', padx=10)

        self._status_cv = tk.Canvas(right_bar, width=12, height=12,
                                     bg=BG_PANEL, bd=0, highlightthickness=0)
        self._status_cv.pack(side='right', padx=4)
        self._status_lbl = tk.Label(right_bar, text='IDLE',
                                     font=('Courier New', 8, 'bold'),
                                     bg=BG_PANEL, fg=FG_DIM, width=8)
        self._status_lbl.pack(side='right')
        self._draw_status(False)

    def _draw_status(self, on: bool):
        c = self._status_cv
        c.delete('all')
        if on:
            c.create_oval(1, 1, 11, 11, fill=FG_GREEN, outline=FG_BRIGHT, width=1)
        else:
            c.create_oval(1, 1, 11, 11, fill=BORDER_DIM, outline=BORDER, width=1)

    # ───────────────────────────────────────────────
    def _build_left(self, parent):
        self._sect(parent, 'FILE')
        fs = tk.Frame(parent, bg=BG_PANEL)
        fs.pack(fill='x', padx=4, pady=(0, 4))

        r1 = tk.Frame(fs, bg=BG_PANEL)
        r1.pack(fill='x', padx=6, pady=(5, 2))
        self._mkbtn(r1, 'LOAD FILE',   self._do_load).pack(side='left', padx=2)
        self._mkbtn(r1, 'SAVE FILE',   self._do_save).pack(side='left', padx=2)
        self._mkbtn(r1, 'EXAMPLES',    self._do_examples).pack(side='left', padx=2)

        r2 = tk.Frame(fs, bg=BG_PANEL)
        r2.pack(fill='x', padx=6, pady=(0, 5))
        self._mkbtn(r2, 'CLEAR EDITOR', self._do_clear_editor,
                    fg=FG_RED).pack(side='left', padx=2)

        self._sect(parent, 'ASSEMBLY CODE EDITOR')

        ef = tk.Frame(parent, bg=BG_WIDGET,
                      highlightbackground=BORDER, highlightthickness=1)
        ef.pack(fill='both', expand=True, padx=4)

        gutter = tk.Frame(ef, bg=BG_PANEL, width=26)
        gutter.pack(side='left', fill='y')
        gutter.pack_propagate(False)
        self._ln = tk.Text(gutter, width=3, bg=BG_PANEL, fg=FG_DIM,
                           font=FONT_CODE, bd=0, relief='flat',
                           state='disabled', selectbackground=BG_PANEL,
                           cursor='arrow')
        self._ln.pack(fill='both', expand=True)

        esb_v = tk.Scrollbar(ef, orient='vertical',  bg=BG_PANEL, troughcolor=BG_ROOT, width=8, bd=0, relief='flat')
        esb_v.pack(side='right', fill='y')
        esb_h = tk.Scrollbar(ef, orient='horizontal', bg=BG_PANEL, troughcolor=BG_ROOT, width=8, bd=0, relief='flat')
        esb_h.pack(side='bottom', fill='x')

        self.editor = tk.Text(ef, bg=BG_WIDGET, fg=FG_TEXT,
                              font=FONT_CODE, bd=0, relief='flat',
                              insertbackground=FG_ACCENT, insertwidth=2,
                              selectbackground=BG_PC, selectforeground=FG_BRIGHT,
                              yscrollcommand=esb_v.set, xscrollcommand=esb_h.set,
                              undo=True, wrap='none', tabs='2.5c')
        self.editor.pack(fill='both', expand=True)
        esb_v.config(command=self._editor_yview_sync)
        esb_h.config(command=self.editor.xview)
        self.editor.bind('<KeyRelease>', self._on_key)
        self.editor.bind('<MouseWheel>', self._on_scroll)
        self._setup_tags()

        self._asm_btn = tk.Button(parent, text='ASSEMBLE  &  LOAD',
                                   font=('Courier New', 10, 'bold'),
                                   bg=BG_PC, fg=FG_ACCENT,
                                   activebackground='#274470',
                                   activeforeground=FG_BRIGHT,
                                   relief='flat', bd=0, pady=7,
                                   cursor='hand2', command=self._do_assemble)
        self._asm_btn.pack(fill='x', padx=4, pady=5)

        self._asm_status = tk.Label(parent, text='Load a program and press Assemble.',
                                     font=FONT_SM, bg=BG_ROOT, fg=FG_DIM,
                                     wraplength=308, justify='left', anchor='w')
        self._asm_status.pack(fill='x', padx=8, pady=(0, 4))

    # ───────────────────────────────────────────────
    def _build_centre(self, parent):
        self._sect(parent, 'MAIN MEMORY  —  1024 × 16-BIT WORDS')

        tb = tk.Frame(parent, bg=BG_PANEL, height=28)
        tb.pack(fill='x', padx=4)
        tb.pack_propagate(False)

        tk.Label(tb, text='SHOW:', font=FONT_SM,
                 bg=BG_PANEL, fg=FG_DIM).pack(side='left', padx=6)
        self._show_all = tk.BooleanVar(value=False)
        tk.Checkbutton(tb, text='ALL WORDS', variable=self._show_all,
                       command=self._refresh_mem,
                       font=FONT_SM, bg=BG_PANEL, fg=FG_DIM,
                       activebackground=BG_PANEL, selectcolor=BG_WIDGET,
                       cursor='hand2').pack(side='left', padx=2)

        self._mkbtn(tb, 'GOTO PC',   self._goto_pc,       sm=True).pack(side='left', padx=6)
        self._mkbtn(tb, 'CLEAR MEM', self._do_clear_mem,  sm=True, fg=FG_RED).pack(side='right', padx=4)

        tvf = tk.Frame(parent, bg=BG_ROOT)
        tvf.pack(fill='both', expand=True, padx=4, pady=(1, 0))

        vsb = tk.Scrollbar(tvf, orient='vertical', bg=BG_PANEL, troughcolor=BG_ROOT, width=8, bd=0, relief='flat')
        vsb.pack(side='right', fill='y')

        cols = ('addr', 'hex', 'bin', 'disasm', 'src')
        self.tv = ttk.Treeview(tvf, columns=cols, show='headings',
                                style='Mem.Treeview', yscrollcommand=vsb.set,
                                selectmode='browse')
        self.tv.pack(fill='both', expand=True)
        vsb.config(command=self.tv.yview)

        hdrs = [('ADDR', 50, 'center'), ('HEX', 55, 'center'),
                ('BINARY  (mode|opcode|operand)', 148, 'center'),
                ('DISASSEMBLY', 140, 'w'), ('SOURCE', 0, 'w')]
        for col, (h, w, a) in zip(cols, hdrs):
            self.tv.heading(col, text=h)
            self.tv.column(col, width=w, minwidth=max(w, 60),
                           anchor=a, stretch=(col == 'src'))

        self.tv.tag_configure('pc',    background=BG_PC,   foreground=FG_ACCENT)
        self.tv.tag_configure('pc_nz', background=BG_PC,   foreground=FG_BRIGHT)
        self.tv.tag_configure('nz',    foreground=FG_TEXT)
        self.tv.tag_configure('alt',   background=BG_ALT)
        self.tv.tag_configure('zero',  foreground=FG_DIM)

        self.tv.bind('<Double-1>', self._on_mem_dclick)
        self._pop_tree()

    # ───────────────────────────────────────────────
    def _build_right(self, parent):
        self._sect(parent, 'CPU REGISTERS')

        rf = tk.Frame(parent, bg=BG_PANEL,
                      highlightbackground=BORDER, highlightthickness=1)
        rf.pack(fill='x', padx=4, pady=(0, 4))

        hdr = tk.Frame(rf, bg=BG_PANEL)
        hdr.pack(fill='x', padx=6, pady=(4, 0))
        for txt, w in [('REG', 5), ('  HEX ', 7), (' DEC', 8), ('BINARY', 22)]:
            tk.Label(hdr, text=txt, font=('Courier New', 7),
                     bg=BG_PANEL, fg=FG_DIM, width=w, anchor='w').pack(side='left')

        tk.Frame(rf, bg=BORDER, height=1).pack(fill='x', padx=6, pady=(2, 0))

        self.regs = {}
        for nm in ('PC', 'AR', 'IR', 'DR', 'AC'):
            r = RegRow(rf, nm)
            r.pack(fill='x', pady=1)
            self.regs[nm] = r

        tk.Frame(rf, bg=BORDER_DIM, height=1).pack(fill='x', padx=6, pady=2)

        for nm in ('INPR', 'OUTR'):
            r = RegRow(rf, nm, bits=8)
            r.pack(fill='x', pady=1)
            self.regs[nm] = r

        tk.Label(rf, text='', bg=BG_PANEL, height=1).pack()

        # Execution Log
        self._sect(parent, 'EXECUTION LOG')

        logf = tk.Frame(parent, bg=BG_ROOT)
        logf.pack(fill='both', expand=True, padx=4, pady=(0, 2))

        lsb = tk.Scrollbar(logf, orient='vertical', bg=BG_PANEL, troughcolor=BG_ROOT, width=8, bd=0, relief='flat')
        lsb.pack(side='right', fill='y')

        self._log = tk.Text(logf, bg=BG_WIDGET, fg=FG_DIM,
                            font=('Courier New', 8), bd=0, relief='flat',
                            state='disabled', yscrollcommand=lsb.set,
                            wrap='none', height=12)
        self._log.pack(fill='both', expand=True)
        lsb.config(command=self._log.yview)

        for tag, col in [('fetch', FG_DIM), ('mri', FG_AMBER), ('rri', FG_CYAN),
                          ('io', FG_MAGENTA), ('ok', FG_GREEN), ('err', FG_RED),
                          ('halt', FG_RED), ('info', FG_DIM), ('sep', BORDER)]:
            self._log.tag_configure(tag, foreground=col)

    # ───────────────────────────────────────────────
    def _build_bottombar(self):
        bar = tk.Frame(self.root, bg=BG_PANEL, height=50)
        bar.pack(fill='x', side='bottom')
        bar.pack_propagate(False)
        tk.Frame(bar, bg=BORDER, height=1).pack(fill='x')

        inner = tk.Frame(bar, bg=BG_PANEL)
        inner.pack(fill='both', expand=True, padx=8)

        ctrl = tk.Frame(inner, bg=BG_PANEL)
        ctrl.pack(side='left', pady=8)

        def bigbtn(text, cmd, bg, fg, abg, state='normal'):
            return tk.Button(ctrl, text=text, font=('Courier New', 10, 'bold'),
                             bg=bg, fg=fg, activebackground=abg,
                             activeforeground=FG_BRIGHT, relief='flat', bd=0,
                             padx=14, pady=5, cursor='hand2',
                             command=cmd, state=state)

        self._run_btn  = bigbtn('▶  RUN',   self._do_run,  '#1A3A1A', FG_GREEN,  '#2A5A2A')
        self._step_btn = bigbtn('⏭  STEP',  self._do_step, '#3A3210', FG_AMBER,  '#5A4C18')
        self._stop_btn = bigbtn('⏹  STOP',  self._do_stop, '#3A1A1A', FG_RED,    '#5A2828', 'disabled')
        self._rst_btn  = bigbtn('↺  RESET', self._do_reset,'#1A2A3A', FG_ACCENT, '#243D5A')

        for b in (self._run_btn, self._step_btn, self._stop_btn, self._rst_btn):
            b.pack(side='left', padx=3)

        # PC display
        pc_f = tk.Frame(inner, bg=BG_PANEL)
        pc_f.pack(side='right', padx=12)
        tk.Label(pc_f, text='PC', font=FONT_SM, bg=BG_PANEL, fg=FG_DIM).pack(side='left')
        self._pc_big = tk.Label(pc_f, text='0000', font=FONT_XL,
                                 bg=BG_PANEL, fg=FG_ACCENT)
        self._pc_big.pack(side='left', padx=6)

    # ═══════════════════════════════════════════════
    #  Syntax Highlighting
    # ═══════════════════════════════════════════════
    def _setup_tags(self):
        e = self.editor
        e.tag_configure('comment',   foreground='#6B7280')
        e.tag_configure('mri',       foreground=FG_AMBER)
        e.tag_configure('rri',       foreground=FG_CYAN)
        e.tag_configure('ior',       foreground=FG_MAGENTA)
        e.tag_configure('directive', foreground=FG_RED)
        e.tag_configure('label',     foreground=FG_GREEN)
        e.tag_configure('indirect',  foreground=FG_ORANGE)
        e.tag_configure('number',    foreground=FG_ACCENT)
        e.tag_configure('marker',    foreground=FG_ORANGE)

    def _highlight(self, *_):
        e = self.editor
        for t in ('comment','mri','rri','ior','directive','label','indirect','number','marker'):
            e.tag_remove(t, '1.0', 'end')  # marker kept for comma highlight

        for ln, line in enumerate(e.get('1.0', 'end').split('\n'), 1):
            for delim in (';', '/'):
                if delim in line:
                    ci = line.index(delim)
                    e.tag_add('comment', f'{ln}.{ci}', f'{ln}.end')
                    line = line[:ci]
                    break

            # Mano label (comma only)
            mm = re.match(r'^([A-Za-z_]\w*)\s*,', line)
            if mm:
                e.tag_add('label',  f'{ln}.0',           f'{ln}.{mm.end(1)}')
                e.tag_add('marker', f'{ln}.{mm.end(1)}', f'{ln}.{mm.end(1)+1}')

            # Directives
            for m in re.finditer(r'\b(ORG|DAT|DEC|HEX|END)\b', line, re.I):
                e.tag_add('directive', f'{ln}.{m.start()}', f'{ln}.{m.end()}')

            # Standalone I flag (Mano indirect)
            for m in re.finditer(r'(?<!\w)I(?!\w)', line):
                e.tag_add('indirect', f'{ln}.{m.start()}', f'{ln}.{m.end()}')

            # Mnemonics
            for m in re.finditer(r'\b([A-Za-z]{2,4})\b', line):
                w = m.group(1).upper()
                if w in self._DIRECTIVES:
                    pass
                elif w in self._MRI:
                    e.tag_add('mri', f'{ln}.{m.start()}', f'{ln}.{m.end()}')
                elif w in self._RRI:
                    e.tag_add('rri', f'{ln}.{m.start()}', f'{ln}.{m.end()}')
                elif w in self._IOR:
                    e.tag_add('ior', f'{ln}.{m.start()}', f'{ln}.{m.end()}')

            # Numbers
            for m in re.finditer(r'(0[xX][0-9A-Fa-f]+|\b\d+\b)', line):
                e.tag_add('number', f'{ln}.{m.start()}', f'{ln}.{m.end()}')

    def _update_gutter(self):
        n = self.editor.get('1.0', 'end-1c').count('\n') + 1
        self._ln.config(state='normal')
        self._ln.delete('1.0', 'end')
        self._ln.insert('1.0', '\n'.join(f'{i:3}' for i in range(1, n + 1)))
        self._ln.config(state='disabled')

    def _on_key(self, *_):
        self._highlight()
        self._update_gutter()

    def _editor_yview_sync(self, *args):
        self.editor.yview(*args)
        self._ln.yview(*args)

    def _on_scroll(self, event):
        delta = int(-1 * (event.delta / 120))
        self.editor.yview_scroll(delta, 'units')
        self._ln.yview_scroll(delta, 'units')

    def _editor_insert(self, text: str):
        self.editor.delete('1.0', 'end')
        self.editor.insert('1.0', text)
        self._on_key()

    # ═══════════════════════════════════════════════
    #  Memory Tree
    # ═══════════════════════════════════════════════
    def _fmt_binary(self, word: int) -> str:
        b = f'{word:016b}'
        return f'{b[0:2]} {b[2:6]} {b[6:16]}'

    def _pop_tree(self):
        self.tv.delete(*self.tv.get_children())
        show_all = self._show_all.get()
        pc       = self.cpu.PC
        src_lk   = {addr: s for addr, s in self._src_map}

        for addr in range(Processor.MEMORY_SIZE):
            word    = self.cpu.memory[addr]
            has_src = addr in src_lk

            if not show_all and word == 0 and not has_src and addr not in (pc, pc-1, pc+1):
                if addr >= 64:
                    continue

            is_pc  = (addr == pc)
            is_nz  = (word != 0)
            is_alt = (addr % 2 == 1)

            if   is_pc and is_nz: tag = ('pc_nz',)
            elif is_pc:            tag = ('pc',)
            elif is_nz:            tag = ('nz',)
            elif is_alt:           tag = ('alt',)
            else:                  tag = ('zero',)

            arrow = '►' if is_pc else ' '
            src   = (src_lk.get(addr, '') or '')[:32]
            self.tv.insert('', 'end', iid=f'a{addr}',
                           values=(f'{arrow}{addr:03X}',
                                   f'{word:04X}',
                                   self._fmt_binary(word),
                                   self.asm.disassemble(word), src),
                           tags=tag)

    def _refresh_mem(self):
        self._pop_tree()

    def _goto_pc(self):
        iid = f'a{self.cpu.PC}'
        try:
            self.tv.see(iid)
            self.tv.selection_set(iid)
        except tk.TclError:
            pass

    def _update_pc_row(self):
        old, new = self._last_pc, self.cpu.PC

        if old >= 0:
            iid = f'a{old}'
            if self.tv.exists(iid):
                w  = self.cpu.memory[old]
                tg = ('nz',) if w else (('alt',) if old % 2 else ('zero',))
                vs = list(self.tv.item(iid, 'values'))
                vs[0] = f' {old:03X}'
                self.tv.item(iid, values=vs, tags=tg)

        iid = f'a{new}'
        if self.tv.exists(iid):
            w  = self.cpu.memory[new]
            tg = ('pc_nz',) if w else ('pc',)
            vs = list(self.tv.item(iid, 'values'))
            vs[0] = f'►{new:03X}'
            self.tv.item(iid, values=vs, tags=tg)
            try:
                self.tv.see(iid)
            except tk.TclError:
                pass
        else:
            self._pop_tree()
            self._goto_pc()

        self._last_pc = new

    def _on_mem_dclick(self, event):
        iid = self.tv.identify_row(event.y)
        if not iid:
            return
        addr_s = self.tv.item(iid, 'values')[0].strip().lstrip('►').strip()
        try:
            self._mem_edit_dialog(int(addr_s, 16))
        except ValueError:
            pass

    def _mem_edit_dialog(self, addr: int):
        cur = self.cpu.memory[addr]
        dlg = tk.Toplevel(self.root)
        dlg.title(f'Edit  M[0x{addr:03X}]')
        dlg.geometry('310x130')
        dlg.configure(bg=BG_ROOT)
        dlg.transient(self.root)
        dlg.grab_set()
        dlg.resizable(False, False)

        tk.Label(dlg, text=f'Memory  0x{addr:03X}  ({addr})',
                 font=FONT_MD, bg=BG_ROOT, fg=FG_TEXT).pack(pady=(12, 4))

        var = tk.StringVar(value=f'0x{cur:04X}')
        ent = tk.Entry(dlg, textvariable=var, font=FONT_LG,
                       bg=BG_WIDGET, fg=FG_AMBER, insertbackground=FG_AMBER,
                       relief='flat', bd=2, width=10, justify='center')
        ent.pack(pady=4)
        ent.select_range(0, 'end')
        ent.focus()

        def apply():
            try:
                s = var.get().strip()
                v = int(s, 16) if s.lower().startswith('0x') else int(s, 0)
                self.cpu.memory[addr] = v & 0xFFFF
                dlg.destroy()
                self._refresh()
            except ValueError:
                ent.config(fg=FG_RED)

        br = tk.Frame(dlg, bg=BG_ROOT)
        br.pack(pady=6)
        self._mkbtn(br, 'APPLY',  apply).pack(side='left', padx=4)
        self._mkbtn(br, 'CANCEL', dlg.destroy, fg=FG_RED).pack(side='left', padx=4)
        ent.bind('<Return>', lambda *_: apply())

    # ═══════════════════════════════════════════════
    #  Full Refresh
    # ═══════════════════════════════════════════════
    def _refresh(self):
        self._refresh_regs()
        self._refresh_mem()
        self._goto_pc()
        self._update_cycle()
        self._update_halt()

    def _refresh_regs(self):
        s = self.cpu.get_state()
        for nm in ('PC','AR','IR','DR','AC','INPR','OUTR'):
            self.regs[nm].update(s[nm])
        self._pc_big.config(text=f'{s["PC"]:04X}')

    def _update_cycle(self):
        n = self.cpu.cycle_count
        self._cycle_lbl.config(text=f'CYCLES: {n:06d}',
                                fg=FG_TEXT if n > 0 else FG_DIM)

    def _update_halt(self):
        self._halt_lbl.config(text='HALTED' if self.cpu.halted else '')

    # ═══════════════════════════════════════════════
    #  Execution Log
    # ═══════════════════════════════════════════════
    def _log_write(self, msg: str, tag: str = 'ok'):
        self._log.config(state='normal')
        self._log.insert('end', msg + '\n', tag)
        self._log.see('end')
        lines = int(self._log.index('end-1c').split('.')[0])
        if lines > 600:
            self._log.delete('1.0', f'{lines - 400}.0')
        self._log.config(state='disabled')

    def _log_sep(self):
        self._log_write('─' * 48, 'sep')

    def _classify_log(self, msg: str) -> str:
        if 'HLT' in msg or 'halted' in msg.lower():
            return 'halt'
        for m in self._MRI:
            if m in msg: return 'mri'
        for m in self._RRI:
            if m in msg: return 'rri'
        for m in self._IOR:
            if m in msg: return 'io'
        return 'ok'

    # ═══════════════════════════════════════════════
    #  Actions
    # ═══════════════════════════════════════════════
    def _do_assemble(self):
        src = self.editor.get('1.0', 'end-1c').strip()
        if not src:
            self._asm_status.config(text='No source code.', fg=FG_RED)
            return
        try:
            prog = self.asm.assemble(src)
        except AssemblerError as e:
            self._asm_status.config(text=f'Error: {str(e)[:80]}', fg=FG_RED)
            self._log_write(f'ASSEMBLE ERROR: {e}', 'err')
            return

        self._prog    = prog
        self._src_map = list(self.asm.source_map)
        self.cpu.reset()
        self.cpu.load_program(prog, 0)
        self._last_pc = -1

        self._asm_status.config(text=f'{len(prog)} words assembled — ready.', fg=FG_GREEN)
        self._log_sep()
        self._log_write(f'Assembled {len(prog)} words.  PC -> 0x000', 'ok')
        self._refresh()
        # tv.see() silently fails before tkinter renders new rows; retry after one frame
        self.root.after(50, self._goto_pc)

    def _do_run(self):
        if self.cpu.halted:
            messagebox.showinfo('Halted', 'CPU is halted.\nPress RESET to restart.')
            return
        if self.running:
            return
        self.running = True
        self._run_btn.config(state='disabled')
        self._step_btn.config(state='disabled')
        self._stop_btn.config(state='normal')
        self._status_lbl.config(text='RUNNING', fg=FG_GREEN)
        self._draw_status(True)
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def _run_loop(self):
        while self.running and not self.cpu.halted:
            self.cpu.step()
            self.root.after(0, self._on_step)
            if self._run_delay > 0:
                time.sleep(self._run_delay)
        self.root.after(0, self._on_run_done)

    def _on_step(self):
        if not self.root.winfo_exists():
            return
        self._refresh_regs()
        self._update_cycle()
        self._update_pc_row()
        if self.cpu.execution_log:
            msg = self.cpu.execution_log[-1]
            self._log_write(msg, self._classify_log(msg))

    def _on_run_done(self):
        self.running = False
        self._run_btn.config(state='normal')
        self._step_btn.config(state='normal')
        self._stop_btn.config(state='disabled')
        self._status_lbl.config(text='IDLE', fg=FG_DIM)
        self._draw_status(False)
        self._update_halt()
        if self.cpu.halted:
            self._log_write('CPU HALTED', 'halt')

    def _do_step(self):
        if self.cpu.halted:
            messagebox.showinfo('Halted', 'CPU is halted.\nPress RESET to restart.')
            return
        if self.running:
            return
        self.cpu.step()
        self._on_step()
        if self.cpu.halted:
            self._update_halt()
            self._log_write('CPU HALTED', 'halt')

    def _do_stop(self):
        self.running = False

    def _do_reset(self):
        self.running = False
        time.sleep(0.05)
        saved_mem = list(self.cpu.memory)
        self.cpu.reset()
        self.cpu.memory = saved_mem
        if self._prog:
            self.cpu.load_program(self._prog, 0)
        self._last_pc = -1
        self._run_btn.config(state='normal')
        self._step_btn.config(state='normal')
        self._stop_btn.config(state='disabled')
        self._status_lbl.config(text='IDLE', fg=FG_DIM)
        self._draw_status(False)
        self._halt_lbl.config(text='')
        self._log_sep()
        self._log_write('CPU RESET — registers cleared.', 'info')
        self._refresh()

    # ═══════════════════════════════════════════════
    #  File Operations
    # ═══════════════════════════════════════════════
    def _do_load(self):
        path = filedialog.askopenfilename(
            title='Open Assembly File',
            filetypes=[('Assembly', '*.asm'), ('Text', '*.txt'), ('All', '*.*')])
        if not path:
            return
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                self._editor_insert(f.read())
            self._asm_status.config(text=f'Loaded: {os.path.basename(path)}', fg=FG_GREEN)
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def _do_save(self):
        path = filedialog.asksaveasfilename(
            title='Save Assembly File', defaultextension='.asm',
            filetypes=[('Assembly', '*.asm'), ('Text', '*.txt')])
        if not path:
            return
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(self.editor.get('1.0', 'end-1c'))
            self._asm_status.config(text=f'Saved: {os.path.basename(path)}', fg=FG_GREEN)
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def _do_clear_editor(self):
        if messagebox.askyesno('Clear Editor', 'Erase all code in the editor?'):
            self.editor.delete('1.0', 'end')
            self._on_key()

    def _do_clear_mem(self):
        if messagebox.askyesno('Clear Memory', 'Zero all 1024 memory words?'):
            self.cpu.memory = [0] * Processor.MEMORY_SIZE
            self._src_map   = []
            self._prog      = []
            self._refresh()
            self._log_write('Memory cleared.', 'info')

    def _do_examples(self):
        dlg = tk.Toplevel(self.root)
        dlg.title('Example Programs')
        dlg.geometry('340x250')
        dlg.configure(bg=BG_ROOT)
        dlg.transient(self.root)
        dlg.grab_set()
        dlg.resizable(False, False)

        tk.Label(dlg, text='SELECT AN EXAMPLE PROGRAM',
                 font=FONT_MD, bg=BG_ROOT, fg=FG_TEXT).pack(pady=(14, 8))

        for name, fname in self.EXAMPLES.items():
            def make_cb(n=name, f=fname):
                def cb():
                    base = os.path.dirname(os.path.abspath(__file__))
                    path = os.path.join(base, 'examples', f + '.asm')
                    if not os.path.exists(path):
                        messagebox.showerror('Not Found', f'{f}.asm not found.')
                        return
                    with open(path, 'r', encoding='utf-8') as fp:
                        self._editor_insert(fp.read())
                    self._asm_status.config(text=f'Loaded: {n}', fg=FG_GREEN)
                    dlg.destroy()
                return cb
            tk.Button(dlg, text=name, font=FONT_CODE, bg=BG_PANEL,
                      fg=FG_AMBER, activebackground=BORDER,
                      activeforeground=FG_BRIGHT, relief='flat',
                      bd=0, padx=10, pady=5, cursor='hand2',
                      width=36, command=make_cb()).pack(padx=20, pady=2, fill='x')

        tk.Button(dlg, text='CLOSE', font=FONT_SM, bg=BG_PANEL, fg=FG_RED,
                  relief='flat', bd=0, padx=8, pady=4, cursor='hand2',
                  command=dlg.destroy).pack(pady=10)

    # ═══════════════════════════════════════════════
    #  Widget Helpers
    # ═══════════════════════════════════════════════
    def _sect(self, parent, title: str):
        f = tk.Frame(parent, bg=BG_ROOT)
        f.pack(fill='x', pady=(7, 1))
        tk.Label(f, text=title, font=('Courier New', 8, 'bold'),
                 bg=BG_ROOT, fg=FG_DIM, anchor='w').pack(side='left', padx=6)
        tk.Frame(f, bg=BORDER, height=1).pack(side='left', fill='x', expand=True, padx=4)

    def _mkbtn(self, parent, text, cmd, sm=False, fg=FG_ACCENT):
        fs  = ('Courier New', 7, 'bold') if sm else ('Courier New', 8, 'bold')
        pad = (5, 2) if sm else (9, 3)
        return tk.Button(parent, text=text, font=fs, bg=BG_PANEL,
                         fg=fg, activebackground=BORDER,
                         activeforeground=FG_BRIGHT, relief='flat',
                         bd=0, padx=pad[0], pady=pad[1],
                         cursor='hand2', command=cmd)


# ───────────────────────────────────────────────────────────
#  Entry Point
# ───────────────────────────────────────────────────────────
def main():
    root = tk.Tk()

    try:
        root.update()
        import ctypes
        HWND = ctypes.windll.user32.GetParent(root.winfo_id())
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            HWND, 20, ctypes.byref(ctypes.c_int(1)), ctypes.sizeof(ctypes.c_int))
    except Exception:
        pass

    app = ProcessorGUI(root)

    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            app._editor_insert(f.read())
        app._asm_status.config(text=f'Loaded: {sys.argv[1]}', fg=FG_GREEN)

    root.mainloop()


if __name__ == '__main__':
    main()