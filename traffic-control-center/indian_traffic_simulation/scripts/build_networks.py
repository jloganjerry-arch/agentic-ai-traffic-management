"""Build and validate four-lane and six-lane Indian urban intersection SUMO networks.

Generates clean left-hand traffic (--lefthand true) 4-way signalized intersections
centered at (250, 250) with 250 m approach legs, pedestrian sidewalks, signalized
crosswalks, turning movements, stop lines, and an explicit 6-phase conflict-free
traffic light program:
  0: NS_GREEN   (default 35 s)
  1: NS_YELLOW  (default  3 s)
  2: ALL_RED_1  (default  2 s)
  3: EW_GREEN   (default 35 s)
  4: EW_YELLOW  (default  3 s)
  5: ALL_RED_2  (default  2 s)

Preserves all Semester 5 files completely untouched.
"""

from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple


MODULE_DIR = Path(__file__).resolve().parent.parent
NETWORKS_DIR = MODULE_DIR / "networks"

LAYOUT_SPECS: Dict[str, Dict] = {
    "four_lane": {
        "name": "indian_4way_4lane",
        "vehicle_lanes_per_dir": 2,
        "total_lanes_with_sidewalk": 3,
        "sidewalk_width_m": 2.2,
        "lane_width_m": 3.5,
        "speed_limit_ms": 13.89,
        "arm_length_m": 250.0,
        "ns_green_s": 35,
        "ew_green_s": 35,
        "yellow_s": 3,
        "all_red_s": 2,
    },
    "six_lane": {
        "name": "indian_4way_6lane",
        "vehicle_lanes_per_dir": 3,
        "total_lanes_with_sidewalk": 4,
        "sidewalk_width_m": 2.5,
        "lane_width_m": 3.5,
        "speed_limit_ms": 13.89,
        "arm_length_m": 250.0,
        "ns_green_s": 35,
        "ew_green_s": 35,
        "yellow_s": 3,
        "all_red_s": 2,
    },
}


def _write_nodes_and_edges(out_dir: Path, spec: Dict) -> Tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    name = spec["name"]
    arm = spec["arm_length_m"]
    cx, cy = 250.0, 250.0
    n_lanes = spec["vehicle_lanes_per_dir"]
    spd = spec["speed_limit_ms"]
    sw = spec["sidewalk_width_m"]
    lw = spec["lane_width_m"]

    nod_path = out_dir / f"{name}.nod.xml"
    edg_path = out_dir / f"{name}.edg.xml"

    nod_xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<nodes>",
        f'    <node id="J_CENTER" x="{cx:.2f}" y="{cy:.2f}" type="traffic_light"/>',
        f'    <node id="N_END" x="{cx:.2f}" y="{cy + arm:.2f}" type="dead_end"/>',
        f'    <node id="S_END" x="{cx:.2f}" y="{cy - arm:.2f}" type="dead_end"/>',
        f'    <node id="E_END" x="{cx + arm:.2f}" y="{cy:.2f}" type="dead_end"/>',
        f'    <node id="W_END" x="{cx - arm:.2f}" y="{cy:.2f}" type="dead_end"/>',
        "</nodes>",
    ]) + "\n"
    nod_path.write_text(nod_xml, encoding="utf-8")

    edges = [
        ("N_in", "N_END", "J_CENTER"),
        ("N_out", "J_CENTER", "N_END"),
        ("S_in", "S_END", "J_CENTER"),
        ("S_out", "J_CENTER", "S_END"),
        ("E_in", "E_END", "J_CENTER"),
        ("E_out", "J_CENTER", "E_END"),
        ("W_in", "W_END", "J_CENTER"),
        ("W_out", "J_CENTER", "W_END"),
    ]
    edg_lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<edges>"]
    for eid, frm, to in edges:
        edg_lines.append(
            f'    <edge id="{eid}" from="{frm}" to="{to}" '
            f'numLanes="{n_lanes}" speed="{spd:.2f}" width="{lw:.2f}" '
            f'sidewalkWidth="{sw:.2f}" priority="2"/>'
        )
    edg_lines.append("</edges>")
    edg_path.write_text("\n".join(edg_lines) + "\n", encoding="utf-8")
    return nod_path, edg_path


def _run_netconvert(args: List[str], context: str) -> str:
    res = subprocess.run(["netconvert", *args], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"netconvert failed ({context}):\n{res.stderr}\n{res.stdout}")
    return res.stderr.strip()


def _write_con_file(raw_net_path: Path, con_path: Path) -> None:
    """Create explicit .con.xml disabling mid-box waiting pockets (contPos=0) so large buses/trucks
    never stop partway inside the intersection box and obstruct opposing lanes."""
    root = ET.parse(raw_net_path).getroot()
    con_lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<connections>"]
    for c in root.findall("connection"):
        frm = c.attrib.get("from", "")
        to = c.attrib.get("to", "")
        if frm in ("N_in", "S_in", "E_in", "W_in") and to in ("N_out", "S_out", "E_out", "W_out"):
            f_lane = c.attrib["fromLane"]
            t_lane = c.attrib["toLane"]
            d = c.attrib.get("dir", "s")
            extra = ' contPos="0"' if d in ("l", "r") else ""
            con_lines.append(
                f'    <connection from="{frm}" to="{to}" fromLane="{f_lane}" toLane="{t_lane}"{extra}/>'
            )
    con_lines.append("</connections>")
    con_path.write_text("\n".join(con_lines) + "\n", encoding="utf-8")


