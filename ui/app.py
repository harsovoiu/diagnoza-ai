import tkinter as tk
from tkinter import messagebox, ttk
import asyncio
import random
import threading
import math
import time
import os
from core.controller import DiagnosticController, HARDWARE_STATE
from core.license_manager import LicenseManager, TIER_LABELS, TIER_COLORS
from ui.builder import UIBuilder

SENSOR_MAP = {
    "front_left":    {"label": "DME",    "col": 2,  "row": 3,  "zone": "engine"},
    "front_right":   {"label": "EGS",    "col": 2,  "row": 5,  "zone": "trans"},
    "mid_left":      {"label": "ABS",    "col": 5,  "row": 2,  "zone": "chassis"},
    "mid_right":     {"label": "DSC",    "col": 5,  "row": 6,  "zone": "chassis"},
    "center":        {"label": "CAS",    "col": 5,  "row": 4,  "zone": "body"},
    "cabin_left":    {"label": "FRM",    "col": 8,  "row": 2,  "zone": "body"},
    "cabin_right":   {"label": "KOMBI",  "col": 8,  "row": 6,  "zone": "body"},
    "rear_left":     {"label": "IHKA",   "col": 11, "row": 3,  "zone": "climate"},
    "rear_right":    {"label": "SZL",    "col": 11, "row": 5,  "zone": "steering"},
    "rear_center":   {"label": "RDC",    "col": 11, "row": 4,  "zone": "tire"},
    "engine_top":    {"label": "O2-S1",  "col": 1,  "row": 2,  "zone": "sensor"},
    "engine_bot":    {"label": "O2-S2",  "col": 1,  "row": 6,  "zone": "sensor"},
    "exhaust":       {"label": "DPF",    "col": 13, "row": 4,  "zone": "exhaust"},
    "susp_front":    {"label": "EDC",    "col": 4,  "row": 1,  "zone": "susp"},
    "susp_rear":     {"label": "EHC",    "col": 10, "row": 1,  "zone": "susp"},
    "fuel":          {"label": "EKP",    "col": 3,  "row": 5,  "zone": "fuel"},
    "telematics":    {"label": "TCU",    "col": 9,  "row": 5,  "zone": "comms"},
}

SENSOR_KEYS = list(SENSOR_MAP.keys())

