import tkinter as tk
from tkinter import ttk
import math

class UIBuilder:
    _BG_PRIMARY = "#0d1117"
    _BG_SECONDARY = "#161b22"
    _BG_TERTIARY = "#21262d"
    _FG_PRIMARY = "#c9d1d9"
    _FG_SECONDARY = "#8b949e"
    _ACCENT_BLUE = "#58a6ff"
    _ACCENT_GREEN = "#3fb950"
    _ACCENT_RED = "#da3633"
    _ACCENT_ORANGE = "#d29922"
    _ACCENT_TEAL = "#1f6feb"
    _BORDER = "#30363d"

    # Aliases for backward compat with app.py
    _VERDE_ACID = _ACCENT_GREEN
    _ROSU_SANGE = _ACCENT_RED
    _TEAL_BIO = _ACCENT_BLUE
    _ALBASTRU_PSI = _ACCENT_TEAL
    _MOV_XENO = "#7b2d8e"
    _GRI_HIVE = _BG_SECONDARY
    _NEGRU_XENO = _BG_PRIMARY
    _PORTOCALIU = _ACCENT_ORANGE

    MODELE_BMW = [
        "1er (E81/E87)", "1er (F20/F21)",
        "2er (F22)", "2er (F44)", "2er (F45/F46)", "2er (G42)", "2er (G87)",
        "3er (E46)", "3er (E90)", "3er (F30)", "3er (G20)",
        "4er (F32/F33)", "4er (F36)", "4er (G22/G23)", "4er (G26)",
        "5er (E60)", "5er (F10)", "5er (G30)", "5er (G60)",
        "6er (E63)", "6er (F12/F13)", "6er (G32)",
        "7er (E65)", "7er (F01)", "7er (G11)", "7er (G70)",
        "8er (E31)", "8er (G14/G15/G16)",
        "X1 (E84)", "X1 (F48)", "X1 (U11)",
        "X2 (F39)", "X2 (U10)",
        "X3 (E83)", "X3 (F25)", "X3 (G01)",
        "X4 (F26)", "X4 (G02)",
        "X5 (E70)", "X5 (F15)", "X5 (G05)",
        "X6 (E71)", "X6 (F16)", "X6 (G06)",
        "X7 (G07)", "XM (G09)",
        "Z4 (E85)", "Z4 (E89)", "Z4 (G29)",
        "i3 (I01)", "i4 (G26)", "i5 (G60)", "i7 (G70)",
        "i8 (I12)", "iX (I20)", "iX1 (U11)", "iX3 (G08)",
    ]
    MODELE_MERCEDES = [
        "A-Class (W168)", "A-Class (W169)", "A-Class (W176)", "A-Class (W177)",
        "B-Class (W245)", "B-Class (W246)", "B-Class (W247)",
        "C-Class (W203)", "C-Class (W204)", "C-Class (W205)", "C-Class (W206)",
        "CLA (C117)", "CLA (C118)",
        "CLK (W208)", "CLK (W209)",
        "CLS (C219)", "CLS (C218)", "CLS (C257)",
        "E-Class (W210)", "E-Class (W211)", "E-Class (W212)", "E-Class (W213)", "E-Class (W214)",
        "S-Class (W220)", "S-Class (W221)", "S-Class (W222)", "S-Class (W223)",
        "G-Class (W463)", "G-Class (W464)",
        "GLA (X156)", "GLA (H247)",
        "GLB (X247)",
        "GLC (X253)", "GLC (C253)", "GLC (X254)",
        "GLE (W166)", "GLE (W167)",
        "GLE Coupe (C292)", "GLE Coupe (C167)",
        "GLS (X166)", "GLS (X167)",
        "ML (W163)", "ML (W164)", "ML (W166)",
        "SL (R129)", "SL (R230)", "SL (R231)", "SL (R232)",
        "SLC (R172)",
        "SLK (R170)", "SLK (R171)", "SLK (R172)",
        "AMG GT (C190)", "AMG GT 4-Door (X290)",
        "EQA (H243)", "EQB (X243)", "EQC (N293)",
        "EQE (V295)", "EQS (V297)", "EQV (W447)",
        "Sprinter (W906)", "Sprinter (W907)",
        "V-Class (W447)",
        "Vito (W638)", "Vito (W639)", "Vito (W447)",
    ]

    @staticmethod
    def construieste_hud(app):
        app.root.title("AI Diag Professional — ODIS-style Diagnostic Suite")
        app.root.geometry("1320x900")
        app.root.configure(bg=UIBuilder._BG_PRIMARY)
        app.root.minsize(1100, 700)

        app.style = ttk.Style()
        app.style.theme_use("clam")
        app.style.configure(".", background=UIBuilder._BG_SECONDARY, foreground=UIBuilder._FG_PRIMARY, font=("Segoe UI", 9))
        app.style.configure("TCombobox", fieldbackground=UIBuilder._BG_TERTIARY, background=UIBuilder._BG_TERTIARY, foreground=UIBuilder._FG_PRIMARY, arrowcolor=UIBuilder._ACCENT_BLUE, selectbackground=UIBuilder._ACCENT_BLUE, selectforeground="#fff")
        app.style.map("TCombobox", fieldbackground=[("readonly", UIBuilder._BG_TERTIARY)])
        app.style.configure("TNotebook", background=UIBuilder._BG_PRIMARY, borderwidth=0)
        app.style.configure("TNotebook.Tab", background=UIBuilder._BG_SECONDARY, foreground=UIBuilder._FG_SECONDARY, padding=[8, 3], font=("Segoe UI", 8))
        app.style.map("TNotebook.Tab", background=[("selected", UIBuilder._BG_TERTIARY)], foreground=[("selected", UIBuilder._ACCENT_BLUE)])
        app.style.configure("Treeview", background=UIBuilder._BG_TERTIARY, foreground=UIBuilder._FG_PRIMARY, fieldbackground=UIBuilder._BG_TERTIARY, bordercolor=UIBuilder._BORDER)
        app.style.configure("Treeview.Heading", background=UIBuilder._BG_SECONDARY, foreground=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 8, "bold"))
        app.style.map("Treeview", background=[("selected", UIBuilder._ACCENT_BLUE)], foreground=[("selected", "#fff")])
        app.style.configure("TProgressbar", background=UIBuilder._ACCENT_BLUE, troughcolor=UIBuilder._BG_TERTIARY, bordercolor=UIBuilder._BORDER, lightcolor=UIBuilder._ACCENT_BLUE, darkcolor=UIBuilder._ACCENT_BLUE)

        UIBuilder._construieste_bara_sus(app)
        UIBuilder._construieste_corp(app)
        UIBuilder._construieste_status_bar(app)

    @staticmethod
    def _select_tab(app, idx):
        TAB_NAMES_R1 = ["ECU Scan","DTC","Diagnosis","CAN Bus","Measuring","Guide","Wiring","Components","Log","Scripts","Benchmark"]
        TAB_NAMES_R2 = ["Firmware OTA","Plugins","Charts","Freeze Frame","Steering Cal","Injector QA","BMS/IBS Diag","ECU Replace","Service Reset","Battery Reg","Self Test"]
        all_tabs = TAB_NAMES_R1 + TAB_NAMES_R2
        for i, name in enumerate(all_tabs):
            btn = app._tab_buttons.get(name)
            if btn:
                if i == idx:
                    btn.configure(bg=UIBuilder._ACCENT_BLUE, fg="#fff")
                else:
                    btn.configure(bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY)
        for key, frame in app._tab_frames.items():
            if key == idx:
                frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2) if not frame.winfo_ismapped() else None
                frame.tkraise()
            else:
                frame.pack_forget()

    @staticmethod
    def _stil_btn(fg=None, bg=None, **kwargs):
        base = {"bg": bg or UIBuilder._BG_TERTIARY, "fg": fg or UIBuilder._FG_PRIMARY,
                "font": ("Segoe UI", 8, "bold"), "bd": 1, "relief": tk.FLAT,
                "activebackground": UIBuilder._ACCENT_BLUE, "activeforeground": "#fff",
                "padx": 8, "pady": 3, "cursor": "hand2"}
        base.update(kwargs)
        return base

    @staticmethod
    def _construieste_bara_sus(app):
        bar = tk.Frame(app.root, bg=UIBuilder._BG_SECONDARY, height=48)
        bar.pack(fill=tk.X, side=tk.TOP)
        tk.Frame(bar, bg=UIBuilder._BORDER, height=1).pack(fill=tk.X, side=tk.BOTTOM)
        icon = tk.Label(bar, text="⚡ AI Diag", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_BLUE,
                        font=("Segoe UI", 12, "bold"))
        icon.pack(side=tk.LEFT, padx=14)
        app.lbl_status_top = tk.Label(bar, text="●   READY   |   No Vehicle",
                                      bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                                      font=("Segoe UI", 9))
        app.lbl_status_top.pack(side=tk.LEFT, padx=20)
        app.lbl_connection = tk.Label(bar, text="HW: OFFLINE", bg=UIBuilder._BG_SECONDARY,
                                      fg=UIBuilder._ACCENT_RED, font=("Segoe UI", 8, "bold"))
        app.lbl_connection.pack(side=tk.RIGHT, padx=14)

    @staticmethod
    def _construieste_corp(app):
        corp = tk.Frame(app.root, bg=UIBuilder._BG_PRIMARY)
        corp.pack(fill=tk.BOTH, expand=True)
        panou_notif = tk.Frame(corp, bg=UIBuilder._BG_PRIMARY, height=26)
        panou_notif.pack(fill=tk.X)
        app.lbl_notificari = tk.Label(panou_notif, text="", bg=UIBuilder._BG_PRIMARY, fg=UIBuilder._ACCENT_GREEN,
                                      font=("Segoe UI", 8), anchor=tk.W)
        app.lbl_notificari.pack(fill=tk.X, padx=14)
        mijloc = tk.Frame(corp, bg=UIBuilder._BG_PRIMARY)
        mijloc.pack(fill=tk.BOTH, expand=True, padx=6, pady=2)
        UIBuilder._construieste_stanga(app, mijloc)
        UIBuilder._construieste_centru(app, mijloc)

    @staticmethod
    def _construieste_stanga(app, parent):
        stanga = tk.Frame(parent, bg=UIBuilder._BG_SECONDARY, width=360, bd=1, relief=tk.FLAT,
                          highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        stanga.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 4))
        stanga.pack_propagate(False)

        canvas = tk.Canvas(stanga, bg=UIBuilder._BG_SECONDARY, highlightthickness=0, width=350)
        scroll = ttk.Scrollbar(stanga, orient=tk.VERTICAL, command=canvas.yview)
        interior = tk.Frame(canvas, bg=UIBuilder._BG_SECONDARY)
        interior.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=interior, anchor=tk.NW, width=340)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        app._scroll_canvas_stanga = canvas
        app._scroll_frame_stanga = interior

        UIBuilder._odis_vehicle_panel(app, interior)
        UIBuilder._odis_hw_panel(app, interior)
        UIBuilder._odis_functions_panel(app, interior)
        UIBuilder._odis_modules_panel(app, interior)
        UIBuilder._odis_actions_panel(app, interior)

    @staticmethod
    def _odis_vehicle_panel(app, parent):
        p = tk.LabelFrame(parent, text="VEHICLE", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_BLUE,
                          font=("Segoe UI", 8, "bold"), bd=1, relief=tk.GROOVE, padx=6, pady=4)
        p.pack(fill=tk.X, pady=2, padx=4)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r1.pack(fill=tk.X, pady=1)
        tk.Label(r1, text="Brand", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                 font=("Segoe UI", 7), width=8, anchor=tk.W).pack(side=tk.LEFT)
        app.combo_marca = ttk.Combobox(r1, values=["BMW", "Mercedes"], state="readonly", width=20)
        app.combo_marca.set("BMW")
        app.combo_marca.pack(side=tk.RIGHT)
        app.combo_marca.bind("<<ComboboxSelected>>", lambda e: UIBuilder._actualizeaza_modele(app))
        r2 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r2.pack(fill=tk.X, pady=1)
        tk.Label(r2, text="Model", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                 font=("Segoe UI", 7), width=8, anchor=tk.W).pack(side=tk.LEFT)
        app.combo_model = ttk.Combobox(r2, values=UIBuilder.MODELE_BMW, state="readonly", width=20)
        app.combo_model.set("X5 (E70)")
        app.combo_model.pack(side=tk.RIGHT)
        r3 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r3.pack(fill=tk.X, pady=1)
        tk.Label(r3, text="VIN", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                 font=("Segoe UI", 7), width=8, anchor=tk.W).pack(side=tk.LEFT)
        app.lbl_vin = tk.Label(r3, text="---", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_PRIMARY,
                               font=("Segoe UI", 7), anchor=tk.W)
        app.lbl_vin.pack(side=tk.LEFT, fill=tk.X, expand=True)
        r4 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r4.pack(fill=tk.X, pady=3)
        app.btn_auto_detect = tk.Button(r4, text="AUTO DETECT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_auto_detect.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_connect_vehicle = tk.Button(r4, text="CONNECT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_connect_vehicle.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        r4b = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r4b.pack(fill=tk.X, pady=1)
        app.btn_vin_scan = tk.Button(r4b, text="SCAN VIN (CAM)", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_vin_scan.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.lbl_vin_scan = tk.Label(r4b, text="", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_GREEN, font=("Segoe UI", 7))
        app.lbl_vin_scan.pack(side=tk.LEFT, padx=4)
        app.lbl_hw_state = tk.Label(p, text="STATE: DISCONNECTED", bg=UIBuilder._BG_SECONDARY,
                                    fg=UIBuilder._ACCENT_RED, font=("Segoe UI", 7, "bold"), anchor=tk.W)
        app.lbl_hw_state.pack(fill=tk.X, pady=1)

    @staticmethod
    def _odis_hw_panel(app, parent):
        p = tk.LabelFrame(parent, text="HARDWARE", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                          font=("Segoe UI", 8, "bold"), bd=1, relief=tk.GROOVE, padx=6, pady=4)
        p.pack(fill=tk.X, pady=2, padx=4)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r1.pack(fill=tk.X, pady=1)
        tk.Label(r1, text="DLL", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                 font=("Segoe UI", 7), width=6, anchor=tk.W).pack(side=tk.LEFT)
        app.entry_dll = tk.Entry(r1, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                 font=("Segoe UI", 7), insertbackground=UIBuilder._ACCENT_BLUE,
                                 bd=1, relief=tk.FLAT)
        app.entry_dll.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.entry_dll.insert(0, "op20pt32.dll")
        r2 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r2.pack(fill=tk.X, pady=1)
        app.combo_hw_interface = ttk.Combobox(r2, values=["Auto Detect", "OpenPort 2.0", "VXDiag", "Scanmatik 2", "Custom DLL", "ELM327 Bluetooth"],
                                              state="readonly", width=24)
        app.combo_hw_interface.set("Auto Detect")
        app.combo_hw_interface.pack(side=tk.LEFT, fill=tk.X, expand=True)
        app.btn_connect = tk.Button(r2, text="INIT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_connect.pack(side=tk.RIGHT, padx=2)
        app.btn_disconnect = tk.Button(r2, text="TERM", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_disconnect.pack(side=tk.RIGHT, padx=2)

    @staticmethod
    def _odis_functions_panel(app, parent):
        p = tk.LabelFrame(parent, text="DIAGNOSTIC FUNCTIONS", bg=UIBuilder._BG_SECONDARY,
                          fg=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 8, "bold"), bd=1, relief=tk.GROOVE, padx=6, pady=4)
        p.pack(fill=tk.X, pady=2, padx=4)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r1.pack(fill=tk.X, pady=1)
        app.btn_vin = tk.Button(r1, text="READ VIN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_vin.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_scan = tk.Button(r1, text="FULL SCAN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_scan.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_clear = tk.Button(r1, text="CLEAR DTC", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_clear.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        r2 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r2.pack(fill=tk.X, pady=1)
        app.btn_topology = tk.Button(r2, text="TOPOLOGY", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_topology.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.lbl_topology = tk.Label(r2, text="ECUs: --", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                                    font=("Segoe UI", 7))
        app.lbl_topology.pack(side=tk.RIGHT, padx=4)

    @staticmethod
    def _odis_modules_panel(app, parent):
        p = tk.LabelFrame(parent, text="MODULES & SERVICES", bg=UIBuilder._BG_SECONDARY,
                          fg=UIBuilder._ACCENT_ORANGE, font=("Segoe UI", 8, "bold"), bd=1, relief=tk.GROOVE, padx=6, pady=4)
        p.pack(fill=tk.X, pady=2, padx=4)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r1.pack(fill=tk.X, pady=1)
        btn_srv = tk.Button(r1, text="SERVICE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        btn_srv.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        btn_srv.configure(command=lambda: UIBuilder._deschide_ferestra_servicii(app))
        btn_cod = tk.Button(r1, text="CODING", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        btn_cod.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        btn_cod.configure(command=lambda: UIBuilder._deschide_ferestra_codare(app))
        r2 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r2.pack(fill=tk.X, pady=1)
        app.combo_plan = ttk.Combobox(r2, values=["engine_no_start", "engine_misfire", "transmission_shift", "abs_brake",
                                                   "emission_exceeded", "ac_not_cooling", "battery_drain", "steering_vibration"],
                                      state="readonly", width=22)
        app.combo_plan.set("engine_no_start")
        app.combo_plan.pack(side=tk.LEFT, padx=1)
        app.btn_plan_show = tk.Button(r2, text="PLAN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_plan_show.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_plan_auto = tk.Button(r2, text="AUTO", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_plan_auto.pack(side=tk.LEFT, padx=1)
        app.txt_plan = tk.Text(p, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY, font=("Segoe UI", 7),
                               bd=0, height=4, wrap=tk.WORD)
        app.txt_plan.pack(fill=tk.X, padx=2, pady=2)

    @staticmethod
    def _odis_actions_panel(app, parent):
        p = tk.LabelFrame(parent, text="ACTIONS", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_GREEN,
                          font=("Segoe UI", 8, "bold"), bd=1, relief=tk.GROOVE, padx=6, pady=4)
        p.pack(fill=tk.X, pady=2, padx=4)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r1.pack(fill=tk.X, pady=1)
        app.btn_flash_file = tk.Button(r1, text="SELECT .bin", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_flash_file.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_flash_start = tk.Button(r1, text="FLASH ECU", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_flash_start.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.lbl_flash = tk.Label(p, text="Ready", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY, font=("Segoe UI", 7))
        app.lbl_flash.pack(fill=tk.X, padx=2)
        app.progress_flash = ttk.Progressbar(p, length=300, mode="determinate")
        app.progress_flash.pack(fill=tk.X, padx=2, pady=2)
        r2 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r2.pack(fill=tk.X, pady=1)
        app.btn_snapshot_save = tk.Button(r2, text="SAVE SNAPSHOT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_snapshot_save.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_snapshot_load = tk.Button(r2, text="LOAD SNAPSHOT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_snapshot_load.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        r3 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY)
        r3.pack(fill=tk.X, pady=1)
        app.combo_snapshot = ttk.Combobox(r3, values=[], state="readonly", width=24)
        app.combo_snapshot.pack(side=tk.LEFT, padx=1)
        app.btn_snapshot_replay = tk.Button(r3, text="REPLAY", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_snapshot_replay.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_snapshot_refresh = tk.Button(r3, text="↻", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_snapshot_refresh.pack(side=tk.LEFT, padx=1)

    @staticmethod
    def _deschide_ferestra_servicii(app):
        if hasattr(app, '_win_servicii') and app._win_servicii and app._win_servicii.winfo_exists():
            app._win_servicii.lift(); return
        win = tk.Toplevel(app.root)
        win.title("Service Functions"); win.configure(bg=UIBuilder._BG_PRIMARY); win.geometry("540x380")
        app._win_servicii = win
        p = tk.LabelFrame(win, text="SERVICE FUNCTIONS", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_ORANGE,
                          font=("Segoe UI", 9, "bold"), bd=1, relief=tk.GROOVE, padx=10, pady=8)
        p.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r1.pack(fill=tk.X, pady=3)
        app.btn_service = tk.Button(r1, text="SERVICE RESET", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_service.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_battery = tk.Button(r1, text="BATTERY REG", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_battery.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_dpf = tk.Button(r1, text="DPF REGEN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_dpf.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        r2 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r2.pack(fill=tk.X, pady=3)
        app.btn_brake = tk.Button(r2, text="BRAKE RETRACT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_brake.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_adblue = tk.Button(r2, text="ADBLUE RESET", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_adblue.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_tire = tk.Button(r2, text="TPM RESET", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_tire.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        r3 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r3.pack(fill=tk.X, pady=3)
        app.btn_injector = tk.Button(r3, text="INJECTOR CODING", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_injector.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_steering = tk.Button(r3, text="STEERING CAL", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_steering.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_adapt = tk.Button(r3, text="TRANS ADAPT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_adapt.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        r4 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r4.pack(fill=tk.X, pady=3)
        app.combo_battery = ttk.Combobox(r4, values=["70Ah","80Ah","90Ah","105Ah"], state="readonly", width=10)
        app.combo_battery.set("90Ah"); app.combo_battery.pack(side=tk.LEFT, padx=2)
        app.combo_brake = ttk.Combobox(r4, values=["retract","release"], state="readonly", width=10)
        app.combo_brake.set("retract"); app.combo_brake.pack(side=tk.LEFT, padx=2)
        app.lbl_auth = tk.Label(r4, text="LOCKED", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_RED,
                                font=("Segoe UI", 7, "bold"))
        app.lbl_auth.pack(side=tk.RIGHT, padx=4)
        UIBuilder._re_bind_servicii(app)

    @staticmethod
    def _re_bind_servicii(app):
        app.btn_service.configure(command=app._on_service_reset)
        app.btn_battery.configure(command=app._on_battery_reg)
        app.btn_dpf.configure(command=app._on_dpf_regen)
        app.btn_brake.configure(command=app._on_brake_retract)
        app.btn_adblue.configure(command=app._on_adblue_reset)
        app.btn_tire.configure(command=app._on_tire_reset)
        if hasattr(app, 'btn_injector'):
            app.btn_injector.configure(command=app._on_injector_coding)
        if hasattr(app, 'btn_steering'):
            app.btn_steering.configure(command=app._on_steering_calibrate)
        if hasattr(app, 'btn_adapt'):
            app.btn_adapt.configure(command=app._on_trans_adapt)

    CODING_OPTIONS = {
        "FRM": {
            "TRAPA (Sunroof)": [
                ("KOMFORTSCHLIESSUNG_TRAP", ["nicht_aktiv", "aktiv"]),
                ("REGEN_SCHLIESSEN", ["nicht_aktiv", "aktiv"]),
                ("SCHLIESSEN_NACH_KOMP_FB", ["nicht_aktiv", "aktiv"]),
            ],
            "FARURI (Lights)": [
                ("COMING_HOME_LEUCHTEN", ["nicht_aktiv", "aktiv"]),
                ("WEGFAHRSPERRE_HELL_TFL", ["nicht_aktiv", "aktiv"]),
                ("HELLIGKEIT_TAGFAHRLICHT", ["wert_01", "wert_02", "wert_03"]),
                ("BLINKER_ZYKLEN_ANZAHL", ["1", "2", "3", "4", "5"]),
                ("CORNERING_LIGHT", ["nicht_aktiv", "aktiv"]),
            ],
            "GEAMURI (Windows)": [
                ("KOMFORTOEFFNEN_FB", ["nicht_aktiv", "aktiv"]),
                ("KOMFORTSCHLIESSEN_FB", ["nicht_aktiv", "aktiv"]),
                ("FENSTERHEBER_OFFEN_WARN", ["nicht_aktiv", "aktiv"]),
            ],
            "USI (Doors)": [
                ("VERRIEGELN_AUTOMATISCH", ["nicht_aktiv", "aktiv"]),
                ("ENTRIEGELN_AUS_ZUENDUNG", ["nicht_aktiv", "aktiv"]),
                ("TUEROEFFNEN_WARNUNG", ["nicht_aktiv", "aktiv"]),
                ("AUSSENSPIEGEL_KLAPPEN", ["nicht_aktiv", "aktiv"]),
            ],
            "STILE (Other)": [
                ("START_STOP_MEMORY", ["nicht_aktiv", "aktiv"]),
                ("GURTWARNUNG_DEAKTIV", ["nicht_aktiv", "aktiv"]),
                ("HUBSCHIEBEDACH_KLAPPEN", ["nicht_aktiv", "aktiv"]),
                ("RECHTSVERKEHR_LINKSVERKEHR", ["rechts", "links"]),
            ],
        },
        "CAS": {
            "USI (Doors)": [
                ("KOMFORTSCHLIESSUNG", ["nicht_aktiv", "aktiv"]),
                ("FENSTERHEBER_DAUER", ["nicht_aktiv", "aktiv"]),
                ("SCHLUESSEL_ENTRIEGELN", ["alle", "fahrer"]),
                ("AUTOMATIK_VERRIEGELUNG", ["nicht_aktiv", "aktiv"]),
            ],
            "STILE (Other)": [
                ("START_STOP_DEAKTIV", ["nicht_aktiv", "aktiv"]),
                ("AUSSENSPIEGEL_ANSTEUERN", ["nicht_aktiv", "aktiv"]),
                ("REGENSENSOR_EMPFINDLICH", ["niedrig", "mittel", "hoch"]),
            ],
        },
        "KOMBI": {
            "STILE (Other)": [
                ("GURTWARNUNG", ["nicht_aktiv", "aktiv"]),
                ("START_STOP_HINWEIS", ["nicht_aktiv", "aktiv"]),
                ("KLEMMWEG_ANZEIGE", ["nicht_aktiv", "aktiv"]),
                ("BATTERIE_SPANNUNG", ["nicht_aktiv", "aktiv"]),
            ],
        },
    }

    @staticmethod
    def _deschide_ferestra_codare(app):
        if hasattr(app, '_win_codare') and app._win_codare and app._win_codare.winfo_exists():
            app._win_codare.lift(); return
        win = tk.Toplevel(app.root)
        win.title("Coding / Programming"); win.configure(bg=UIBuilder._BG_PRIMARY); win.geometry("640x580")
        app._win_codare = win
        p = tk.LabelFrame(win, text="CODING / PROGRAMMING", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_TEAL,
                          font=("Segoe UI", 9, "bold"), bd=1, relief=tk.GROOVE, padx=10, pady=8)
        p.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        r1 = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r1.pack(fill=tk.X, pady=3)
        app.combo_ecu = ttk.Combobox(r1, values=["FRM","CAS","KOMBI","DME","EGS","ABS","IHKA","NFRM"], state="readonly", width=10)
        app.combo_ecu.set("FRM"); app.combo_ecu.pack(side=tk.LEFT, padx=2)
        app.btn_read_coding = tk.Button(r1, text="READ (0x22)", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_read_coding.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_write_coding = tk.Button(r1, text="WRITE (0x2E)", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_write_coding.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.combo_ecu.bind("<<ComboboxSelected>>", lambda e: UIBuilder._actualizeaza_codari(app))
        canvas = tk.Canvas(p, bg=UIBuilder._BG_SECONDARY, highlightthickness=0, height=280)
        scroll = ttk.Scrollbar(p, orient=tk.VERTICAL, command=canvas.yview)
        frame_codari = tk.Frame(canvas, bg=UIBuilder._BG_SECONDARY)
        frame_codari.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=frame_codari, anchor=tk.NW, width=580)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4, pady=2)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        app._coding_canvas = canvas; app._coding_frame = frame_codari; app._coding_widgets = {}
        UIBuilder._actualizeaza_codari(app)
        r_last = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r_last.pack(fill=tk.X, padx=8, pady=2)
        tk.Label(r_last, text="HEX RAW:", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                 font=("Segoe UI", 7)).pack(side=tk.LEFT)
        app.input_hex = tk.Entry(r_last, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                                 insertbackground=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 9), bd=1, relief=tk.FLAT)
        app.input_hex.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.input_hex.insert(0, "AA054D12000400000000")
        r_bu = tk.Frame(p, bg=UIBuilder._BG_SECONDARY); r_bu.pack(fill=tk.X, padx=8, pady=3)
        app.btn_backup = tk.Button(r_bu, text="BACKUP", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_backup.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.btn_restore = tk.Button(r_bu, text="RESTORE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_restore.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        UIBuilder._re_bind_codare(app)

    @staticmethod
    def _re_bind_codare(app):
        app.btn_read_coding.configure(command=app._on_read_coding)
        app.btn_write_coding.configure(command=app._on_write_coding)
        app.btn_backup.configure(command=app._on_backup_coding)
        app.btn_restore.configure(command=app._on_restore_coding)

    @staticmethod
    def _actualizeaza_codari(app):
        for w in app._coding_widgets.values():
            w.destroy()
        app._coding_widgets.clear()
        ecu = app.combo_ecu.get()
        options = UIBuilder.CODING_OPTIONS.get(ecu, {})
        if not options:
            lbl = tk.Label(app._coding_frame, text="No coding options for this ECU", bg=UIBuilder._BG_SECONDARY,
                           fg=UIBuilder._FG_SECONDARY, font=("Segoe UI", 7))
            lbl.pack(fill=tk.X, padx=4, pady=2); app._coding_widgets["_noop"] = lbl; return
        for categorie, params in options.items():
            cat_lbl = tk.Label(app._coding_frame, text=f"  ▸ {categorie}", bg=UIBuilder._BG_SECONDARY,
                               fg=UIBuilder._ACCENT_ORANGE, font=("Segoe UI", 7, "bold"), anchor=tk.W)
            cat_lbl.pack(fill=tk.X, padx=6, pady=(4,0))
            app._coding_widgets[f"cat_{categorie}"] = cat_lbl
            for param_name, values in params:
                row = tk.Frame(app._coding_frame, bg=UIBuilder._BG_SECONDARY); row.pack(fill=tk.X, padx=10, pady=1)
                tk.Label(row, text=param_name, bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_PRIMARY,
                         font=("Segoe UI", 7), anchor=tk.W, width=28).pack(side=tk.LEFT)
                combo = ttk.Combobox(row, values=values, state="readonly", width=14)
                combo.set(values[0]); combo.pack(side=tk.RIGHT)
                app._coding_widgets[f"coding_{ecu}_{param_name}"] = combo

    @staticmethod
    def _construieste_centru(app, parent):
        centru = tk.Frame(parent, bg=UIBuilder._BG_PRIMARY)
        centru.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Info bar sus
        info = tk.Frame(centru, bg=UIBuilder._BG_SECONDARY, height=28,
                        highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        info.pack(fill=tk.X)
        tk.Frame(info, bg=UIBuilder._BORDER, width=1, height=28).pack(side=tk.LEFT)
        app.box_hw = tk.Label(info, text="HW: IDLE", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                              font=("Segoe UI", 7), padx=8)
        app.box_hw.pack(side=tk.LEFT)
        tk.Frame(info, bg=UIBuilder._BORDER, width=1, height=28).pack(side=tk.LEFT)
        app.box_vin = tk.Label(info, text="VIN: ---", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                               font=("Segoe UI", 7), padx=8)
        app.box_vin.pack(side=tk.LEFT)
        tk.Frame(info, bg=UIBuilder._BORDER, width=1, height=28).pack(side=tk.LEFT)
        app.box_rpm = tk.Label(info, text="RPM: 0", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_GREEN,
                               font=("Segoe UI", 7), padx=8)
        app.box_rpm.pack(side=tk.LEFT)
        tk.Frame(info, bg=UIBuilder._BORDER, width=1, height=28).pack(side=tk.LEFT)
        app.box_temp = tk.Label(info, text="TEMP: --°C", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_ORANGE,
                                font=("Segoe UI", 7), padx=8)
        app.box_temp.pack(side=tk.LEFT)

        # CAN + Stats info right
        app.lbl_can_status = tk.Label(info, text="CAN: STOPPED", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_RED,
                                      font=("Segoe UI", 7), padx=8)
        app.lbl_can_status.pack(side=tk.RIGHT)
        app.lbl_can_count = tk.Label(info, text="MSGS: 0", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                                     font=("Segoe UI", 7), padx=8)
        app.lbl_can_count.pack(side=tk.RIGHT)
        app.lbl_can_bus = tk.Label(info, text="LOAD: 0%", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                                   font=("Segoe UI", 7), padx=8)
        app.lbl_can_bus.pack(side=tk.RIGHT)
        app.lbl_anomaly = tk.Label(info, text="ANOM: 0", bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                                   font=("Segoe UI", 7), padx=8)
        app.lbl_anomaly.pack(side=tk.RIGHT)

        # Digital Twin — car sensor map
        dt_frame = tk.Frame(centru, bg=UIBuilder._BG_SECONDARY, height=230,
                            highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        dt_frame.pack(fill=tk.X, side=tk.TOP)
        dt_label = tk.Label(dt_frame, text="VEHICLE SENSOR MAP", bg=UIBuilder._BG_SECONDARY,
                            fg=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 7, "bold"))
        dt_label.pack(anchor=tk.W, padx=8, pady=(2, 0))
        app.canvas = tk.Canvas(dt_frame, bg=UIBuilder._BG_TERTIARY, height=200,
                               highlightthickness=0)
        app.canvas.pack(fill=tk.X, padx=4, pady=(0, 2))

        # Notebook central – 2 rows of tabs
        tab_container = tk.Frame(centru, bg=UIBuilder._BG_PRIMARY)
        tab_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        tab_row1 = tk.Frame(tab_container, bg=UIBuilder._BG_PRIMARY, height=32)
        tab_row1.pack(fill=tk.X)
        tab_row1.pack_propagate(False)
        tab_row2 = tk.Frame(tab_container, bg=UIBuilder._BG_PRIMARY, height=32)
        tab_row2.pack(fill=tk.X)
        tab_row2.pack_propagate(False)
        tab_content = tk.Frame(tab_container, bg=UIBuilder._BG_PRIMARY)
        tab_content.pack(fill=tk.BOTH, expand=True)

        TAB_NAMES_R1 = ["ECU Scan","DTC","Diagnosis","CAN Bus","Measuring","Guide","Wiring","Components","Log","Scripts","Benchmark"]
        TAB_NAMES_R2 = ["Firmware OTA","Plugins","Charts","Freeze Frame","Steering Cal","Injector QA","BMS/IBS Diag","ECU Replace","Service Reset","Battery Reg","Self Test"]
        TAB_ATTRS = [
            ("f_ecu","txt_scan","txt_topology",None),
            ("f_dtc","txt_dtcs",None,None),
            ("f_diag","txt_diagnostic",None,None),
            ("f_can","txt_can",None,None),
            ("f_meas","txt_meas",None,None),
            ("f_guide","txt_guide","combo_symptom","btn_guide_show"),
            ("f_wiring","txt_wiring","combo_wiring","btn_wiring"),
            ("f_comp","txt_comp","combo_component","btn_comp_on"),
            ("f_log","txt_log",None,None),
            ("f_scripts","txt_script","combo_script","btn_script_run"),
            ("f_bench","txt_bench",None,"btn_bench_run"),
            ("f_ota","txt_fw","combo_fw_marca","btn_fw_list"),
            ("f_plugins","txt_plugins",None,"btn_pl_scan"),
            ("f_charts","chart_frames","chart_scroll",None),
            ("f_ff","txt_ff","combo_ff_dtc","btn_ff_show"),
            ("f_steer","txt_steer","lbl_steer_step","btn_steer_record"),
            ("f_inj","txt_inj","combo_inj_engine","btn_inj_load"),
            ("f_bms","txt_bms",None,"btn_bms_read"),
            ("f_ecu_replace","txt_ecu_rep","combo_ecu_rep","btn_ecu_rep_show"),
            ("f_serv_reset","txt_service","combo_service","btn_service_reset"),
            ("f_batt_reg","txt_batt","combo_batt_type","btn_batt_reg"),
            ("f_selftest","txt_selftest",None,"btn_selftest_run"),
        ]

        app._tab_frames = {}
        app._tab_buttons = {}

        app._tab_frames = {}
        app._tab_buttons = {}
        all_tabs = TAB_NAMES_R1 + TAB_NAMES_R2
        for idx, name in enumerate(all_tabs):
            row = tab_row1 if idx < len(TAB_NAMES_R1) else tab_row2
            btn = tk.Button(row, text=name, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                            font=("Segoe UI", 8), bd=0, relief=tk.FLAT, padx=3, pady=2,
                            activebackground=UIBuilder._ACCENT_BLUE, activeforeground="#fff",
                            cursor="hand2",
                            command=lambda i=idx: UIBuilder._select_tab(app, i))
            btn.pack(side=tk.LEFT, padx=1)
            app._tab_buttons[name] = btn
        UIBuilder._select_tab(app, 0)

        # === ALL TAB CONTENT FRAMES ===
        f_ecu = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        f_ecu_t = tk.Frame(f_ecu, bg=UIBuilder._BG_PRIMARY); f_ecu_t.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_scan = tk.Text(f_ecu_t, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                               font=("Consolas", 10), bd=0, wrap=tk.WORD, relief=tk.FLAT)
        app.txt_scan.pack(fill=tk.BOTH, expand=True)
        app.txt_scan.insert(tk.END, ">> ECU scan results...\n")
        app.txt_topology = tk.Text(f_ecu, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                   font=("Consolas", 7), bd=0, height=5, wrap=tk.WORD)
        app.txt_topology.pack(fill=tk.X, padx=2, pady=(0, 2))
        app._tab_frames[0] = f_ecu

        f_dtc = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.txt_dtcs = tk.Text(f_dtc, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_RED,
                               font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_dtcs.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_dtcs.insert(tk.END, ">> No DTCs read yet.\n")
        app._tab_frames[1] = f_dtc

        f_diag = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.txt_diagnostic = tk.Text(f_diag, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                     font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_diagnostic.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_diagnostic.insert(tk.END, ">> AWAITING DIAGNOSTIC DATA...\n")
        app._tab_frames[2] = f_diag

        f_can = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        f_can_top = tk.Frame(f_can, bg=UIBuilder._BG_PRIMARY); f_can_top.pack(fill=tk.X, padx=2, pady=1)
        app.btn_can_start = tk.Button(f_can_top, text="START", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_can_start.pack(side=tk.LEFT, padx=1)
        app.btn_can_stop = tk.Button(f_can_top, text="STOP", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_can_stop.pack(side=tk.LEFT, padx=1)
        tk.Label(f_can_top, text="Filter ID:", bg=UIBuilder._BG_PRIMARY, fg=UIBuilder._FG_SECONDARY,
                 font=("Segoe UI", 7)).pack(side=tk.LEFT, padx=(10, 2))
        app.entry_can_filter = tk.Entry(f_can_top, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                        font=("Segoe UI", 7), width=10, insertbackground=UIBuilder._ACCENT_BLUE,
                                        bd=1, relief=tk.FLAT)
        app.entry_can_filter.pack(side=tk.LEFT, padx=2)
        app.entry_can_filter.insert(0, "0x000")
        app.btn_can_filter = tk.Button(f_can_top, text="SET", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_can_filter.pack(side=tk.LEFT, padx=1)
        app.btn_can_clear = tk.Button(f_can_top, text="CLR", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_can_clear.pack(side=tk.LEFT, padx=1)
        app.btn_can_export = tk.Button(f_can_top, text="EXPORT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_can_export.pack(side=tk.LEFT, padx=1)
        app.btn_can_stats = tk.Button(f_can_top, text="STATS", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_can_stats.pack(side=tk.LEFT, padx=1)
        app.txt_can = tk.Text(f_can, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_BLUE,
                              font=("Consolas", 7), bd=0, wrap=tk.WORD)
        app.txt_can.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_can.insert(tk.END, ">> CAN monitor stopped.\n")
        f_can_rec_top = tk.Frame(f_can, bg=UIBuilder._BG_PRIMARY)
        f_can_rec_top.pack(fill=tk.X, padx=4, pady=1)
        app.btn_can_record = tk.Button(f_can_rec_top, text="REC", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_can_record.pack(side=tk.LEFT, padx=1)
        app.btn_can_stop_rec = tk.Button(f_can_rec_top, text="STOP REC", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_can_stop_rec.pack(side=tk.LEFT, padx=1)
        app.btn_can_replay = tk.Button(f_can_rec_top, text="REPLAY", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_can_replay.pack(side=tk.LEFT, padx=1)
        app.combo_can_rec = ttk.Combobox(f_can_rec_top, values=[], state="readonly", width=18)
        app.combo_can_rec.pack(side=tk.LEFT, padx=1)
        app.btn_can_rec_refresh = tk.Button(f_can_rec_top, text="↻", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY))
        app.btn_can_rec_refresh.pack(side=tk.LEFT, padx=1)
        app.lbl_can_rec_status = tk.Label(f_can_rec_top, text="[IDLE]", bg=UIBuilder._BG_PRIMARY,
                                           fg=UIBuilder._FG_SECONDARY, font=("Segoe UI", 7))
        app.lbl_can_rec_status.pack(side=tk.LEFT, padx=4)
        app._tab_frames[3] = f_can

        f_meas = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.txt_meas = tk.Text(f_meas, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                               font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_meas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        from core.measuring_blocks import MeasuringBlocks
        app.txt_meas.insert(tk.END, MeasuringBlocks.format_all())
        app._tab_frames[4] = f_meas

        f_guide = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.combo_symptom = ttk.Combobox(f_guide, state="readonly", width=40)
        app.combo_symptom.pack(fill=tk.X, padx=4, pady=2)
        app.combo_symptom.set("Select symptom...")
        fg_b = tk.Frame(f_guide, bg=UIBuilder._BG_PRIMARY); fg_b.pack(fill=tk.X, padx=4)
        app.btn_guide_show = tk.Button(fg_b, text="SHOW DIAGNOSTIC", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_guide_show.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_guide_export = tk.Button(fg_b, text="EXPORT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_guide_export.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.txt_guide = tk.Text(f_guide, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                font=("Consolas", 7), bd=0, wrap=tk.WORD)
        app.txt_guide.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_guide.insert(tk.END, ">> Select symptom and press SHOW.\n")
        app._tab_frames[5] = f_guide

        f_wiring = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fw_top = tk.Frame(f_wiring, bg=UIBuilder._BG_PRIMARY); fw_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_wiring = ttk.Combobox(fw_top, values=["P0010","P0011","P0300","P0420","P0335","P0700","U0100","P1600","P0171","P0174","P0101","P0113","P0128","P0135","P0442","P0505","P0600","P0720","P0740","P1120","P1200","P1300","P1400","P1500","P2000","P2261","P2400","BMW_2A8B","BMW_29DC"],
                                        state="readonly", width=20)
        app.combo_wiring.set("P0300"); app.combo_wiring.pack(side=tk.LEFT)
        app.btn_wiring = tk.Button(fw_top, text="SHOW WIRING", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_wiring.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        app.txt_wiring = tk.Text(f_wiring, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                 font=("Consolas", 7), bd=0, wrap=tk.WORD)
        app.txt_wiring.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        from core.wiring import WiringDiagram
        app.txt_wiring.insert(tk.END, WiringDiagram.format_text("P0300"))
        app._tab_frames[6] = f_wiring

        f_comp = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.combo_component = ttk.Combobox(f_comp, state="readonly", width=30)
        app.combo_component.pack(fill=tk.X, padx=4, pady=2)
        app.combo_component.set("Select component...")
        fc_b = tk.Frame(f_comp, bg=UIBuilder._BG_PRIMARY); fc_b.pack(fill=tk.X, padx=4)
        app.btn_comp_on = tk.Button(fc_b, text="ON", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_comp_on.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_comp_off = tk.Button(fc_b, text="OFF", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_comp_off.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.btn_comp_test = tk.Button(fc_b, text="TEST", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_comp_test.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        app.txt_comp = tk.Text(f_comp, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_TEAL,
                               font=("Consolas", 7), bd=0, wrap=tk.WORD, height=5)
        app.txt_comp.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_comp.insert(tk.END, ">> Component activator ready.\n")
        app._tab_frames[7] = f_comp

        f_log = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.txt_log = tk.Text(f_log, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_SECONDARY,
                              font=("Consolas", 7), bd=0, wrap=tk.WORD)
        app.txt_log.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_log.insert(tk.END, ">> Log initialized.\n")
        app._tab_frames[8] = f_log

        f_scripts = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fsc_top = tk.Frame(f_scripts, bg=UIBuilder._BG_PRIMARY); fsc_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_script = ttk.Combobox(fsc_top, values=[], state="readonly", width=20)
        app.combo_script.pack(side=tk.LEFT, padx=1)
        app.btn_script_run = tk.Button(fsc_top, text="RUN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_script_run.pack(side=tk.LEFT, padx=1)
        app.btn_script_edit = tk.Button(fsc_top, text="EDIT", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_script_edit.pack(side=tk.LEFT, padx=1)
        app.btn_script_save = tk.Button(fsc_top, text="SAVE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_script_save.pack(side=tk.LEFT, padx=1)
        app.btn_script_new = tk.Button(fsc_top, text="NEW", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_script_new.pack(side=tk.LEFT, padx=1)
        app.btn_script_refresh = tk.Button(fsc_top, text="↻", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY))
        app.btn_script_refresh.pack(side=tk.LEFT, padx=1)
        app.txt_script = tk.Text(f_scripts, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                                 font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_script.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_script.insert(tk.END, "# Write diagnostic script here\n# Example:\n# scan()\n# clear_dtc()\n")
        app._tab_frames[9] = f_scripts

        f_bench = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fb_top = tk.Frame(f_bench, bg=UIBuilder._BG_PRIMARY); fb_top.pack(fill=tk.X, padx=4, pady=2)
        app.btn_bench_run = tk.Button(fb_top, text="COMPARE LIVE DATA", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_bench_run.pack(side=tk.LEFT, padx=1)
        app.btn_bench_health = tk.Button(fb_top, text="SYSTEM HEALTH", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_bench_health.pack(side=tk.LEFT, padx=1)
        app.txt_bench = tk.Text(f_bench, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_bench.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_bench.insert(tk.END, ">> Benchmark ready. Press COMPARE after connecting.\n")
        app._tab_frames[10] = f_bench

        f_ota = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fo_top = tk.Frame(f_ota, bg=UIBuilder._BG_PRIMARY); fo_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_fw_marca = ttk.Combobox(fo_top, values=["BMW","Mercedes"], state="readonly", width=10)
        app.combo_fw_marca.set("BMW")
        app.combo_fw_marca.pack(side=tk.LEFT)
        app.combo_fw_ecu = ttk.Combobox(fo_top, values=["DME","EGS","CAS","ME","ESP"], state="readonly", width=10)
        app.combo_fw_ecu.set("DME")
        app.combo_fw_ecu.pack(side=tk.LEFT, padx=2)
        app.btn_fw_list = tk.Button(fo_top, text="LIST", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_fw_list.pack(side=tk.LEFT, padx=1)
        app.btn_fw_download = tk.Button(fo_top, text="DOWNLOAD", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_fw_download.pack(side=tk.LEFT, padx=1)
        app.btn_fw_flash = tk.Button(fo_top, text="FLASH OTA", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_fw_flash.pack(side=tk.LEFT, padx=1)
        app.progress_fw = ttk.Progressbar(fo_top, length=150, mode="determinate")
        app.progress_fw.pack(side=tk.LEFT, padx=4)
        app.txt_fw = tk.Text(f_ota, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                             font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_fw.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_fw.insert(tk.END, ">> OTA firmware updater ready.\n")
        app._tab_frames[11] = f_ota

        f_plugins = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fpl_top = tk.Frame(f_plugins, bg=UIBuilder._BG_PRIMARY); fpl_top.pack(fill=tk.X, padx=4, pady=2)
        app.btn_pl_scan = tk.Button(fpl_top, text="SCAN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_pl_scan.pack(side=tk.LEFT, padx=1)
        app.btn_pl_reload = tk.Button(fpl_top, text="RELOAD ALL", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_pl_reload.pack(side=tk.LEFT, padx=1)
        app.btn_pl_open = tk.Button(fpl_top, text="OPEN FOLDER", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_pl_open.pack(side=tk.LEFT, padx=1)
        app.txt_plugins = tk.Text(f_plugins, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                  font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_plugins.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_plugins.insert(tk.END, ">> Plugin system ready. Press SCAN to discover plugins.\n")
        app._tab_frames[12] = f_plugins

        f_charts = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        app.chart_frames = {}
        chart_canvas_wrapper = tk.Frame(f_charts, bg=UIBuilder._BG_PRIMARY)
        chart_canvas_wrapper.pack(fill=tk.BOTH, expand=True)
        app.chart_scroll = tk.Canvas(chart_canvas_wrapper, bg=UIBuilder._BG_PRIMARY, highlightthickness=0)
        app.chart_scroll_inner = tk.Frame(app.chart_scroll, bg=UIBuilder._BG_PRIMARY)
        v_scroll = ttk.Scrollbar(chart_canvas_wrapper, orient=tk.VERTICAL, command=app.chart_scroll.yview)
        app.chart_scroll.configure(yscrollcommand=v_scroll.set)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        app.chart_scroll.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        app.chart_scroll.create_window((0,0), window=app.chart_scroll_inner, anchor=tk.NW, width=600)
        app.chart_scroll_inner.bind("<Configure>", lambda e: app.chart_scroll.configure(scrollregion=app.chart_scroll.bbox("all")))
        for key, cfg in [("RPM", "#58a6ff"), ("COOLANT", "#da3633"), ("OIL_TEMP", "#d29922"), ("INTAKE_TEMP", "#3fb950"), ("BOOST", "#7b2d8e"), ("LAMBDA", "#1f6feb"), ("BATTERY", "#3fb950"), ("FUEL_TRIM", "#da3633")]:
            row = tk.Frame(app.chart_scroll_inner, bg=UIBuilder._BG_TERTIARY, height=60, highlightbackground=UIBuilder._BORDER, highlightthickness=1)
            row.pack(fill=tk.X, padx=4, pady=2)
            row.pack_propagate(False)
            lbl = tk.Label(row, text=key, bg=UIBuilder._BG_TERTIARY, fg=cfg, font=("Segoe UI", 7, "bold"), width=8, anchor=tk.W)
            lbl.pack(side=tk.LEFT, padx=4)
            cnv = tk.Canvas(row, bg="#0a0e14", height=52, highlightthickness=0)
            cnv.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
            app.chart_frames[key] = {"canvas": cnv, "label": lbl, "color": cfg}
        app._tab_frames[13] = f_charts

        f_ff = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fff_top = tk.Frame(f_ff, bg=UIBuilder._BG_PRIMARY); fff_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_ff_dtc = ttk.Combobox(fff_top, state="readonly", width=16)
        app.combo_ff_dtc.pack(side=tk.LEFT, padx=1)
        app.btn_ff_show = tk.Button(fff_top, text="SHOW FF", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_ff_show.pack(side=tk.LEFT, padx=1)
        app.btn_ff_sim = tk.Button(fff_top, text="SIMULATE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_ff_sim.pack(side=tk.LEFT, padx=1)
        app.txt_ff = tk.Text(f_ff, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                             font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_ff.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_ff.insert(tk.END, ">> Select a DTC and press SHOW FF.\n")
        app._tab_frames[14] = f_ff

        f_steer = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fst_top = tk.Frame(f_steer, bg=UIBuilder._BG_PRIMARY); fst_top.pack(fill=tk.X, padx=4, pady=2)
        app.lbl_steer_step = tk.Label(fst_top, text="Step 1/6: Center steering wheel", bg=UIBuilder._BG_PRIMARY,
                                       fg=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 9, "bold"))
        app.lbl_steer_step.pack(fill=tk.X, padx=4)
        app.lbl_steer_angle = tk.Label(fst_top, text="Actual angle: 0°", bg=UIBuilder._BG_PRIMARY,
                                        fg=UIBuilder._FG_SECONDARY, font=("Segoe UI", 8))
        app.lbl_steer_angle.pack(fill=tk.X, padx=4)
        fst_b = tk.Frame(f_steer, bg=UIBuilder._BG_PRIMARY); fst_b.pack(fill=tk.X, padx=4, pady=4)
        app.btn_steer_record = tk.Button(fst_b, text="RECORD POSITION", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_steer_record.pack(side=tk.LEFT, padx=1)
        app.btn_steer_reset = tk.Button(fst_b, text="RESET", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_steer_reset.pack(side=tk.LEFT, padx=1)
        app.txt_steer = tk.Text(f_steer, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_steer.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_steer.insert(tk.END, ">> Follow steering calibration steps.\n")
        app._tab_frames[15] = f_steer

        f_inj = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fin_top = tk.Frame(f_inj, bg=UIBuilder._BG_PRIMARY); fin_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_inj_engine = ttk.Combobox(fin_top, values=["N47","M57","OM642","OM651"], state="readonly", width=10)
        app.combo_inj_engine.set("N47")
        app.combo_inj_engine.pack(side=tk.LEFT)
        app.btn_inj_load = tk.Button(fin_top, text="LOAD", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_inj_load.pack(side=tk.LEFT, padx=1)
        app.btn_inj_write = tk.Button(fin_top, text="WRITE CODING", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_inj_write.pack(side=tk.LEFT, padx=1)
        app.txt_inj = tk.Text(f_inj, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                              font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_inj.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_inj.insert(tk.END, ">> Select engine type, press LOAD to read injector correction values.\n")
        app._tab_frames[16] = f_inj

        f_bms = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fbms_top = tk.Frame(f_bms, bg=UIBuilder._BG_PRIMARY); fbms_top.pack(fill=tk.X, padx=4, pady=2)
        app.btn_bms_read = tk.Button(fbms_top, text="READ STATUS", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_bms_read.pack(side=tk.LEFT, padx=1)
        app.btn_bms_loadtest = tk.Button(fbms_top, text="LOAD TEST", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_bms_loadtest.pack(side=tk.LEFT, padx=1)
        app.btn_bms_sim = tk.Button(fbms_top, text="SIMULATE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_bms_sim.pack(side=tk.LEFT, padx=1)
        app.txt_bms = tk.Text(f_bms, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                              font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_bms.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_bms.insert(tk.END, ">> Battery Management System diagnostic ready.\n")
        app._tab_frames[17] = f_bms

        f_ecu_replace = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fer_top = tk.Frame(f_ecu_replace, bg=UIBuilder._BG_PRIMARY); fer_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_ecu_rep = ttk.Combobox(fer_top, values=["DME","EGS","CAS","FRM"], state="readonly", width=12)
        app.combo_ecu_rep.set("DME")
        app.combo_ecu_rep.pack(side=tk.LEFT, padx=1)
        app.btn_ecu_rep_show = tk.Button(fer_top, text="SHOW GUIDE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_ecu_rep_show.pack(side=tk.LEFT, padx=1)
        app.btn_ecu_rep_steps = tk.Button(fer_top, text="STEPS", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_ecu_rep_steps.pack(side=tk.LEFT, padx=1)
        app.txt_ecu_rep = tk.Text(f_ecu_replace, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                  font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_ecu_rep.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_ecu_rep.insert(tk.END, ">> Select an ECU and press SHOW GUIDE for replacement instructions.\n")
        app._tab_frames[18] = f_ecu_replace

        f_serv_reset = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fsr_top = tk.Frame(f_serv_reset, bg=UIBuilder._BG_PRIMARY); fsr_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_service = ttk.Combobox(fsr_top, values=["oil_service","brake_fluid","spark_plugs","coolant","adblue_dpf","tire_pressure","brake_pads","vehicle_check"], state="readonly", width=20)
        app.combo_service.set("oil_service")
        app.combo_service.pack(side=tk.LEFT, padx=1)
        app.btn_service_reset = tk.Button(fsr_top, text="RESET", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_service_reset.pack(side=tk.LEFT, padx=1)
        app.btn_service_list = tk.Button(fsr_top, text="LIST ALL", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_service_list.pack(side=tk.LEFT, padx=1)
        app.txt_service = tk.Text(f_serv_reset, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                                  font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_service.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_service.insert(tk.END, ">> Service reset ready. Select service and press RESET.\n")
        app._tab_frames[19] = f_serv_reset

        f_batt_reg = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fbr_top = tk.Frame(f_batt_reg, bg=UIBuilder._BG_PRIMARY); fbr_top.pack(fill=tk.X, padx=4, pady=2)
        app.combo_batt_type = ttk.Combobox(fbr_top, values=["AGM","EFB","Lithium","Standard"], state="readonly", width=10)
        app.combo_batt_type.set("AGM")
        app.combo_batt_type.pack(side=tk.LEFT, padx=1)
        app.combo_batt_cap = ttk.Combobox(fbr_top, values=["60Ah","70Ah","80Ah","90Ah","92Ah","105Ah","110Ah","120Ah"], state="readonly", width=8)
        app.combo_batt_cap.set("90Ah")
        app.combo_batt_cap.pack(side=tk.LEFT, padx=1)
        app.combo_batt_mfg = ttk.Combobox(fbr_top, values=["BMW","Varta","Bosch","Exide","Moll","Tudor"], state="readonly", width=8)
        app.combo_batt_mfg.set("BMW")
        app.combo_batt_mfg.pack(side=tk.LEFT, padx=1)
        app.btn_batt_reg = tk.Button(fbr_top, text="REGISTER", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
        app.btn_batt_reg.pack(side=tk.LEFT, padx=1)
        app.btn_batt_info = tk.Button(fbr_top, text="INFO", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_batt_info.pack(side=tk.LEFT, padx=1)
        app.txt_batt = tk.Text(f_batt_reg, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                               font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_batt.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_batt.insert(tk.END, ">> Advanced battery registration ready. Select type/capacity/manufacturer.\n")
        app._tab_frames[20] = f_batt_reg

        f_selftest = tk.Frame(tab_content, bg=UIBuilder._BG_PRIMARY)
        fstt_top = tk.Frame(f_selftest, bg=UIBuilder._BG_PRIMARY); fstt_top.pack(fill=tk.X, padx=4, pady=2)
        app.btn_selftest_run = tk.Button(fstt_top, text="RUN ALL TESTS", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_selftest_run.pack(side=tk.LEFT, padx=1)
        app.btn_selftest_can = tk.Button(fstt_top, text="TEST CAN", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_BLUE))
        app.btn_selftest_can.pack(side=tk.LEFT, padx=1)
        app.txt_selftest = tk.Text(f_selftest, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_PRIMARY,
                                   font=("Consolas", 10), bd=0, wrap=tk.WORD)
        app.txt_selftest.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        app.txt_selftest.insert(tk.END, ">> Module self-test ready. Press RUN ALL to test modules.\n")
        app._tab_frames[21] = f_selftest

        # Canvas osciloscop jos
        osc_frame = tk.Frame(centru, bg=UIBuilder._BG_SECONDARY, height=110,
                             highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        osc_frame.pack(fill=tk.X, side=tk.BOTTOM)
        app.lbl_nucleu = tk.Label(osc_frame, text="AI: Predictive Analysis Active",
                                  bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._ACCENT_BLUE,
                                  font=("Segoe UI", 7, "bold"))
        app.lbl_nucleu.pack(side=tk.LEFT, padx=8)
        app.canvas_osc = tk.Canvas(osc_frame, bg=UIBuilder._BG_TERTIARY, height=90,
                                   highlightthickness=0)
        app.canvas_osc.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=4, pady=2)

    @staticmethod
    def _actualizeaza_modele(app):
        marca = app.combo_marca.get()
        app.combo_model.configure(values=UIBuilder.MODELE_BMW if marca == "BMW" else UIBuilder.MODELE_MERCEDES)
        app.combo_model.set("X5 (E70)" if marca == "BMW" else "C-Class (W204)")

    @staticmethod
    def _construieste_status_bar(app):
        bar = tk.Frame(app.root, bg=UIBuilder._BG_SECONDARY, height=24,
                       highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        app.btn_export_pdf = tk.Button(bar, text="EXPORT PDF", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_export_pdf.pack(side=tk.LEFT, padx=4)
        app.btn_export_obdx = tk.Button(bar, text="EXPORT OBDX", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_TEAL))
        app.btn_export_obdx.pack(side=tk.LEFT, padx=2)
        app.btn_export_cdx = tk.Button(bar, text="EXPORT CDX", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_export_cdx.pack(side=tk.LEFT, padx=2)
        app.btn_touch_toggle = tk.Button(bar, text="TOUCH", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY))
        app.btn_license = tk.Button(bar, text="🔓 FREE", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY, width=10))
        app.btn_license.pack(side=tk.LEFT, padx=2)
        app.btn_update = tk.Button(bar, text="UPDATE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        app.btn_update.pack(side=tk.LEFT, padx=2)
        app.btn_qr_share = tk.Button(bar, text="QR SHARE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        app.btn_qr_share.pack(side=tk.LEFT, padx=2)
        app.btn_offline = tk.Button(bar, text="OFFLINE", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY))
        app.btn_offline.pack(side=tk.LEFT, padx=2)
        app.btn_theme_toggle = tk.Button(bar, text="THEME", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY))
        app.btn_theme_toggle.pack(side=tk.RIGHT, padx=2)
        app.btn_touch_toggle = tk.Button(bar, text="TOUCH", **UIBuilder._stil_btn(fg=UIBuilder._FG_SECONDARY))
        app.btn_touch_toggle.pack(side=tk.RIGHT, padx=2)
        app.combo_lang = ttk.Combobox(bar, values=["RO","EN","DE","FR"], state="readonly", width=4)
        app.combo_lang.set("RO")
        app.combo_lang.pack(side=tk.RIGHT, padx=4)
        app.lbl_status = tk.Label(bar, text="STATE: INITIALIZED", bg=UIBuilder._BG_SECONDARY,
                                  fg=UIBuilder._ACCENT_GREEN, font=("Segoe UI", 7), anchor=tk.W)
        app.lbl_status.pack(side=tk.LEFT, padx=10)