def _build_6phase_tll(net_path: Path, tll_path: Path, spec: Dict) -> Dict:
    """Inspect generated TLS links and write an explicit validated 6-phase .tll.xml."""
    root = ET.parse(net_path).getroot()
    conns = [c for c in root.findall("connection") if c.attrib.get("tl") == "J_CENTER"]
    if not conns:
        raise RuntimeError(f"No controlled connections found for J_CENTER in {net_path}")

    max_idx = max(int(c.attrib["linkIndex"]) for c in conns)
    n_links = max_idx + 1

    ns_state = ["r"] * n_links
    ns_yel = ["r"] * n_links
    ew_state = ["r"] * n_links
    ew_yel = ["r"] * n_links
    all_red = ["r"] * n_links

    link_metadata = {}
    for c in conns:
        idx = int(c.attrib["linkIndex"])
        frm = c.attrib["from"]
        to = c.attrib["to"]
        direction = c.attrib.get("dir", "s")
        link_metadata[idx] = {"from": frm, "to": to, "dir": direction}

        if frm in ("N_in", "S_in"):
            # Under left-hand traffic: right turn ('r') crosses opposing flow -> permissive 'g';
            # straight ('s') and curb left ('l') -> protected 'G'.
            sig = "g" if direction == "r" else "G"
            ns_state[idx] = sig
            ns_yel[idx] = "y"
        elif frm in ("E_in", "W_in"):
            sig = "g" if direction == "r" else "G"
            ew_state[idx] = sig
            ew_yel[idx] = "y"
        elif frm.startswith(":J_CENTER_w") and to.startswith(":J_CENTER_c"):
            # Crossing IDs: c0 (North), c1 (East), c2 (South), c3 (West)
            if to.endswith("_c1") or to.endswith("_c3"):
                # Crosswalks across East/West legs run parallel to North-South traffic
                ns_state[idx] = "G"
            elif to.endswith("_c0") or to.endswith("_c2"):
                # Crosswalks across North/South legs run parallel to East-West traffic
                ew_state[idx] = "G"

    # When parallel pedestrian crosswalks are green, set left curb turn to permissive 'g'
    # so turning vehicles yield cleanly to pedestrians if present.
    for idx, meta in link_metadata.items():
        if meta["from"] in ("N_in", "S_in") and meta["dir"] == "l":
            ns_state[idx] = "g"
        if meta["from"] in ("E_in", "W_in") and meta["dir"] == "l":
            ew_state[idx] = "g"

    ns_g_str = "".join(ns_state)
    ns_y_str = "".join(ns_yel)
    ew_g_str = "".join(ew_state)
    ew_y_str = "".join(ew_yel)
    ar_str = "".join(all_red)

    tll_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<tlLogics>",
        '    <tlLogic id="J_CENTER" type="static" programID="0" offset="0">',
        f'        <phase duration="{spec["ns_green_s"]}" state="{ns_g_str}" name="NS_GREEN"/>',
        f'        <phase duration="{spec["yellow_s"]}" state="{ns_y_str}" name="NS_YELLOW"/>',
        f'        <phase duration="{spec["all_red_s"]}" state="{ar_str}" name="ALL_RED_NS_TO_EW"/>',
        f'        <phase duration="{spec["ew_green_s"]}" state="{ew_g_str}" name="EW_GREEN"/>',
        f'        <phase duration="{spec["yellow_s"]}" state="{ew_y_str}" name="EW_YELLOW"/>',
        f'        <phase duration="{spec["all_red_s"]}" state="{ar_str}" name="ALL_RED_EW_TO_NS"/>',
        "    </tlLogic>",
        "</tlLogics>",
    ]
    tll_path.write_text("\n".join(tll_lines) + "\n", encoding="utf-8")

    return {
        "n_links": n_links,
        "phases": {
            "NS_GREEN": ns_g_str,
            "NS_YELLOW": ns_y_str,
            "ALL_RED_NS_TO_EW": ar_str,
            "EW_GREEN": ew_g_str,
            "EW_YELLOW": ew_y_str,
            "ALL_RED_EW_TO_NS": ar_str,
        },
        "link_map": {str(k): link_metadata[k] for k in sorted(link_metadata)},
    }