class AiDiagApp:
    def __init__(self, root):
        self.root = root
        self.is_streaming = False
        self.points = [50] * 120
        self.ideal_points = [50] * 120
        self.stream_counter = 0
        self.controller = DiagnosticController(api_key="")
        self._loop = None
        self._log_buffer = []
        self._anomaly_count = 0
        self._prediction_text = "All systems nominal"
        self._hex_status = {k: "normal" for k in SENSOR_KEYS}
        self._pulse_phase = 0
        self._sensor_data = {k: random.uniform(0.5, 1.0) for k in SENSOR_KEYS}
        self._chart_data = {}
        self._controller_inj = None
        self._recording_msgs = []

        UIBuilder.construieste_hud(self)
        self._bind_events()
        self._populeaza_simptoame()
        self._on_comp_select()
        self._on_snapshot_refresh()
        self._on_can_rec_refresh()
        self._on_ff_init()
        self._on_script_refresh()
        self._license = LicenseManager()
        self._license.set_on_change(lambda: self._refresh_license_ui())
        self._start_visual_stream()
        self._check_auto_update()

    def _start_visual_stream(self):
        self.is_streaming = True
        threading.Thread(target=self._stream_loop, daemon=True).start()

    def _populeaza_simptoame(self):
        symptoms = self.controller.get_diagnostic_symptoms()
        values = sorted([f"{k} - {v}" for k, v in symptoms.items()])
        self.combo_symptom.configure(values=values)
        if values:
            self.combo_symptom.set(values[0])

    def _on_ff_init(self):
        ffs = self.controller.freeze_frame.list_available()
        all_dtcs = ffs + ["P0010","P0011","P0300","P0420","P0335","P0700","U0100","P1600","P0171","P0101"]
        self.combo_ff_dtc.configure(values=sorted(set(all_dtcs)))
        self.combo_ff_dtc.set("P0300")

    def _check_auto_update(self):
        def on_update(version):
            self._log(f"Update v{version} available")
            self._notifica(f"Update v{version} available! Press UPDATE.", UIBuilder._ACCENT_ORANGE)
            self.btn_update.configure(text=f"⬇ {version}", fg=UIBuilder._ACCENT_GREEN)
        self.controller.auto_updater._on_update = on_update
        self.controller.auto_updater.check_background()

    def _on_update_click(self):
        latest = self.controller.auto_updater.get_latest_version()
        if not latest:
            self._log("No update available")
            return
        self._log(f"Downloading update v{latest}...")
        self.btn_update.configure(text="DL...", state="disabled")
        def progress(d, t):
            pct = int(d * 100 / t) if t else 0
            self.root.after(0, lambda: self.btn_update.configure(text=f"{pct}%"))
        def done():
            self.root.after(0, lambda: self._log("Update downloaded. Applying..."))
            ok = self.controller.auto_updater.apply_update(restart=True)
            if not ok:
                self.root.after(0, lambda: self._log("Update failed!"))
        threading.Thread(target=lambda: self._run_update(latest, progress, done), daemon=True).start()

    def _run_update(self, version, progress_cb, done_cb):
        path = self.controller.auto_updater.download_update(version, progress_cb)
        if path:
            done_cb()
        else:
            self.root.after(0, lambda: self._log("Download failed"))

    def _bind_events(self):
        self.btn_connect.configure(command=self._on_connect_hardware)
        self.btn_disconnect.configure(command=self._on_disconnect_hardware)
        self.btn_auto_detect.configure(command=self._on_auto_detect)
        self.btn_connect_vehicle.configure(command=self._on_connect_vehicle)
        self.btn_vin.configure(command=self._on_read_vin)
        self.btn_scan.configure(command=self._on_full_scan)
        self.btn_clear.configure(command=self._on_clear_dtc)
        self.btn_can_start.configure(command=self._on_can_start)
        self.btn_can_stop.configure(command=self._on_can_stop)
        self.btn_can_filter.configure(command=self._on_can_filter)
        self.btn_can_clear.configure(command=self._on_can_clear)
        self.btn_can_export.configure(command=self._on_can_export)
        self.btn_can_stats.configure(command=self._on_can_stats)
        self.btn_comp_on.configure(command=self._on_comp_activate)
        self.btn_comp_off.configure(command=self._on_comp_deactivate)
        self.btn_comp_test.configure(command=self._on_comp_test)
        self.btn_guide_show.configure(command=self._on_guide_show)
        self.btn_guide_export.configure(command=self._on_guide_export)
        self.btn_export_pdf.configure(command=self._on_export_report)
        self.btn_topology.configure(command=self._on_topology_scan)
        self.btn_plan_show.configure(command=self._on_plan_show)
        self.btn_plan_auto.configure(command=self._on_plan_auto)
        self.btn_flash_file.configure(command=self._on_flash_file)
        self.btn_flash_start.configure(command=self._on_flash_start)
        self.btn_snapshot_save.configure(command=self._on_snapshot_save)
        self.btn_snapshot_load.configure(command=self._on_snapshot_load)
        self.btn_snapshot_replay.configure(command=self._on_snapshot_replay)
        self.btn_snapshot_refresh.configure(command=self._on_snapshot_refresh)
        self.btn_wiring.configure(command=self._on_wiring_show)
        self.combo_marca.bind("<<ComboboxSelected>>", lambda e: self._on_marca_change())
        self.combo_component.bind("<<ComboboxSelected>>", lambda e: self._on_comp_select())
        # NOI bindings
        self.btn_script_run.configure(command=self._on_script_run)
        self.btn_script_edit.configure(command=self._on_script_edit)
        self.btn_script_save.configure(command=self._on_script_save)
        self.btn_script_new.configure(command=self._on_script_new)
        self.btn_script_refresh.configure(command=self._on_script_refresh)
        self.btn_bench_run.configure(command=self._on_bench_run)
        self.btn_bench_health.configure(command=self._on_bench_health)
        self.btn_fw_list.configure(command=self._on_fw_list)
        self.btn_fw_download.configure(command=self._on_fw_download)
        self.btn_fw_flash.configure(command=self._on_fw_flash)
        self.btn_pl_scan.configure(command=self._on_pl_scan)
        self.btn_pl_reload.configure(command=self._on_pl_reload)
        self.btn_pl_open.configure(command=self._on_pl_open)
        self.btn_export_obdx.configure(command=self._on_export_obdx)
        self.btn_export_cdx.configure(command=self._on_export_cdx)
        self.btn_touch_toggle.configure(command=self._on_touch_toggle)
        self.combo_lang.bind("<<ComboboxSelected>>", lambda e: self._on_lang_change())
        # NOI bindings Faza 2
        self.btn_ff_show.configure(command=self._on_ff_show)
        self.btn_ff_sim.configure(command=self._on_ff_sim)
        self.btn_steer_record.configure(command=self._on_steer_record)
        self.btn_steer_reset.configure(command=self._on_steer_reset)
        self.btn_inj_load.configure(command=self._on_inj_load)
        self.btn_inj_write.configure(command=self._on_inj_write)
        self.btn_bms_read.configure(command=self._on_bms_read)
        self.btn_bms_loadtest.configure(command=self._on_bms_loadtest)
        self.btn_bms_sim.configure(command=self._on_bms_sim)
        self.btn_qr_share.configure(command=self._on_qr_share)
        self.btn_theme_toggle.configure(command=self._on_theme_toggle)
        self.btn_vin_scan.configure(command=self._on_vin_scan)
        self.btn_can_record.configure(command=self._on_can_record)
        self.btn_can_stop_rec.configure(command=self._on_can_stop_rec)
        self.btn_can_replay.configure(command=self._on_can_replay)
        self.btn_can_rec_refresh.configure(command=self._on_can_rec_refresh)
        self.combo_inj_engine.bind("<<ComboboxSelected>>", lambda e: self._on_inj_load())
        self.btn_ecu_rep_show.configure(command=self._on_ecu_rep_show)
        self.btn_ecu_rep_steps.configure(command=self._on_ecu_rep_steps)
        self.btn_service_reset.configure(command=self._on_service_reset)
        self.btn_service_list.configure(command=self._on_service_list)
        self.btn_batt_reg.configure(command=self._on_batt_reg)
        self.btn_batt_info.configure(command=self._on_batt_info)
        self.btn_selftest_run.configure(command=self._on_selftest_run)
        self.btn_selftest_can.configure(command=self._on_selftest_can)
        self.btn_offline.configure(command=self._on_offline_toggle)
        self.btn_update.configure(command=self._on_update_click)
        self.btn_license.configure(command=self._on_license_click)

    def _log(self, msg):
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {msg}\n"
        self._log_buffer.append(line)
        self.txt_log.insert("1.0", line)
        if len(self._log_buffer) > 200:
            self._log_buffer.pop(0)

    def _notifica(self, msg, culoare="#00ff41"):
        self.lbl_notificari.configure(text=f">> {msg}", fg=culoare)
        self.root.after(5000, lambda: self.lbl_notificari.configure(text=""))

    def _actualizeaza_stare(self, text, culoare="#00ff41"):
        self.lbl_status.configure(text=f"STATE: {text}", fg=culoare)

    def _actualizeaza_hw_state(self):
        st = self.controller.state_label
        c = UIBuilder._ACCENT_GREEN if self.controller.is_hardware_connected else UIBuilder._ACCENT_RED
        self.lbl_hw_state.configure(text=f"STATE: {st}", fg=c)
        self.lbl_connection.configure(
            text=f"HW: {'ONLINE' if self.controller.is_hardware_connected else 'OFFLINE'}",
            fg=UIBuilder._ACCENT_GREEN if self.controller.is_hardware_connected else UIBuilder._ACCENT_RED
        )
        self.box_hw.configure(text=f"HW: {st}")

    def _on_connect_hardware(self):
        dll_path = self.entry_dll.get().strip()
        interface = self.combo_hw_interface.get()

        if interface == "OpenPort 2.0":
            dll_path = "op20pt32.dll"
        elif interface == "VXDiag":
            dll_path = "vxdiag32.dll"
        elif interface == "Scanmatik 2":
            dll_path = "scanmatik.dll"

        self._log(f"Loading DLL: {dll_path}")
        self._actualizeaza_stare("Loading DLL...")

        if self.controller.load_hardware_dll(dll_path):
            self._log(f"DLL loaded: {dll_path}")
            try:
                self.controller.connect_hardware()
                self._log(f"Device opened. J2534 API ready.")
                self._actualizeaza_stare("HW Ready", UIBuilder._VERDE_ACID)
                self._notifica("Hardware initialized successfully", UIBuilder._VERDE_ACID)
            except Exception as e:
                self._log(f"Hardware error: {e}")
                self._actualizeaza_stare(f"Error: {e}", UIBuilder._ROSU_SANGE)
                self._notifica(f"Hardware error: {e}", UIBuilder._ROSU_SANGE)
        else:
            self._log("Simulation mode: no J2534 DLL found")
            self._actualizeaza_stare("SIMULATION MODE", UIBuilder._PORTOCALIU)
            self._notifica("Running in simulation mode (no DLL)", UIBuilder._PORTOCALIU)

        self._actualizeaza_hw_state()

    def _on_disconnect_hardware(self):
        self._log("Disconnecting hardware...")
        if self.controller._state >= HARDWARE_STATE["CHANNEL_OPEN"]:
            try:
                self.controller.disconnect()
            except Exception:
                pass
        self.controller._state = HARDWARE_STATE["DISCONNECTED"]
        self.controller._marca_conectata = ""
        self._actualizeaza_stare("Disconnected", UIBuilder._ROSU_SANGE)
        self._actualizeaza_hw_state()
        self._notifica("Hardware disconnected", UIBuilder._TEAL_BIO)

    def _on_auto_detect(self):
        self._log("Auto-detecting vehicle...")
        self._actualizeaza_stare("Detecting...", UIBuilder._MOV_XENO)
        result = self.controller.auto_detect_vehicle()
        if result.get("status") == "success":
            marca = result["marca"]
            model = result.get("model", "")
            self._log(f"Detected: {marca} {model} (VIN: {result['vin']})")
            self.combo_marca.set(marca)
            UIBuilder._actualizeaza_modele(self)
            if model:
                opts = self.combo_model.cget("values")
                match = [o for o in opts if model.upper() in o.upper() or o.upper().startswith(model[:2])]
                self.combo_model.set(match[0] if match else opts[0] if opts else model)
            self.controller._marca_conectata = marca.upper()
            self.controller._vin = result.get("vin", "")
            self.controller.current_vin = self.controller._vin
            self.lbl_vin.configure(text=f"VIN: {result.get('vin', '--')}")
            self.box_vin.configure(text=f"⬡ VIN\n{result.get('vin', '--')[:17]}")
            self._actualizeaza_stare(f"Detected {marca}", UIBuilder._VERDE_ACID)
            self._notifica(f"Auto-detect: {marca} {model}", UIBuilder._VERDE_ACID)
            self._actualizeaza_hw_state()
            self.lbl_status_top.configure(text=f"●   {marca} {model} DETECTED   |   VIN: {result.get('vin', '')[:17]}", fg=UIBuilder._ACCENT_GREEN)
        else:
            self._log(f"Auto-detect failed: {result.get('message', 'unknown')}")
            if result.get("simulated"):
                self.combo_marca.set("BMW")
                UIBuilder._actualizeaza_modele(self)
                self.combo_model.set("X5 (E70)")
                self._log("Using simulated vehicle profile (BMW X5 E70)")
                self._notifica("Simulation mode: BMW X5 (E70)", UIBuilder._PORTOCALIU)
            else:
                self._notifica("Auto-detect failed", UIBuilder._ROSU_SANGE)

    def _on_connect_vehicle(self):
        marca = self.combo_marca.get()
        model = self.combo_model.get()
        self._log(f"Connecting to {marca} {model}...")

        try:
            self.controller.connect_vehicle(marca, model)
        except Exception:
            if self.controller._state < HARDWARE_STATE["DEVICE_OPEN"]:
                self._log("Simulation mode: virtual vehicle link established")
                self.controller._state = HARDWARE_STATE["DIAGNOSTIC_SESSION"]
                self.controller._marca_conectata = marca.upper()
                self.controller._vin = "WBAEX90000BMWTEST1"
            else:
                self._log(f"Connection error")
                self._actualizeaza_stare("Connection error", UIBuilder._ROSU_SANGE)
                self._notifica("Connection error", UIBuilder._ROSU_SANGE)
                self.lbl_status_top.configure(text="●   CONNECTION FAILED", fg=UIBuilder._ACCENT_RED)
                return

        self.lbl_vin.configure(text=f"VIN: {self.controller.vin or '--'}")
        self.box_vin.configure(text=f"⬡ VIN\n{self.controller.vin[:17] if self.controller.vin else '--'}")
        self._actualizeaza_stare(f"Connected to {marca}", UIBuilder._VERDE_ACID)
        self._actualizeaza_hw_state()
        self._notifica(f"Connected to {marca} {model}", UIBuilder._VERDE_ACID)
        self._log(f"Vehicle connected. VIN: {self.controller.vin}")
        self.lbl_status_top.configure(text=f"●   {marca} {model} CONNECTED   |   VIN: {self.controller.vin[:17] if self.controller.vin else ''}", fg=UIBuilder._ACCENT_GREEN)

    def _on_read_vin(self):
        if not self.controller.is_uds_connected:
            self._log("Not connected to vehicle. Run simulation.")
            self.lbl_vin.configure(text="VIN: WBAEX90000BMWTEST1")
            self.box_vin.configure(text="⬡ VIN\nWBAEX90000BMWTEST1")
            return
        try:
            vin = self.controller.vin
            self.lbl_vin.configure(text=f"VIN: {vin}")
            self.box_vin.configure(text=f"⬡ VIN\n{vin[:17] if vin else '--'}")
            self._log(f"VIN read: {vin}")
        except Exception as e:
            self._log(f"VIN error: {e}")

    def _on_full_scan(self):
        self._log("Starting full diagnostic scan...")
        self.txt_scan.delete("1.0", tk.END)
        self.txt_dtcs.delete("1.0", tk.END)
        self.txt_diagnostic.delete("1.0", tk.END)
        self.txt_diagnostic.insert(tk.END, ">> [CRITICAL] Initiating xenomorph neural scan...\n")

        try:
            result = self.controller.run_diagnostic_scan()
            self._display_scan_result(result)
        except Exception as e:
            self._log(f"Scan error: {e}")
            self._simulate_scan()

    def _simulate_scan(self):
        self._log("Simulating diagnostic scan...")
        result = {
            "vin": "WBAEX90000BMWTEST1",
            "marca": self.combo_marca.get(),
            "dtcs": [0x482A, 0x904B],
            "ecus": [
                {"ecu": "DME", "address": "0x7E0", "vin": "WBAEX90000BMWTEST1"},
                {"ecu": "EGS", "address": "0x7E1", "vin": ""},
                {"ecu": "ABS", "address": "0x7E2", "vin": ""},
                {"ecu": "FRM", "address": "0x7E3", "vin": ""},
                {"ecu": "CAS", "address": "0x7E4", "vin": ""},
                {"ecu": "KOMBI", "address": "0x7E5", "vin": ""},
            ],
            "ecu_info": {
                "0xF190": "WBAEX90000BMWTEST1",
                "0xF180": "1234567890",
                "0xF1A0": "A0B0C0D0E0F0",
            },
            "sursa": "SIMULATION",
        }
        self._display_scan_result(result)

    def _display_scan_result(self, result):
        self.txt_scan.delete("1.0", tk.END)
        scan_text = f"ECU SCAN RESULTS — {result.get('marca', 'UNKNOWN')}\n"
        scan_text += f"VIN: {result.get('vin', '--')}\n"
        scan_text += f"Source: {result.get('sursa', '--')}\n" + "=" * 50 + "\n"
        for ecu in result.get("ecus", []):
            scan_text += f"  [{ecu.get('address', '??')}] {ecu.get('ecu', '?')}: VIN={ecu.get('vin', '--')}\n"
        self.txt_scan.insert(tk.END, scan_text)

        self.txt_dtcs.delete("1.0", tk.END)
        dtcs = result.get("dtcs", [])
        if dtcs:
            marca = result.get("marca", "")
            from core.dtc_database import lookup_batch
            info_list = lookup_batch([f"{d >> 16:04X}" if isinstance(d, int) else d for d in dtcs], marca)
            dtc_text = f"DTCs FOUND: {len(dtcs)}\n" + "=" * 55 + "\n"
            for i, dtc in enumerate(dtcs):
                code = f"{dtc >> 16:04X}" if isinstance(dtc, int) else dtc
                info = info_list[i] if i < len(info_list) else {}
                desc = info.get("description", "Unknown DTC")
                sys = info.get("system", "?")
                sev = info.get("severity", 0)
                sev_str = {0:"?",1:"INFO",2:"MINOR",3:"MOD",4:"CRIT",5:"FATAL"}.get(sev, "?")
                dtc_text += f"  [{sev_str}] {code} [{sys}] {desc}\n"
                causes = info.get("causes", [])
                if causes:
                    dtc_text += f"          Causes: {'; '.join(causes[:3])}\n"
            self.txt_dtcs.insert(tk.END, dtc_text)
        else:
            self.txt_dtcs.insert(tk.END, "No DTCs found.\n")

        ai = result.get("analiza_ai")
        if ai:
            text = (
                f"⬡ XENOMORPH COGNITIVE REPORT — SOURCE: {result['sursa']}\n"
                f"{'═' * 60}\n"
                f"VISIBLE DTCs: {len(dtcs)}\n"
                f"{'═' * 60}\n"
            )
            if ai.get("posibile_cauze"):
                for c in ai["posibile_cauze"]:
                    text += f"  ⚀ {c}\n"
            self.txt_diagnostic.delete("1.0", tk.END)
            self.txt_diagnostic.insert(tk.END, text)

        self._notifica(f"Scan complete: {len(dtcs)} DTCs found", UIBuilder._TEAL_BIO)
        self._log(f"Scan complete. DTCs: {len(dtcs)}, ECUs: {len(result.get('ecus', []))}")

    def _on_clear_dtc(self):
        if not self.controller.is_uds_connected:
            messagebox.showinfo("SIMULATION", "DTCs cleared (simulated)")
            self._log("DTCs cleared (simulation)")
            return
        try:
            r = self.controller.clear_errors()
            self._log(f"Clear DTC: {r['message']}")
            self._notifica(r["message"], UIBuilder._VERDE_ACID)
        except Exception as e:
            self._log(f"Clear error: {e}")

    def _service_func_wrapper(self, func, nume):
        if not self.controller.is_uds_connected:
            messagebox.showinfo("SIMULATION", f"{nume} executed (simulated)")
            self._log(f"{nume} (simulation)")
            return
        try:
            r = func()
            self._log(f"{nume}: {r['message']}")
            self._notifica(r["message"], UIBuilder._VERDE_ACID if r["status"] == "success" else UIBuilder._ROSU_SANGE)
        except Exception as e:
            self._log(f"{nume} error: {e}")

    def _on_service_reset(self):
        self._service_func_wrapper(self.controller.service_reset, "Service Reset")

    def _on_battery_reg(self):
        cap = self.combo_battery.get()
        self._service_func_wrapper(lambda: self.controller.battery_registration(cap), "Battery Registration")

    def _on_dpf_regen(self):
        self._service_func_wrapper(self.controller.dpf_regeneration, "DPF Regeneration")

    def _on_brake_retract(self):
        mode = self.combo_brake.get()
        self._service_func_wrapper(lambda: self.controller.brake_caliper_retract(mode), f"Brake {mode}")

    def _on_adblue_reset(self):
        self._service_func_wrapper(self.controller.adblue_reset, "AdBlue Reset")

    def _on_tire_reset(self):
        self._service_func_wrapper(self.controller.tire_pressure_reset, "TPM Reset")

    def _on_read_coding(self):
        ecu = self.combo_ecu.get()
        if not self.controller.is_uds_connected:
            self._simuleaza_citire_codari(ecu)
            return
        try:
            r = self.controller.coding_read(ecu)
            if r["status"] == "success" and r.get("data"):
                hex_data = r["data"]
                self.input_hex.delete(0, tk.END)
                self.input_hex.insert(0, hex_data)
                self._log(f"Coding read from {ecu}: {hex_data}")
            else:
                self._log(f"Coding read from {ecu}: no data")
        except Exception as e:
            self._log(f"Coding read error: {e}")

    def _simuleaza_citire_codari(self, ecu):
        import random
        hex_data = "AA054D12000400000000FF7F0120"
        self.input_hex.delete(0, tk.END)
        self.input_hex.insert(0, hex_data)
        options = UIBuilder.CODING_OPTIONS.get(ecu, {})
        for categorie, params in options.items():
            for param_name, values in params:
                key = f"coding_{ecu}_{param_name}"
                combo = self._coding_widgets.get(key)
                if combo:
                    combo.set(random.choice(values))
        self._log(f"Coding read (simulated) from {ecu}")

    def _on_write_coding(self):
        ecu = self.combo_ecu.get()
        valori = {}
        options = UIBuilder.CODING_OPTIONS.get(ecu, {})
        for categorie, params in options.items():
            for param_name, _ in params:
                key = f"coding_{ecu}_{param_name}"
                combo = self._coding_widgets.get(key)
                if combo:
                    valori[param_name] = combo.get()

        hex_raw = self.input_hex.get().strip()
        if not hex_raw and not valori:
            messagebox.showwarning("Warning", "No coding data to write")
            return

        if not self.controller.is_uds_connected:
            msg = f"Coding written to {ecu}\n"
            for k, v in valori.items():
                msg += f"  {k} = {v}\n"
            messagebox.showinfo("SIMULATION", msg)
            self._log(f"Coding write (simulated) to {ecu}: {valori}")
            return
        try:
            if valori:
                from core.coding_db import encode_params
                encoded = encode_params(ecu, valori)
                if encoded:
                    hex_raw = encoded
            data = hex_raw if hex_raw else "AA054D12000400000000"
            r = self.controller.coding_write(ecu, data)
            self._log(f"Coding write to {ecu}: {r['message']}")
            self._notifica(r["message"], UIBuilder._VERDE_ACID)
        except Exception as e:
            self._log(f"Coding write error: {e}")

    def _on_backup_coding(self):
        ecu = self.combo_ecu.get()
        data = {
            "ecu": ecu,
            "hex": self.input_hex.get().strip(),
            "params": {},
            "marca": self.combo_marca.get(),
            "model": self.combo_model.get(),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        options = UIBuilder.CODING_OPTIONS.get(ecu, {})
        for categorie, params in options.items():
            for param_name, _ in params:
                key = f"coding_{ecu}_{param_name}"
                combo = self._coding_widgets.get(key)
                if combo:
                    data["params"][param_name] = combo.get()

        import json, os
        backup_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "coding")
        os.makedirs(backup_dir, exist_ok=True)
        marca = self.combo_marca.get().lower()
        fname = f"coding_{marca}_{ecu}_{time.strftime('%Y%m%d_%H%M%S')}.json"
        fpath = os.path.join(backup_dir, fname)
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        self._log(f"Coding backup saved: {fname}")
        self._notifica(f"Backup saved: {fname}", UIBuilder._TEAL_BIO)

    def _on_restore_coding(self):
        import json, os, tkinter.filedialog as fd
        backup_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "coding")
        os.makedirs(backup_dir, exist_ok=True)
        fpath = fd.askopenfilename(
            title="Select coding backup file",
            initialdir=backup_dir,
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not fpath:
            return
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            self._log(f"Restore error: {e}")
            messagebox.showerror("Restore Error", f"Could not load file:\n{e}")
            return

        ecu_restore = data.get("ecu", "")
        if ecu_restore:
            self.combo_ecu.set(ecu_restore)
            UIBuilder._actualizeaza_codari(self)
            self.root.after(100, lambda: self._aplica_restaurare(ecu_restore, data))
        else:
            self._aplica_restaurare(self.combo_ecu.get(), data)

        if data.get("hex"):
            self.input_hex.delete(0, tk.END)
            self.input_hex.insert(0, data["hex"])

        self._log(f"Coding restored from: {os.path.basename(fpath)}")
        self._notifica(f"Restored: {os.path.basename(fpath)}", UIBuilder._VERDE_ACID)

    def _aplica_restaurare(self, ecu, data):
        params = data.get("params", {})
        if not params:
            return
        options = UIBuilder.CODING_OPTIONS.get(ecu, {})
        for categorie, param_list in options.items():
            for param_name, values in param_list:
                key = f"coding_{ecu}_{param_name}"
                combo = self._coding_widgets.get(key)
                if combo and param_name in params:
                    val = params[param_name]
                    if val in combo.cget("values"):
                        combo.set(val)

    def _on_marca_change(self):
        UIBuilder._actualizeaza_modele(self)
        self._on_comp_select()

    def _on_comp_select(self):
        marca = self.combo_marca.get()
        comps = self.controller.component_activator.get_componente_available(marca)
        values = [f"{k} - {v['nume']}" for k, v in comps.items()]
        self.combo_component.configure(values=values)
        if values:
            self.combo_component.set(values[0])

    def _on_can_start(self):
        self.controller.can_monitor.clear_buffer()
        self.controller.can_monitor.add_listener(self._on_can_message)
        self.controller.can_monitor.start()
        self.lbl_can_status.configure(text="CAN: RUNNING", fg=UIBuilder._VERDE_ACID)
        self._log("CAN monitor started")

    def _on_can_stop(self):
        self.controller.can_monitor.stop()
        self.lbl_can_status.configure(text="CAN: STOPPED", fg=UIBuilder._ROSU_SANGE)
        self._log("CAN monitor stopped")

    def _on_can_filter(self):
        try:
            filt = int(self.entry_can_filter.get().strip(), 16)
            self.controller.can_monitor.set_filter(filt)
            self._log(f"CAN filter set: 0x{filt:03X}")
        except (ValueError, TypeError):
            self._log("Invalid CAN filter ID")

    def _on_can_clear(self):
        self.controller.can_monitor.clear_filter()
        self.entry_can_filter.delete(0, tk.END)
        self.entry_can_filter.insert(0, "0x000")
        self._log("CAN filter cleared")

    def _on_can_message(self, msg):
        self.txt_can.insert("1.0", str(msg) + "\n")
        if int(self.txt_can.index("end-1c").split(".")[0]) > 200:
            self.txt_can.delete("200.0", tk.END)
        count = len(self.controller.can_monitor.get_buffer())
        self.lbl_can_count.configure(text=f"MSGS: {count}")

    def _on_can_export(self):
        import os, tkinter.filedialog as fd
        path = fd.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv"), ("TXT", "*.txt")])
        if not path:
            return
        if path.endswith(".csv"):
            self.controller.can_monitor.export_csv(path)
        else:
            self.controller.can_monitor.export_txt(path)
        self._log(f"CAN log exported: {path}")
        self._notifica(f"CAN log saved", UIBuilder._TEAL_BIO)

    def _on_comp_activate(self):
        val = self.combo_component.get()
        key = val.split(" - ")[0] if " - " in val else ""
        if not key:
            return
        r = self.controller.component_activator.activeaza_componenta(key)
        self.txt_comp.insert("1.0", f">> {r['message']}\n")
        self._log(f"Component {key}: {r['message']}")

    def _on_comp_deactivate(self):
        val = self.combo_component.get()
        key = val.split(" - ")[0] if " - " in val else ""
        if not key:
            return
        r = self.controller.component_activator.dezactiveaza_componenta(key)
        self.txt_comp.insert("1.0", f">> {r['message']}\n")
        self._log(f"Component {key}: {r['message']}")

    def _on_comp_test(self):
        val = self.combo_component.get()
        key = val.split(" - ")[0] if " - " in val else ""
        if not key:
            return
        r = self.controller.component_activator.test_pompare(key)
        self.txt_comp.insert("1.0", f">> {r['message']}\n")
        self._log(f"Component test {key}: {r['message']}")

    def _on_guide_show(self):
        sympt = self.combo_symptom.get().split(" - ")[0] if " - " in self.combo_symptom.get() else self.combo_symptom.get()
        if not sympt or sympt == "Select symptom...":
            return
        details = self.controller.get_symptom_details(sympt)
        if not details:
            self.txt_guide.insert("1.0", ">> No details available\n")
            return
        self.txt_guide.delete("1.0", tk.END)
        text = f"⬡ SIMPTOM: {details.get('nume', sympt)}\n{'═' * 60}\n"
        text += "CAUZE POSIBILE:\n"
        for c in details.get("cauze_posibile", []):
            text += f"  • {c}\n"
        text += "\nDTC-URI ASOCIATE:\n"
        for dtc in details.get("dtc_asociate", []):
            text += f"  ⚠ {dtc}\n"
        text += "\nCOMPONENTE DE VERIFICAT:\n"
        for comp in details.get("componente_de_verificat", []):
            text += f"  → {comp}\n"
        text += f"\nRECOMANDARE:\n  {details.get('recomandare', 'N/A')}\n"
        self.txt_guide.insert(tk.END, text)

    def _on_guide_export(self):
        import os
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "reports")
        os.makedirs(base, exist_ok=True)
        ts = time.strftime("%Y%m%d_%H%M%S")
        path = os.path.join(base, f"guide_report_{ts}.txt")
        lines = self.txt_guide.get("1.0", tk.END).strip().split("\n")
        from core.report_exporter import ReportExporter
        ReportExporter.export_txt(path, lines)
        self._log(f"Guide report exported: {path}")
        self._notifica(f"Report saved: {os.path.basename(path)}", UIBuilder._VERDE_ACID)

    def _on_export_report(self):
        import os
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "reports")
        os.makedirs(base, exist_ok=True)
        ts = time.strftime("%Y%m%d_%H%M%S")
        marca = self.combo_marca.get().lower()
        path = os.path.join(base, f"report_{marca}_{ts}.pdf")
        try:
            fpath = self.controller.export_report("pdf", path)
            if os.path.exists(fpath):
                import subprocess
                os.startfile(fpath)
                self._log(f"Report exported and opened: {fpath}")
                self._notifica(f"PDF report opened", UIBuilder._VERDE_ACID)
            else:
                txt_path = fpath.replace(".pdf", ".txt")
                if os.path.exists(txt_path):
                    os.startfile(txt_path)
                    self._log(f"Report (TXT) exported: {txt_path}")
        except Exception as e:
            self._log(f"Export error: {e}")
            txt_path = path.replace(".pdf", ".txt")
            self.controller.export_report("txt", txt_path)
            self._log(f"Report (TXT) exported: {txt_path}")

    # === NOI HANDLERE ===

    def _on_topology_scan(self):
        self._log("Scanning vehicle topology...")
        self.txt_topology.delete("1.0", tk.END)
        self.txt_topology.insert(tk.END, ">> Scanning...\n")
        try:
            ecus = self.controller.topology_scan()
            text = f"ECUs found: {len(ecus)}\n"
            for e in ecus:
                text += f"  {e['address']} {e['name']:18s} [{e['bus']}]\n"
            self.txt_topology.delete("1.0", tk.END)
            self.txt_topology.insert(tk.END, text)
            self.lbl_topology.configure(text=f"ECUs: {len(ecus)}")
            self._log(f"Topology: {len(ecus)} ECUs on {len(set(e.get('bus','?') for e in ecus))} buses")
        except Exception as e:
            self._log(f"Topology error: {e}")
            self.txt_topology.insert(tk.END, f"Error: {e}\n")

    def _on_plan_show(self):
        plan_id = self.combo_plan.get()
        plan = self.controller.diagnostic_plans.get_plan(plan_id)
        if not plan:
            return
        self.txt_plan.delete("1.0", tk.END)
        text = f">> PLAN: {plan['name']}\n" + "=" * 55 + "\n"
        for step in plan.get("steps", []):
            text += f"  {step}\n"
        self.txt_plan.insert(tk.END, text)
        self._log(f"Plan shown: {plan['name']}")

    def _on_plan_auto(self):
        dtc_text = self.txt_dtcs.get("1.0", tk.END)
        if not dtc_text.strip():
            self._log("No DTCs to analyze for plan")
            return
        code_list = [f"P{d:04X}" if isinstance(d, int) else d for d in self.controller.run_diagnostic_scan().get("dtcs", [])]
        matched = self.controller.diagnostic_plans.find_plan_for_dtcs(code_list)
        if not matched:
            self.txt_plan.delete("1.0", tk.END)
            self.txt_plan.insert(tk.END, ">> No matching plan found for current DTCs\n")
            return
        best = matched[0]
        self.combo_plan.set(best["id"])
        self._on_plan_show()
        self._log(f"Auto plan match: {best['name']} (score: {best['score']})")

    def _on_wiring_show(self):
        code = self.combo_wiring.get()
        from core.wiring import WiringDiagram
        from core.wiring_ext import WiringDiagramsExtended
        text = WiringDiagram.format_text(code)
        if "No wiring diagram" in text:
            ext = WiringDiagramsExtended.format_text(code)
            if ext:
                text = ext
        self.txt_wiring.delete("1.0", tk.END)
        self.txt_wiring.insert(tk.END, text)
        self._log(f"Wiring shown for DTC {code}")

    def _on_can_stats(self):
        stats = self.controller.can_bus_stats()
        self.lbl_can_bus.configure(text=f"LOAD: {stats['bus_load_pct']}% ERR: {stats['errors']}")
        self._log(f"CAN bus stats: {stats['total_msgs']} msgs, {stats['unique_ids']} IDs, {stats['errors']} errors")

    def _on_flash_file(self):
        import tkinter.filedialog as fd
        path = fd.askopenfilename(
            title="Select firmware file",
            filetypes=[("Binary files", "*.bin"), ("HEX files", "*.hex"), ("All files", "*.*")]
        )
        if path:
            self._flash_filepath = path
            self.lbl_flash.configure(text=f"File: {os.path.basename(path)}")
            self._log(f"Flash file selected: {path}")
            self._notifica(f"Firmware: {os.path.basename(path)}", UIBuilder._TEAL_BIO)

    def _on_flash_start(self):
        if not hasattr(self, '_flash_filepath') or not self._flash_filepath:
            self._log("No flash file selected")
            messagebox.showwarning("Flash", "Select a .bin file first")
            return
        if not self.controller.is_uds_connected:
            self._log("Simulated flash programming...")
            self.progress_flash["maximum"] = 100
            for i in range(101):
                self.progress_flash["value"] = i
                self.root.update()
                threading.Event().wait(0.01)
            self.lbl_flash.configure(text="Flash complete (simulated)")
            self._log("Flash programming simulated successfully")
            messagebox.showinfo("SIMULATION", "Flash complete (simulated)")
            return
        try:
            with open(self._flash_filepath, "rb") as f:
                fw_data = f.read()
            def prog_cb(pos, total, seq, blocks):
                pct = int(pos / total * 100)
                self.progress_flash["value"] = pct
                self.lbl_flash.configure(text=f"Flashing... {pct}% (block {seq}/{blocks})")
                self.root.update()
            self._log(f"Starting flash: {len(fw_data)} bytes")
            self.lbl_flash.configure(text="Flashing...")
            ok = self.controller.flash_ecu(0x7E0, fw_data, prog_cb)
            self.progress_flash["value"] = 100
            if ok:
                self.lbl_flash.configure(text="Flash complete")
                self._log("Flash programming successful")
                self._notifica("Flash complete", UIBuilder._VERDE_ACID)
            else:
                self.lbl_flash.configure(text="Flash failed")
                self._log("Flash programming failed")
        except Exception as e:
            self._log(f"Flash error: {e}")
            self.lbl_flash.configure(text=f"Error: {e}")

    def _on_snapshot_save(self):
        self._log("Saving snapshot...")
        try:
            app_state = {
                "marca": self.combo_marca.get(),
                "model": self.combo_model.get(),
                "vin": self.controller.vin or "",
                "dtcs": self.controller.run_diagnostic_scan().get("dtcs", []) if self.controller.is_uds_connected else [],
                "ecus": [],
                "can_log": self.controller.can_monitor.get_buffer() if hasattr(self.controller.can_monitor, 'get_buffer') else [],
                "live_data": {},
                "coding": {},
            }
            path = self.controller.snapshot.save_snapshot(app_state)
            self._on_snapshot_refresh()
            self._log(f"Snapshot saved: {os.path.basename(path)}")
            self._notifica(f"Snapshot saved", UIBuilder._TEAL_BIO)
        except Exception as e:
            self._log(f"Snapshot save error: {e}")

    def _on_snapshot_load(self):
        import tkinter.filedialog as fd
        path = fd.askopenfilename(
            title="Load snapshot",
            filetypes=[("JSON", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return
        from core.snapshot import SessionSnapshot
        data = SessionSnapshot.load_snapshot(path)
        if data.get("marca"):
            self.combo_marca.set(data["marca"])
            UIBuilder._actualizeaza_modele(self)
        if data.get("vin"):
            self.lbl_vin.configure(text=f"VIN: {data['vin']}")
        self._log(f"Snapshot loaded: {os.path.basename(path)} ({data.get('timestamp','?')})")
        self._notifica(f"Snapshot loaded: {os.path.basename(path)}", UIBuilder._VERDE_ACID)

    def _on_snapshot_replay(self):
        sel = self.combo_snapshot.get()
        if not sel:
            return
        fname = sel.split("|")[0].strip()
        from core.snapshot import SessionSnapshot, ReplayEngine
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "snapshots")
        fpath = os.path.join(base, fname)
        if not os.path.exists(fpath):
            self._log(f"Snapshot not found: {fpath}")
            return
        data = SessionSnapshot.load_snapshot(fpath)
        engine = ReplayEngine(data)
        info = engine.get_info()
        self.txt_can.delete("1.0", tk.END)
        self.txt_can.insert(tk.END, f">> REPLAY: {info['marca']} @ {info['timestamp']}\n")
        self.txt_can.insert(tk.END, f">> DTCs: {info['dtc_count']}, CAN msgs: {info['can_count']}\n")
        dtcs = engine.get_dtcs()
        if dtcs:
            self.txt_dtcs.delete("1.0", tk.END)
            dtc_text = ">> DTCs from SNAPSHOT <<\n" + "=" * 55 + "\n"
            for d in dtcs:
                code = f"{d >> 16:04X}" if isinstance(d, int) else str(d)
                dtc_text += f"  {code}\n"
            self.txt_dtcs.insert(tk.END, dtc_text)
        self._log(f"Replaying snapshot: {fname}")
        self._notifica(f"Replaying: {fname}", UIBuilder._PORTOCALIU)

    def _on_snapshot_refresh(self):
        from core.snapshot import SessionSnapshot
        snaps = SessionSnapshot.list_snapshots(15)
        values = [f"{s['file']} | {s['timestamp']} | {s['vin']}" for s in snaps]
        self.combo_snapshot.configure(values=values)
        if values:
            self.combo_snapshot.set(values[0])

    def _on_injector_coding(self):
        self._service_func_wrapper(lambda: self.controller.service_injector_coding("0x00"), "Injector Coding")

    def _on_steering_calibrate(self):
        self._service_func_wrapper(self.controller.service_steering_calibrate, "Steering Calibration")

    def _on_trans_adapt(self):
        self._service_func_wrapper(self.controller.service_trans_adapt, "Trans Adaptation Reset")

    def _stream_loop(self):
        while self.is_streaming:
            try:
                self.root.winfo_exists()
            except tk.TclError:
                break
            t_ns = time.time_ns()
            rpm = random.randint(820, 2450) if not self.controller.is_uds_connected else 850
            temp_val = random.uniform(89, 95)
            press_val = random.uniform(4.9, 8.4)
            self.root.after(0, lambda r=rpm: self._actualizeaza_hud(r, temp_val, press_val))

            # Push to live chart
            self._chart_data = {
                "RPM": rpm,
                "COOLANT": temp_val,
                "OIL_TEMP": random.uniform(80, 115),
                "INTAKE_TEMP": random.uniform(15, 45),
                "BOOST": random.uniform(0.8, 1.5),
                "LAMBDA": random.uniform(0.97, 1.03),
                "BATTERY": random.uniform(12.0, 14.8),
                "FUEL_TRIM": random.uniform(-5, 8),
            }
            self.controller.live_chart.push_many(self._chart_data)
            if self.stream_counter % 3 == 0:
                self.root.after(0, self._redraw_charts)

            self.stream_counter += 1
            self._pulse_phase += 0.1

            if self.stream_counter % 5 == 0:
                self._simuleaza_senzori()

            # Anomalie random la fiecare ~30 frames
            if self.stream_counter % 37 == 0 and self._anomaly_count < 3:
                victim = random.choice(SENSOR_KEYS)
                self._hex_status[victim] = "anomaly"
                self._anomaly_count += 1
                self.root.after(0, lambda v=victim: self.txt_diagnostic.insert("1.0",
                    f"⚠ ANOMALIE DETECTATĂ în hexagonul {SENSOR_MAP[v]['label']} (senzor {v})\n"))

            if self.stream_counter % 73 == 0 and self._anomaly_count > 0:
                victim = random.choice([k for k, v in self._hex_status.items() if v == "anomaly"])
                self._hex_status[victim] = "normal"
                self._anomaly_count -= 1
                self.root.after(0, lambda v=victim: self.txt_diagnostic.insert("1.0",
                    f"✓ Hexagon {SENSOR_MAP[v]['label']} restabilit.\n"))

            # Unda osciloscopului principal
            ideal_val = 50 + int(math.sin(t_ns / 300000000) * 30)
            real_val = ideal_val + random.randint(-8, 8)
            if self._anomaly_count > 0:
                real_val += random.randint(-20, 20)
            self.points.append(real_val)
            self.points.pop(0)
            self.ideal_points.append(ideal_val)
            self.ideal_points.pop(0)

            self.root.after(0, self._deseneaza_cu_digital_twin)
            self.root.after(0, self._deseneaza_osciloscop_neural)
            self.root.after(0, self._actualizeaza_nucleu)

            threading.Event().wait(0.080)

    def _redraw_charts(self):
        for key, info in self.chart_frames.items():
            cnv = info["canvas"]
            w = cnv.winfo_width()
            if w < 10:
                w = 400
            h = cnv.winfo_height()
            if h < 10:
                h = 52
            cnv.delete("all")
            data = self.controller.live_chart.get_series(key)["data"]
            if len(data) < 2:
                continue
            cfg = {"max": 7000, "unit": ""}
            max_val = max(data) if data else 1
            min_val = min(data) if data else 0
            span = max_val - min_val or 1
            pts = []
            for i, v in enumerate(data):
                x = i * w / len(data)
                y = h - 4 - (v - min_val) / span * (h - 8)
                pts.append((x, y))
            if pts:
                for i in range(len(pts) - 1):
                    cnv.create_line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1],
                                    fill=info["color"], width=1.5)
            stats = self.controller.live_chart.get_statistics(key)
            cnv.create_text(w - 4, 2, anchor=tk.NE, text=f"{stats['current']} {cfg['unit']}",
                            fill=info["color"], font=("Segoe UI", 6))

    def _simuleaza_senzori(self):
        for k in SENSOR_KEYS:
            varia = random.uniform(-0.05, 0.05)
            self._sensor_data[k] = max(0.0, min(1.0, self._sensor_data[k] + varia))
            if self._hex_status[k] == "anomaly":
                self._sensor_data[k] = random.uniform(0.0, 0.3)

    def _actualizeaza_hud(self, rpm, temp, press):
        self.box_rpm.configure(text=f"RPM: {rpm}")
        self.box_temp.configure(text=f"TEMP: {temp:.0f}°C")
        self.lbl_auth.configure(text="UNLOCKED" if self.controller.state >= HARDWARE_STATE["AUTHENTICATED"] else "LOCKED",
                                fg=UIBuilder._ACCENT_GREEN if self.controller.state >= HARDWARE_STATE["AUTHENTICATED"] else UIBuilder._ACCENT_RED)

    def _deseneaza_cu_digital_twin(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else 700
        h = self.canvas.winfo_height() if self.canvas.winfo_height() > 20 else 200

        max_col = max(v["col"] for v in SENSOR_MAP.values())
        max_row = max(v["row"] for v in SENSOR_MAP.values())
        min_col = min(v["col"] for v in SENSOR_MAP.values())
        min_row = min(v["row"] for v in SENSOR_MAP.values())
        span_col = max_col - min_col + 1
        span_row = max_row - min_row + 1

        margin = 16
        col_w = (w - margin * 2) / (span_col + 1)
        row_h = (h - margin * 2) / (span_row + 1)
        hex_r = min(col_w * 0.35, row_h * 0.35, 18)
        hex_r = max(hex_r, 10)

        offset_x = margin
        offset_y = margin

        # Car body silhouette
        cx = offset_x + (min_col + span_col / 2) * col_w
        cy = offset_y + (min_row + span_row / 2) * row_h
        body_w = col_w * 3.5
        body_h = row_h * 2.5
        self.canvas.create_rectangle(cx - body_w / 2, cy - body_h / 2,
                                     cx + body_w / 2, cy + body_h / 2,
                                     outline=UIBuilder._BORDER, width=1,
                                     fill=UIBuilder._BG_TERTIARY, stipple="gray25")
        self.canvas.create_line(cx - body_w * 0.35, cy - body_h / 2,
                                cx - body_w * 0.25, cy - body_h / 2 - hex_r * 0.6,
                                fill=UIBuilder._BORDER, width=1)
        self.canvas.create_line(cx + body_w * 0.35, cy - body_h / 2,
                                cx + body_w * 0.25, cy - body_h / 2 - hex_r * 0.6,
                                fill=UIBuilder._BORDER, width=1)
        wind_w = body_w * 0.35
        self.canvas.create_rectangle(cx - wind_w / 2, cy - body_h / 2 - hex_r * 0.7,
                                     cx + wind_w / 2, cy - body_h / 2 - hex_r * 0.3,
                                     fill=UIBuilder._ACCENT_BLUE, outline="")

        # Flux lines between sensors
        conexiuni = [
            ("front_left", "mid_left"), ("front_right", "mid_right"),
            ("mid_left", "center"), ("mid_right", "center"),
            ("center", "cabin_left"), ("center", "cabin_right"),
            ("cabin_left", "rear_left"), ("cabin_right", "rear_right"),
            ("center", "fuel"), ("rear_center", "exhaust"),
            ("mid_left", "engine_top"), ("mid_right", "engine_bot"),
            ("front_left", "engine_top"), ("front_right", "engine_bot"),
            ("front_left", "susp_front"), ("front_right", "susp_front"),
            ("rear_left", "susp_rear"), ("rear_right", "susp_rear"),
            ("telematics", "cabin_right"),
        ]
        for a, b in conexiuni:
            if a in SENSOR_MAP and b in SENSOR_MAP:
                ca, cb = SENSOR_MAP[a], SENSOR_MAP[b]
                x1 = offset_x + ca["col"] * col_w
                y1 = offset_y + ca["row"] * row_h
                x2 = offset_x + cb["col"] * col_w
                y2 = offset_y + cb["row"] * row_h
                intens = (self._sensor_data.get(a, 0.5) + self._sensor_data.get(b, 0.5)) / 2
                c = UIBuilder._ACCENT_BLUE if intens > 0.4 else UIBuilder._BG_TERTIARY
                w_line = int(1.5 + intens * 3)
                self.canvas.create_line(x1, y1, x2, y2, fill=c, width=w_line)

        # Sensor nodes
        for key, cfg in SENSOR_MAP.items():
            x = offset_x + cfg["col"] * col_w
            y = offset_y + cfg["row"] * row_h
            stare = self._hex_status.get(key, "normal")
            val = self._sensor_data.get(key, 0.5)
            if stare == "anomaly":
                fill_c = UIBuilder._ACCENT_ORANGE
                outline = "#fff"
                r = hex_r + 4
                for g in range(3, 0, -1):
                    self.canvas.create_oval(x - r - g * 3, y - r - g * 3,
                                            x + r + g * 3, y + r + g * 3,
                                            outline="", fill=["#3a2a00","#2a1a00","#1a0a00"][g-1])
            else:
                if val > 0.7:
                    fill_c = UIBuilder._ACCENT_GREEN
                elif val > 0.4:
                    fill_c = UIBuilder._BG_TERTIARY
                else:
                    fill_c = UIBuilder._BG_SECONDARY
                outline = UIBuilder._BORDER
                r = hex_r
            self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=fill_c, outline=outline, width=2)
            self.canvas.create_text(x, y, text=cfg["label"], fill=UIBuilder._FG_PRIMARY,
                                    font=("Segoe UI", int(max(7, hex_r * 0.55)), "bold"))

        # AI nucleus center pulse
        ncx = offset_x + (min_col + max_col) / 2 * col_w
        ncy = offset_y + (min_row + max_row) / 2 * row_h
        pulse_r = hex_r * 0.5 + int(math.sin(self._pulse_phase * 2) * hex_r * 0.3)
        self.canvas.create_oval(ncx - pulse_r, ncy - pulse_r, ncx + pulse_r, ncy + pulse_r,
                                outline=UIBuilder._ACCENT_BLUE, fill=UIBuilder._BG_TERTIARY, width=2)
        inner_r = max(3, hex_r * 0.15)
        self.canvas.create_oval(ncx - inner_r, ncy - inner_r, ncx + inner_r, ncy + inner_r,
                                fill=UIBuilder._ACCENT_BLUE, outline="")

        # Legend
        self.canvas.create_text(4, 2, anchor=tk.NW,
                                text=f"SENS: {len(SENSOR_KEYS)}  ⚠ {self._anomaly_count}",
                                fill=UIBuilder._FG_SECONDARY, font=("Segoe UI", 7))

    def _deseneaza_fluxuri(self, w, h, ox, oy, cw, rh):
        conexiuni = [
            ("front_left", "mid_left"), ("front_right", "mid_right"),
            ("mid_left", "center"), ("mid_right", "center"),
            ("center", "cabin_left"), ("center", "cabin_right"),
            ("cabin_left", "rear_left"), ("cabin_right", "rear_right"),
            ("mid_left", "engine_top"), ("mid_right", "engine_bot"),
            ("front_left", "engine_top"), ("front_right", "engine_bot"),
            ("front_left", "susp_front"), ("front_right", "susp_front"),
            ("rear_left", "susp_rear"), ("rear_right", "susp_rear"),
            ("center", "fuel"), ("rear_center", "exhaust"),
            ("cabin_left", "telematics"), ("cabin_right", "telematics"),
        ]
        for a, b in conexiuni:
            if a in SENSOR_MAP and b in SENSOR_MAP:
                ca, cb = SENSOR_MAP[a], SENSOR_MAP[b]
                x1, y1 = ox + ca["col"] * cw, oy + ca["row"] * rh
                x2, y2 = ox + cb["col"] * cw, oy + cb["row"] * rh
                intensitate = (self._sensor_data.get(a, 0.5) + self._sensor_data.get(b, 0.5)) / 2
                culoare = "#00ff41" if intensitate > 0.4 else "#002a0a"
                self.canvas.create_line(x1, y1, x2, y2, fill=culoare, width=1)

    def _deseneaza_osciloscop_neural(self):
        self.canvas_osc.delete("all")
        w = self.canvas_osc.winfo_width() if self.canvas_osc.winfo_width() > 1 else 700
        h = self.canvas_osc.winfo_height() if self.canvas_osc.winfo_height() > 10 else 30
        step = w / len(self.points)

        rpm_val = random.randint(820, 2450) if not self.controller.is_uds_connected else 850
        temp_val = random.uniform(89, 95)
        scaled_rpm = 15 + (rpm_val - 800) / 2000 * 15
        scaled_temp = 2 + (temp_val - 80) / 30 * 25
        self._rpm_points = getattr(self, '_rpm_points', [20]*120)
        self._temp_points = getattr(self, '_temp_points', [10]*120)
        self._rpm_points.append(scaled_rpm)
        self._rpm_points.pop(0)
        self._temp_points.append(scaled_temp)
        self._temp_points.pop(0)

        for i in range(len(self.ideal_points) - 1):
            x1, y1 = i * step, self.ideal_points[i]
            x2, y2 = (i + 1) * step, self.ideal_points[i+1]
            self.canvas_osc.create_line(x1, y1, x2, y2, fill=UIBuilder._ACCENT_GREEN, width=1, dash=(3, 2))
        for i in range(len(self._rpm_points) - 1):
            x1, y1 = i * step, self._rpm_points[i]
            x2, y2 = (i + 1) * step, self._rpm_points[i+1]
            self.canvas_osc.create_line(x1, y1, x2, y2, fill=UIBuilder._ACCENT_ORANGE, width=1)
        for i in range(len(self._temp_points) - 1):
            x1, y1 = i * step, self._temp_points[i]
            x2, y2 = (i + 1) * step, self._temp_points[i+1]
            self.canvas_osc.create_line(x1, y1, x2, y2, fill=UIBuilder._ACCENT_RED, width=1)
        for i in range(len(self.points) - 1):
            x1, y1 = i * step, self.points[i]
            x2, y2 = (i + 1) * step, self.points[i+1]
            culoare = UIBuilder._ACCENT_ORANGE if self._anomaly_count > 0 else UIBuilder._ACCENT_BLUE
            self.canvas_osc.create_line(x1, y1, x2, y2, fill=culoare, width=2)

        status = f"⚠ {self._anomaly_count}" if self._anomaly_count > 0 else "OK"
        c = UIBuilder._ACCENT_ORANGE if self._anomaly_count > 0 else UIBuilder._ACCENT_GREEN
        self.canvas_osc.create_text(4, 2, anchor=tk.NW, text=f"RPM:{rpm_val} T:{temp_val:.0f}°C [{status}]",
                                    fill=c, font=("Segoe UI", 6))
        self.canvas_osc.create_text(w - 4, 2, anchor=tk.NE, text="RPM TEMP IDEAL REAL",
                                    fill=UIBuilder._FG_SECONDARY, font=("Segoe UI", 5))

    def _actualizeaza_nucleu(self):
        if self._anomaly_count > 0:
            text = f"AI: ⚠ {self._anomaly_count} ANOMALIES  |  PREDICTION: WEAR 80% COMPONENT #0x{random.randint(100,999):03X}"
            self.lbl_nucleu.configure(fg="#d29922")
        else:
            text = "AI: PREDICTIVE ANALYSIS ACTIVE  |  ALL SYSTEMS NOMINAL"
            self.lbl_nucleu.configure(fg=UIBuilder._ACCENT_BLUE)
        self.lbl_nucleu.configure(text=text)
        self.lbl_anomaly.configure(text=f"ANOM: {self._anomaly_count}")

    def _deseneaza_hexagon(self, cx, cy, r, fill, canvas=None):
        c = canvas or self.canvas
        pts = []
        for i in range(6):
            a = math.radians(60 * i - 30)
            pts.append(cx + r * math.cos(a))
            pts.append(cy + r * math.sin(a))
        c.create_polygon(*pts, outline=fill, fill="", width=1)

    # === NOI HANDLERS ===
    def _on_script_refresh(self):
        scripts = self.controller.diag_script.list_scripts()
        self.combo_script.configure(values=scripts)
        if scripts:
            self.combo_script.set(scripts[0])
        self._log(f"Scripts found: {len(scripts)}")

    def _on_script_run(self):
        name = self.combo_script.get()
        if not name:
            return
        result = self.controller.diag_script.run_script_file(name)
        self.txt_script.delete("1.0", tk.END)
        if result["status"] == "ok":
            self.txt_script.insert(tk.END, result["output"] or "Script executed successfully.\n")
            self._log(f"Script '{name}' OK")
        else:
            self.txt_script.insert(tk.END, f"ERROR: {result['error']}\n{result.get('traceback','')}")
            self._log(f"Script '{name}' error: {result['error']}")

    def _on_script_edit(self):
        name = self.combo_script.get()
        if not name:
            return
        code = self.controller.diag_script.load_script(name)
        self.txt_script.delete("1.0", tk.END)
        self.txt_script.insert(tk.END, code or "# Empty script\n")

    def _on_script_save(self):
        name = self.combo_script.get()
        if not name:
            name = "custom_script"
        code = self.txt_script.get("1.0", tk.END).strip()
        if not code:
            return
        self.controller.diag_script.save_script(name, code)
        self._log(f"Script '{name}' saved")
        self._on_script_refresh()

    def _on_script_new(self):
        self.txt_script.delete("1.0", tk.END)
        self.txt_script.insert(tk.END, "# New diagnostic script\n# Use scan(), clear_dtc(), read_vin(), predict(dtcs), etc.\n")

    def _on_bench_run(self):
        values = {
            "coolant_temp": random.uniform(78, 98),
            "oil_temp": random.uniform(85, 115),
            "intake_temp": random.uniform(15, 45),
            "rpm": random.uniform(680, 820),
            "lambda": random.uniform(0.97, 1.03),
            "battery_voltage": random.uniform(12.5, 14.5),
        }
        marca = self.controller.marca_conectata or "BMW"
        ecu = "DME"
        results = self.controller.benchmark.compare_all(marca, ecu, values)
        self.txt_bench.delete("1.0", tk.END)
        out = f"=== ECU Benchmark: {marca} {ecu} ===\n\n"
        for r in results:
            icon = "✓" if r["status"] == "ok" else "✗"
            out += f"  {icon} {r['param']}: {r['value']}  [spec: {r['spec']}]"
            if r["status"] == "out_of_range":
                out += f"  (deviation: {r['deviation_pct']}%)"
            out += "\n"
        self.txt_bench.insert(tk.END, out)
        self._log(f"Benchmark: {sum(1 for r in results if r['status']=='ok')}/{len(results)} OK")

    def _on_bench_health(self):
        values = {
            "coolant_temp": random.uniform(78, 98),
            "oil_temp": random.uniform(85, 115),
            "intake_temp": random.uniform(15, 45),
            "rpm": random.uniform(680, 820),
            "lambda": random.uniform(0.97, 1.03),
            "battery_voltage": random.uniform(12.5, 14.5),
        }
        marca = self.controller.marca_conectata or "BMW"
        health = self.controller.benchmark.get_system_health(marca, "DME", values)
        self.txt_bench.delete("1.0", tk.END)
        out = f"=== SYSTEM HEALTH: {health['health_pct']}% ===\n"
        out += f"  OK: {health['ok']}  |  Out of range: {health['out_of_range']}  |  Total: {health['total']}\n\n"
        for d in health["details"]:
            icon = "✓" if d["status"] == "ok" else "✗"
            out += f"  {icon} {d['param']}: {d['value']} (spec: {d['spec']})\n"
        self.txt_bench.insert(tk.END, out)

    def _on_fw_list(self):
        marca = self.combo_fw_marca.get()
        available = self.controller.ota_firmware.list_available(marca)
        self.txt_fw.delete("1.0", tk.END)
        out = f"=== Available firmware for {marca} ===\n\n"
        for a in available:
            out += f"  {a['ecu']:10s} | {a['version']:8s} | {a['size_mb']}\n"
        self.txt_fw.insert(tk.END, out)
        self._log(f"OTA firmware list for {marca}: {len(available)} entries")

    def _on_fw_download(self):
        marca = self.combo_fw_marca.get()
        ecu = self.combo_fw_ecu.get()
        self.txt_fw.delete("1.0", tk.END)
        self.txt_fw.insert(tk.END, f"Downloading {marca} {ecu} firmware...\n")

        def progress(downloaded, total, msg):
            pct = int(downloaded / total * 100) if total > 0 else 0
            self.progress_fw["value"] = pct
            self.root.update_idletasks()

        fpath = self.controller.ota_firmware.download_firmware(marca, ecu, progress)
        if fpath:
            verified = self.controller.ota_firmware.verify_firmware(fpath)
            self.txt_fw.insert(tk.END, f"Downloaded: {fpath}\n")
            self.txt_fw.insert(tk.END, f"SHA256 verify: {'PASS' if verified else 'FAIL'}\n")
            self._log(f"Firmware downloaded: {fpath}")
        else:
            self.txt_fw.insert(tk.END, "Download failed (no internet or no firmware found)\n")
        self.progress_fw["value"] = 0

    def _on_fw_flash(self):
        marca = self.combo_fw_marca.get()
        ecu = self.combo_fw_ecu.get()
        self._log(f"OTA flash for {marca} {ecu} not yet supported with real HW")
        self.txt_fw.insert(tk.END, f"OTA flash initiated for {marca} {ecu}...\n")
        self.txt_fw.insert(tk.END, "Use local .bin file via FLASH ECU button instead.\n")

    def _on_pl_scan(self):
        plugins = self.controller.plugins.discover()
        self.txt_plugins.delete("1.0", tk.END)
        out = f"=== Plugins found: {len(plugins)} ===\n\n"
        for p in self.controller.plugins.list_plugins():
            status = "✓" if p["status"] == "loaded" else "✗"
            hooks = ", ".join(p["hooks"]) if p["hooks"] else "none"
            out += f"  {status} {p['name']:20s} [{p['status']}] hooks: {hooks}\n"
            if p["error"]:
                out += f"       error: {p['error']}\n"
        self.txt_plugins.insert(tk.END, out)
        self._log(f"Plugin scan: {len(plugins)} found")

    def _on_pl_reload(self):
        self.controller.plugins.unload_all()
        self._on_pl_scan()
        self._log("Plugins reloaded")

    def _on_pl_open(self):
        import subprocess
        plugin_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plugins")
        os.makedirs(plugin_dir, exist_ok=True)
        subprocess.Popen(["explorer", os.path.normpath(plugin_dir)])

    def _on_export_obdx(self):
        fpath = self.controller.export_obdx(fmt="obdx")
        if fpath:
            self._log(f"OBDX exported: {fpath}")
            self._notifica(f"OBDX report saved: {os.path.basename(fpath)}", UIBuilder._ACCENT_GREEN)
        else:
            self._log("OBDX export failed")

    def _on_export_cdx(self):
        fpath = self.controller.export_obdx(fmt="cdx")
        if fpath:
            self._log(f"CDX exported: {fpath}")
            self._notifica(f"CDX report saved: {os.path.basename(fpath)}", UIBuilder._ACCENT_GREEN)
        else:
            self._log("CDX export failed")

    def _on_touch_toggle(self):
        from core.touch_mode import TouchMode
        enabled = TouchMode.toggle()
        if enabled:
            self.btn_touch_toggle.configure(bg=UIBuilder._ACCENT_BLUE, fg="#fff", text="TOUCH ✓")
        else:
            self.btn_touch_toggle.configure(bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_SECONDARY, text="TOUCH")
        self._log(f"Touch mode: {'ON' if enabled else 'OFF'}")

    def _on_lang_change(self):
        lang = self.combo_lang.get()
        from core.i18n import I18n
        I18n.set_lang(lang)
        self._log(f"Language: {lang}")
        self._notifica(f"Limba setată: {lang}", UIBuilder._ACCENT_BLUE)

    # === NOI HANDLERS FAZA 2 ===
    def _on_ff_show(self):
        dtc = self.combo_ff_dtc.get()
        if not dtc:
            return
        text = self.controller.freeze_frame.decode(dtc)
        self.txt_ff.delete("1.0", tk.END)
        self.txt_ff.insert(tk.END, text)
        self._log(f"Freeze frame for {dtc}")

    def _on_ff_sim(self):
        dtc = self.combo_ff_dtc.get() or "P0300"
        ff = self.controller.freeze_frame.simulate_freeze(dtc)
        self.txt_ff.delete("1.0", tk.END)
        out = f"=== Simulated Freeze Frame: {dtc} ===\n\n"
        for k, v in ff.items():
            if k.startswith("_"):
                continue
            out += f"  {k.replace('_',' ').title():30s}: {v}\n"
        self.txt_ff.insert(tk.END, out)

    def _on_steer_record(self):
        import random
        actual = random.uniform(-5, 5)
        result = self.controller.steering_cal.record_step(actual)
        self.lbl_steer_angle.configure(text=f"Actual angle: {actual:.1f}°")
        if result["status"] == "complete":
            self.lbl_steer_step.configure(text="✓ Calibration complete!", fg=UIBuilder._ACCENT_GREEN)
            self.txt_steer.insert(tk.END, self.controller.steering_cal.get_summary() + "\n")
        elif result["status"] == "next":
            ns = result["next_step"]
            self.lbl_steer_step.configure(text=f"Step {ns['step']}/{self.controller.steering_cal.total_steps}: {ns['instruction']}")
            self.txt_steer.insert(tk.END, f"  ✓ Step {result['result']['step']}: {result['result']['actual']}° (passed)\n")
        else:
            self.txt_steer.insert(tk.END, f"  ✗ Step failed: {result['message']}\n")

    def _on_steer_reset(self):
        self.controller.steering_cal.reset()
        self.lbl_steer_step.configure(text="Step 1/6: Center steering wheel", fg=UIBuilder._ACCENT_BLUE)
        self.lbl_steer_angle.configure(text="Actual angle: 0°")
        self.txt_steer.delete("1.0", tk.END)
        self.txt_steer.insert(tk.END, ">> Reset. Follow steering calibration steps.\n")
        self._log("Steering calibration reset")

    def _on_inj_load(self):
        engine = self.combo_inj_engine.get()
        qa = self.controller.injector_qa(engine)
        self.txt_inj.delete("1.0", tk.END)
        self.txt_inj.insert(tk.END, qa.format_text())
        self._controller_inj = qa
        self._log(f"Injector QA loaded: {engine}")

    def _on_inj_write(self):
        if hasattr(self, '_controller_inj') and self._controller_inj:
            payload = self._controller_inj.get_payload_for_ecu()
            self._log(f"Injector coding payload: {len(payload)} bytes")
            self.txt_inj.insert(tk.END, f"\n>> Coding payload generated: {payload.hex()[:48]}...\n")

    def _on_bms_read(self):
        text = self.controller.bms_diag.get_diagnosis_text()
        self.txt_bms.delete("1.0", tk.END)
        self.txt_bms.insert(tk.END, text)
        self._log("BMS status read")

    def _on_bms_loadtest(self):
        result = self.controller.bms_diag.run_load_test()
        self.txt_bms.delete("1.0", tk.END)
        out = "=== Load Test Results ===\n"
        for k, v in result.items():
            out += f"  {k.replace('_',' ').title():25s}: {v}\n"
        self.txt_bms.insert(tk.END, out)

    def _on_bms_sim(self):
        self.controller.bms_diag.simulate()
        text = self.controller.bms_diag.get_diagnosis_text()
        self.txt_bms.delete("1.0", tk.END)
        self.txt_bms.insert(tk.END, text)
        self._log("BMS simulated")

    def _on_qr_share(self):
        vin = self.controller.vin or "SIMULATED_VIN"
        marca = self.controller.marca_conectata or "BMW"
        dtcs = []
        if self.controller._uds:
            try:
                dtcs = self.controller._uds.read_dtc()
            except Exception:
                pass
        fpath = self.controller.qr_share.generate(vin, marca, dtcs)
        if fpath:
            self._log(f"QR code saved: {fpath}")
            self._notifica(f"QR saved: {os.path.basename(fpath)}", UIBuilder._ACCENT_GREEN)
            import subprocess
            subprocess.Popen(["explorer", "/select,", os.path.normpath(fpath)])
        else:
            self._log("QR generation failed (install qrcode + Pillow)")

    def _on_theme_toggle(self):
        self.controller.theme_manager.toggle()
        theme = self.controller.theme_manager.get()
        colors = self.controller.theme_manager.get_colors()
        self.btn_theme_toggle.configure(text=theme.upper())
        self._log(f"Theme: {theme}")
        self._notifica(f"Theme: {theme}", colors["ACCENT_BLUE"])

    def _on_vin_scan(self):
        from core.vin_scanner import VinBarcodeScanner
        if not VinBarcodeScanner().is_available():
            self._log("Camera/barcode scanner not installed (pip install opencv-python pyzbar)")
            self._notifica("Install opencv-python + pyzbar", UIBuilder._ACCENT_RED)
            return
        def on_vin(vin):
            self.root.after(0, lambda: self._set_vin_from_scan(vin))
        self.controller.vin_scanner.scan_from_camera(on_vin)
        self.lbl_vin_scan.configure(text="Scanning...", fg=UIBuilder._ACCENT_ORANGE)
        self._log("VIN camera scanner started")

    def _set_vin_from_scan(self, vin):
        if vin:
            self.lbl_vin.configure(text=vin)
            self.lbl_vin_scan.configure(text=f"VIN: {vin}", fg=UIBuilder._ACCENT_GREEN)
            self._log(f"VIN scanned: {vin}")
        else:
            self.lbl_vin_scan.configure(text="No VIN detected", fg=UIBuilder._ACCENT_RED)

    def _on_can_record(self):
        fpath = self.controller.can_recorder.start_recording()
        self.lbl_can_rec_status.configure(text="[REC]", fg=UIBuilder._ACCENT_RED)
        self._log(f"CAN recording started: {fpath}")
        self._recording_msgs = []

    def _on_can_stop_rec(self):
        fpath = self.controller.can_recorder.stop_recording()
        self.lbl_can_rec_status.configure(text="[STOPPED]", fg=UIBuilder._FG_SECONDARY)
        if fpath:
            self._log(f"CAN recording saved: {fpath}")
            self._notifica(f"Recording saved: {os.path.basename(fpath)}", UIBuilder._ACCENT_GREEN)
        self._on_can_rec_refresh()

    def _on_can_replay(self):
        name = self.combo_can_rec.get()
        if not name:
            return
        msgs = self.controller.can_recorder.load_recording(name)
        if not msgs:
            return
        self.txt_can.delete("1.0", tk.END)
        def callback(msg):
            self.txt_can.insert(tk.END, f"{msg}\n")
            self.txt_can.see(tk.END)
        threading.Thread(target=lambda: self.controller.can_recorder.replay(msgs, callback, 0.005), daemon=True).start()
        self._log(f"Replaying {len(msgs)} CAN messages")

    def _on_can_rec_refresh(self):
        recs = self.controller.can_recorder.list_recordings()
        self.combo_can_rec.configure(values=[r["name"] for r in recs])
        if recs:
            self.combo_can_rec.set(recs[0]["name"])
        self._log(f"Recordings: {len(recs)}")

    # === NOI HANDLERS FAZA 3 ===
    def _on_ecu_rep_show(self):
        ecu = self.combo_ecu_rep.get()
        text = self.controller.ecu_replacement.format_text(ecu)
        self.txt_ecu_rep.delete("1.0", tk.END)
        self.txt_ecu_rep.insert(tk.END, text)
        self._log(f"Replacement guide: {ecu}")

    def _on_ecu_rep_steps(self):
        ecu = self.combo_ecu_rep.get()
        steps = self.controller.ecu_replacement.get_steps(ecu)
        self.txt_ecu_rep.delete("1.0", tk.END)
        out = f"=== Steps for {ecu} Replacement ===\n\n"
        for s in steps:
            out += f"  {s}\n\n"
        self.txt_ecu_rep.insert(tk.END, out)

    def _on_service_reset(self):
        svc = self.combo_service.get()
        marca = self.controller.marca_conectata or "BMW"
        result = self.controller.service_reset.reset_service(svc, marca, 85000)
        self.txt_service.delete("1.0", tk.END)
        if result["status"] == "success":
            self.txt_service.insert(tk.END, self.controller.service_reset.format_result(result))
            self._log(f"Service reset: {result['service']}")
        else:
            self.txt_service.insert(tk.END, f"Error: {result['message']}")

    def _on_service_list(self):
        marca = self.controller.marca_conectata or "BMW"
        text = self.controller.service_reset.format_all(marca, 85000)
        self.txt_service.delete("1.0", tk.END)
        self.txt_service.insert(tk.END, text)

    def _on_batt_reg(self):
        btype = self.combo_batt_type.get()
        bcap = self.combo_batt_cap.get()
        bmfg = self.combo_batt_mfg.get()
        self.controller.battery_reg.set_params(btype, bcap, bmfg)
        vin = self.controller.vin or "TESTVIN123456789"
        result = self.controller.battery_reg.register(vin, 85000)
        self.txt_batt.delete("1.0", tk.END)
        out = f"=== Battery Registration Result ===\n"
        out += f"  Status: {result['status']}\n"
        out += f"  Type: {result['battery_type']}\n"
        out += f"  Capacity: {result['capacity']}\n"
        out += f"  Manufacturer: {result['manufacturer']}\n"
        out += f"  Serial: {result['serial']}\n"
        out += f"  Message: {result['message']}\n\nUDS Commands:\n"
        for cmd in result["uds_commands"]:
            out += f"  • {cmd}\n"
        self.txt_batt.insert(tk.END, out)
        self._log(f"Battery registered: {btype} {bcap} {bmfg}")

    def _on_batt_info(self):
        text = self.controller.battery_reg.get_info()
        self.txt_batt.delete("1.0", tk.END)
        self.txt_batt.insert(tk.END, text)

    def _on_selftest_run(self):
        self.txt_selftest.delete("1.0", tk.END)
        self.txt_selftest.insert(tk.END, "Running self-tests...\n")
        self.root.update_idletasks()
        result = self.controller.self_test.run_all()
        self.txt_selftest.delete("1.0", tk.END)
        self.txt_selftest.insert(tk.END, self.controller.self_test.format_text())
        self._log(f"Self-test: {result['passed']}/{result['total']} passed")

    def _on_selftest_can(self):
        self.txt_selftest.delete("1.0", tk.END)
        stats = self.controller.can_bus_stats()
        out = "=== CAN Bus Quick Test ===\n"
        out += f"  Messages: {stats.get('total_msgs', 0)}\n"
        out += f"  Unique IDs: {stats.get('unique_ids', 0)}\n"
        out += f"  Errors: {stats.get('errors', 0)}\n"
        out += f"  Bus Load: {stats.get('bus_load_pct', 0)}%\n"
        self.txt_selftest.insert(tk.END, out)

    def _on_offline_toggle(self):
        enabled = self.controller.offline_mode.toggle()
        if enabled:
            self.btn_offline.configure(bg=UIBuilder._ACCENT_ORANGE, fg="#fff", text="OFFLINE ✓")
        else:
            self.btn_offline.configure(bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._FG_SECONDARY, text="OFFLINE")
        self._log(f"Offline mode: {'ON' if enabled else 'OFF'}")

    def _on_license_click(self):
        win = tk.Toplevel(self.root)
        win.title("License Activation - Euro Diag AI Pro")
        win.geometry("520x420")
        win.configure(bg=UIBuilder._BG_PRIMARY)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        header = tk.Label(win, text="LICENSE MANAGEMENT", bg=UIBuilder._BG_PRIMARY,
                          fg=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 14, "bold"))
        header.pack(fill=tk.X, padx=20, pady=(16, 4))

        status_frame = tk.Frame(win, bg=UIBuilder._BG_SECONDARY, bd=1, relief=tk.FLAT,
                                highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        status_frame.pack(fill=tk.X, padx=20, pady=8)
        lbl_info = tk.Label(status_frame,
                            text=f"Current: {self._license.tier_label}  |  HWID: {self._license.hwid[:16]}...",
                            bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_PRIMARY,
                            font=("Consolas", 9))
        lbl_info.pack(padx=12, pady=8)

        if self._license.is_activated:
            tk.Label(status_frame, text=f"License Key: {self._license.license_key[:20]}...",
                     bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_SECONDARY,
                     font=("Consolas", 8)).pack(padx=12, pady=(0, 4))

        entry_frame = tk.Frame(win, bg=UIBuilder._BG_PRIMARY)
        entry_frame.pack(fill=tk.X, padx=20, pady=8)
        tk.Label(entry_frame, text="License Key:", bg=UIBuilder._BG_PRIMARY,
                 fg=UIBuilder._FG_PRIMARY, font=("Segoe UI", 9)).pack(anchor=tk.W)
        entry_key = tk.Entry(entry_frame, bg=UIBuilder._BG_TERTIARY, fg=UIBuilder._ACCENT_GREEN,
                             font=("Consolas", 12), bd=1, relief=tk.FLAT,
                             highlightbackground=UIBuilder._BORDER, highlightthickness=1,
                             insertbackground=UIBuilder._ACCENT_GREEN)
        entry_key.pack(fill=tk.X, pady=4, ipady=6)

        btn_frame = tk.Frame(win, bg=UIBuilder._BG_PRIMARY)
        btn_frame.pack(fill=tk.X, padx=20, pady=4)

        def do_activate():
            key = entry_key.get().strip().upper()
            if not key:
                messagebox.showwarning("License", "Enter a license key")
                return
            entry_key.configure(state="disabled")
            btn_go.configure(state="disabled", text="ACTIVATING...")

            def cb(ok, msg):
                self.root.after(0, lambda: self._activate_cb(win, ok, msg, btn_go, entry_key, lbl_info))

            self._license.activate_online(key, callback=cb)

        def do_deactivate():
            if messagebox.askyesno("Deactivate", "Remove license from this PC?"):
                self._license.deactivate()
                self._refresh_license_ui()
                win.destroy()

        def do_copy_hwid():
            self.root.clipboard_clear()
            self.root.clipboard_append(self._license.hwid)
            messagebox.showinfo("Copied", f"HWID copied to clipboard:\n{self._license.hwid}")

        btn_go = tk.Button(btn_frame, text="ACTIVATE", **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_GREEN))
        btn_go.pack(side=tk.LEFT, padx=2)
        btn_go.configure(command=do_activate)

        if self._license.is_activated:
            btn_deact = tk.Button(btn_frame, text="DEACTIVATE",
                                  **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_RED))
            btn_deact.pack(side=tk.LEFT, padx=2)
            btn_deact.configure(command=do_deactivate)

        btn_hwid = tk.Button(btn_frame, text="COPY HWID",
                             **UIBuilder._stil_btn(fg=UIBuilder._ACCENT_ORANGE))
        btn_hwid.pack(side=tk.LEFT, padx=2)
        btn_hwid.configure(command=do_copy_hwid)

        features_frame = tk.Frame(win, bg=UIBuilder._BG_SECONDARY,
                                  highlightbackground=UIBuilder._BORDER, highlightthickness=1)
        features_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)

        tk.Label(features_frame, text="Included Features:", bg=UIBuilder._BG_SECONDARY,
                 fg=UIBuilder._ACCENT_BLUE, font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, padx=8, pady=(6, 2))

        feat_text = tk.Text(features_frame, bg=UIBuilder._BG_SECONDARY, fg=UIBuilder._FG_PRIMARY,
                            font=("Consolas", 8), bd=0, wrap=tk.WORD, height=6)
        feat_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        allowed = self._license.get_allowed_features()
        feat_text.insert(tk.END, "\n".join(f"  ✓ {f}" for f in allowed[:20]))
        if len(allowed) > 20:
            feat_text.insert(tk.END, f"\n  ... and {len(allowed) - 20} more")
        feat_text.configure(state="disabled")

    def _activate_cb(self, win, ok, msg, btn_go, entry_key, lbl_info):
        if ok:
            lbl_info.configure(text=f"Current: {self._license.tier_label}  |  Activated ✓",
                               fg=UIBuilder._ACCENT_GREEN)
            btn_go.configure(text="ACTIVATED", state="disabled")
            messagebox.showinfo("Activation", f"✓ {msg}")
            self._refresh_license_ui()
        else:
            btn_go.configure(text="ACTIVATE", state="normal")
            entry_key.configure(state="normal")
            messagebox.showerror("Activation Failed", msg)

    def _refresh_license_ui(self):
        tier = self._license.tier_label
        color = self._license.tier_color
        icon = "🔓" if not self._license.is_activated else "🔒"
        self.btn_license.configure(text=f"{icon} {tier}", fg=color)
