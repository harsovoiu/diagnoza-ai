import os, json, datetime
from typing import Optional

# Diagnostic report export in OBDX (Open Diagnostic XML) and CDX format

OBDX_TEMPLATE = '''<?xml version="1.0" encoding="UTF-8"?>
<obdx:diagnostic-session xmlns:obdx="http://openxml.org/obdx" version="2.1">
  <obdx:header>
    <obdx:creator>AI Diag 2.0</obdx:creator>
    <obdx:timestamp>{timestamp}</obdx:timestamp>
    <obdx:vehicle>
      <obdx:vin>{vin}</obdx:vin>
      <obdx:brand>{brand}</obdx:brand>
      <obdx:model>{model}</obdx:model>
      <obdx:year>{year}</obdx:year>
    </obdx:vehicle>
    <obdx:hardware>
      <obdx:interface>{interface}</obdx:interface>
      <obdx:protocol>J2534</obdx:protocol>
    </obdx:hardware>
  </obdx:header>
  <obdx:body>
    <obdx:diagnostic-report>
      {dtc_section}
      {topology_section}
      {can_section}
    </obdx:diagnostic-report>
  </obdx:body>
</obdx:diagnostic-session>'''

CDX_TEMPLATE = '''[CDX v2.0]
Session ID={session_id}
Timestamp={timestamp}
Interface={interface}
VIN={vin}
Brand={brand}
Model={model}
Year={year}
---
[DTCS]
{dtc_lines}
---
[TOPOLOGY]
{topology_lines}
---
[CAN]
{can_lines}
---
[END]
'''

class ExportOBDX:
    @staticmethod
    def generate(vin: str, brand: str, model: str, year: str,
                 dtcs: list, topology: str, can_stats: dict, interface: str) -> str:
        ts = datetime.datetime.now().isoformat()
        dtc_xml = "\n".join(
            f'      <obdx:dtc><obdx:code>{d["code"]}</obdx:code><obdx:description>{d.get("desc","")}</obdx:description></obdx:dtc>'
            for d in dtcs
        ) if dtcs else "      <obdx:dtc-list>No DTCs</obdx:dtc-list>"
        topo_xml = f"      <obdx:topology><obdx:text>{topology}</obdx:text></obdx:topology>"
        can_xml = f"      <obdx:can-stats><obdx:bus-load>{can_stats.get('bus_load',0)}</obdx:bus-load></obdx:can-stats>"
        return OBDX_TEMPLATE.format(
            timestamp=ts, vin=vin, brand=brand, model=model, year=year,
            interface=interface, dtc_section=dtc_xml,
            topology_section=topo_xml, can_section=can_xml,
        )

class ExportCDX:
    @staticmethod
    def generate(vin: str, brand: str, model: str, year: str,
                 dtcs: list, topology: str, can_stats: dict, interface: str,
                 session_id: str = "") -> str:
        ts = datetime.datetime.now().isoformat()
        sid = session_id or f"AI-DIAG-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
        dtc_lines = "\n".join(
            f"{d['code']}|{d.get('desc','')}"
            for d in dtcs
        ) if dtcs else "No DTCs"
        topo_lines = topology.replace("\n", "|")
        can_lines = f"Bus Load: {can_stats.get('bus_load',0)}%|Bus Off: {can_stats.get('bus_off',0)}"
        return CDX_TEMPLATE.format(
            session_id=sid, timestamp=ts, interface=interface,
            vin=vin, brand=brand, model=model, year=year,
            dtc_lines=dtc_lines, topology_lines=topo_lines, can_lines=can_lines,
        )

def export_report(vin: str, brand: str, model: str, year: str,
                  dtcs: list, topology: str, can_stats: dict,
                  interface: str, fmt: str = "obdx", out_dir: str = None) -> Optional[str]:
    if out_dir is None:
        out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
    os.makedirs(out_dir, exist_ok=True)
    fname = f"report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.{fmt}"
    fpath = os.path.join(out_dir, fname)
    if fmt == "obdx":
        content = ExportOBDX.generate(vin, brand, model, year, dtcs, topology, can_stats, interface)
    else:
        content = ExportCDX.generate(vin, brand, model, year, dtcs, topology, can_stats, interface)
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(content)
    return fpath