def _validate_net(net_path: Path, spec: Dict) -> Dict:
    """Validate structural correctness and absence of conflicting greens in built .net.xml."""
    root = ET.parse(net_path).getroot()
    edges = {e.attrib["id"]: e for e in root.findall("edge") if not e.attrib["id"].startswith(":")}
    required_edges = ["N_in", "N_out", "S_in", "S_out", "E_in", "E_out", "W_in", "W_out"]
    missing = [eid for eid in required_edges if eid not in edges]
    if missing:
        raise AssertionError(f"Missing edges in {net_path}: {missing}")

    expected_veh_lanes = spec["vehicle_lanes_per_dir"]
    lane_counts = {}
    for eid in required_edges:
        lanes = edges[eid].findall("lane")
        veh_lanes = [l for l in lanes if l.attrib.get("allow", "") != "pedestrian"]
        ped_lanes = [l for l in lanes if l.attrib.get("allow", "") == "pedestrian"]
        if len(veh_lanes) != expected_veh_lanes:
            raise AssertionError(
                f"{eid} has {len(veh_lanes)} vehicle lanes, expected {expected_veh_lanes}"
            )
        lane_counts[eid] = {"vehicle_lanes": len(veh_lanes), "sidewalks": len(ped_lanes)}

    crossings = [
        e for e in root.findall("edge") if e.attrib.get("function") == "crossing"
    ]
    tlls = root.findall("tlLogic[@id='J_CENTER']")
    if len(tlls) != 1:
        raise AssertionError(f"Expected 1 J_CENTER tlLogic, found {len(tlls)}")
    tll = tlls[0]
    phases = tll.findall("phase")
    expected_names = ["NS_GREEN", "NS_YELLOW", "ALL_RED_NS_TO_EW", "EW_GREEN", "EW_YELLOW", "ALL_RED_EW_TO_NS"]
    if [p.attrib.get("name") for p in phases] != expected_names:
        raise AssertionError(f"Unexpected TLS phase names: {[p.attrib for p in phases]}")

    # Verify zero conflicting green states between NS and EW
    conns = [c for c in root.findall("connection") if c.attrib.get("tl") == "J_CENTER"]
    ns_idx = {int(c.attrib["linkIndex"]) for c in conns if c.attrib["from"] in ("N_in", "S_in")}
    ew_idx = {int(c.attrib["linkIndex"]) for c in conns if c.attrib["from"] in ("E_in", "W_in")}

    for p in phases:
        st = p.attrib["state"]
        ns_active = any(st[i] in ("G", "g", "y") for i in ns_idx)
        ew_active = any(st[i] in ("G", "g", "y") for i in ew_idx)
        if ns_active and ew_active:
            raise AssertionError(f"Conflicting active states in phase {p.attrib}: {st}")

    return {
        "network_file": str(net_path),
        "lane_counts": lane_counts,
        "crossings_count": len(crossings),
        "tls_program_id": tll.attrib.get("programID"),
        "phase_count": len(phases),
        "ns_link_indices": sorted(ns_idx),
        "ew_link_indices": sorted(ew_idx),
    }


def build_all_networks() -> Dict[str, Dict]:
    summary: Dict[str, Dict] = {}
    for layout_key, spec in LAYOUT_SPECS.items():
        out_dir = NETWORKS_DIR / layout_key
        nod_path, edg_path = _write_nodes_and_edges(out_dir, spec)
        net_path = out_dir / f"{spec['name']}.net.xml"
        raw_net_path = out_dir / f"{spec['name']}_raw.net.xml"
        con_path = out_dir / f"{spec['name']}.con.xml"
        tll_path = out_dir / f"{spec['name']}.tll.xml"

        base_args = [
            "-n", str(nod_path),
            "-e", str(edg_path),
            "-o", str(raw_net_path),
            "--lefthand", "true",
            "--crossings.guess", "true",
            "--no-turnarounds", "true",
            "--tls.default-type", "static",
            "--tls.layout", "opposites",
            "--tls.green.time", str(spec["ns_green_s"]),
            "--tls.yellow.time", str(spec["yellow_s"]),
        ]
        _run_netconvert(base_args, f"{layout_key} initial")
        _write_con_file(raw_net_path, con_path)
        tll_meta = _build_6phase_tll(raw_net_path, tll_path, spec)

        # Rebuild final .net.xml with explicit contPos=0 connections and validated 6-phase TLS program
        final_args = [
            "-n", str(nod_path),
            "-e", str(edg_path),
            "-x", str(con_path),
            "-i", str(tll_path),
            "-o", str(net_path),
            "--lefthand", "true",
            "--crossings.guess", "true",
            "--no-turnarounds", "true",
            "--tls.default-type", "static",
            "--tls.layout", "opposites",
        ]
        stderr_msg = _run_netconvert(final_args, f"{layout_key} 6-phase apply")
        raw_net_path.unlink(missing_ok=True)

        val = _validate_net(net_path, spec)
        val["netconvert_warnings"] = stderr_msg
        val["tls_metadata"] = tll_meta

        meta_path = out_dir / f"{spec['name']}_metadata.json"
        meta_path.write_text(json.dumps(val, indent=2), encoding="utf-8")
        summary[layout_key] = val
        print(
            f"[OK] Built {layout_key}: {net_path.name} | "
            f"veh_lanes/dir={spec['vehicle_lanes_per_dir']} | "
            f"crossings={val['crossings_count']} | links={tll_meta['n_links']}"
        )
    return summary


if __name__ == "__main__":
    build_all_networks()
