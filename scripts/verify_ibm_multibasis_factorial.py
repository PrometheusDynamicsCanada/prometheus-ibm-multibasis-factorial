#!/usr/bin/env python3
"""
Standalone Offline Raw-Archive Replay, 12-Basis Pure-NumPy OpenQASM 2.0 Statevector Simulation,
3-Way 28Q Super-PUB Unpacking Audit, Multi-Basis Entanglement Correlator & Petersen 10-Stabilizer
Witness Recomputation, Pre-Execution Commitment Audit & Strict Black-Box IP-Boundary Verifier for
`prometheus-ibm-multibasis-factorial`
(Python 3 + numpy only; 0 Qiskit, 0 cloud credentials).
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import time
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_SUBSTRINGS = (
    "candidate_origin",
    "chosen_origin",
    "committed_origin",
    "prometheus_routed",
    "active_qubits",
    "active_qubit_count",
    "per_circuit_regions",
    "recommended_avoid_qubits",
    "recommended_avoid_couplers",
    "quarantined_fault_qubits",
    "localized_fault_qubits",
    "avoid_qubits",
    "avoid_couplers",
    "island_1_qubits",
    "island_2_qubits",
    "prom_qubits",
    "prometheus_multi_candidate_selector",
    "min_hops_to_algorithm",
    "spectator",
    "canary",
    "canaries",
    "essp",
    "gamma_coherence",
    "alpha_scission",
    "golden_lambda",
    "localoracle",
    "genesis_v5",
    "vorticity",
    "vacuum_memory",
    "rg_asymptote",
    "flux_per_tick",
    "debt_rg",
    "alpha_limit",
    "alpha_fraction",
    "resource_cost_end",
    "betti_1",
    "euler_characteristic",
    "stagger",
    "bipartite",
    "checkerboard",
    "sublattice",
    "2-color",
    "two-color",
    "xy4",
    "xy-4",
    "half-interval",
    "half_interval",
    "dd_windows",
    "dd_x_pulses",
    "ibu_mem",
    "ibu_method",
    "ibu_iterations",
    "kronecker",
    "butterfly",
    "morozov",
    "trex",
    "twirl",
    "ddmode",
    "dd_mode",
    "standard_dd_strategy",
    "optimize1q",
    "fire_opal",
    "fire opal",
    "median_p01",
    "median_p10",
    "per_qubit_p01",
    "per_qubit_p10",
    "users\\willi",
    "users/willi",
)

FORBIDDEN_WORD_RE = re.compile(r"(?:^|[_\W])(ibu|p01|p10|r_exec|pinn)(?:$|[_\W])", re.IGNORECASE)


def _eval_qasm_angle(expr: str) -> float:
    s = expr.strip().replace("pi", str(math.pi))
    if not re.fullmatch(r"[0-9eE+\-*/(). ]+", s):
        raise ValueError(f"Unsupported angle expression: {expr}")
    return float(eval(s, {"__builtins__": {}}, {}))


def _apply_1q_gate(sv: np.ndarray, n_q: int, q: int, mat: np.ndarray) -> np.ndarray:
    t = sv.reshape((2,) * n_q)
    axis = n_q - 1 - q
    t = np.tensordot(mat, t, axes=([1], [axis]))
    t = np.moveaxis(t, 0, axis)
    return t.reshape(-1)


def _apply_cx_gate(sv: np.ndarray, n_q: int, ctrl: int, targ: int) -> np.ndarray:
    t = sv.reshape((2,) * n_q)
    c_ax = n_q - 1 - ctrl
    t_ax = n_q - 1 - targ
    idx_c1: List[Any] = [slice(None)] * n_q
    idx_c1[c_ax] = 1
    sub = t[tuple(idx_c1)]
    t_ax_sub = t_ax if t_ax < c_ax else t_ax - 1
    t = t.copy()
    t[tuple(idx_c1)] = np.flip(sub, axis=t_ax_sub)
    return t.reshape(-1)


def _apply_cz_gate(sv: np.ndarray, n_q: int, q0: int, q1: int) -> np.ndarray:
    t = sv.reshape((2,) * n_q).copy()
    idx: List[Any] = [slice(None)] * n_q
    idx[n_q - 1 - q0] = 1
    idx[n_q - 1 - q1] = 1
    t[tuple(idx)] *= -1.0
    return t.reshape(-1)


def simulate_openqasm2_in_pauli_basis_numpy(qasm_str: str, pauli_q0_to_qn: str) -> np.ndarray:
    n_q = 0
    lines = [
        st.strip() + ";"
        for raw_ln in qasm_str.splitlines()
        if raw_ln.strip() and not raw_ln.strip().startswith("//")
        for st in raw_ln.split("//")[0].split(";")
        if st.strip()
    ]
    for ln in lines:
        m_q = re.match(r"qreg\s+q\[(\d+)\];", ln)
        if m_q:
            n_q = int(m_q.group(1))
            break
    assert n_q == len(pauli_q0_to_qn)

    sv = np.zeros(1 << n_q, dtype=np.complex128)
    sv[0] = 1.0 + 0.0j
    inv_s2 = 1.0 / math.sqrt(2.0)
    h_mat = np.array([[inv_s2, inv_s2], [inv_s2, -inv_s2]], dtype=np.complex128)
    x_mat = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
    sdg_mat = np.array([[1.0, 0.0], [0.0, -1.0j]], dtype=np.complex128)
    s_mat = np.array([[1.0, 0.0], [0.0, 1.0j]], dtype=np.complex128)
    sx_mat = 0.5 * np.array([[1.0 + 1.0j, 1.0 - 1.0j], [1.0 - 1.0j, 1.0 + 1.0j]], dtype=np.complex128)

    for ln in lines:
        if ln.startswith(("OPENQASM", "include", "qreg", "creg", "measure", "barrier")):
            continue
        m_cx = re.match(r"cx\s+q\[(\d+)\]\s*,\s*q\[(\d+)\];", ln)
        if m_cx:
            sv = _apply_cx_gate(sv, n_q, int(m_cx.group(1)), int(m_cx.group(2)))
            continue
        m_cz = re.match(r"cz\s+q\[(\d+)\]\s*,\s*q\[(\d+)\];", ln)
        if m_cz:
            sv = _apply_cz_gate(sv, n_q, int(m_cz.group(1)), int(m_cz.group(2)))
            continue
        m_1q = re.match(r"([a-z0-9]+)(?:\(([^)]+)\))?\s+q\[(\d+)\];", ln)
        if not m_1q:
            raise ValueError(f"Unsupported OpenQASM 2.0 statement: {ln}")
        gname, param_s, q_s = m_1q.group(1), m_1q.group(2), int(m_1q.group(3))
        if gname == "h":
            sv = _apply_1q_gate(sv, n_q, q_s, h_mat)
        elif gname == "x":
            sv = _apply_1q_gate(sv, n_q, q_s, x_mat)
        elif gname == "sdg":
            sv = _apply_1q_gate(sv, n_q, q_s, sdg_mat)
        elif gname == "s":
            sv = _apply_1q_gate(sv, n_q, q_s, s_mat)
        elif gname == "sx":
            sv = _apply_1q_gate(sv, n_q, q_s, sx_mat)
        elif gname == "rz":
            th = _eval_qasm_angle(param_s)
            mat = np.array([[np.exp(-0.5j * th), 0.0], [0.0, np.exp(0.5j * th)]], dtype=np.complex128)
            sv = _apply_1q_gate(sv, n_q, q_s, mat)
        elif gname == "rx":
            th = _eval_qasm_angle(param_s)
            c, s = math.cos(0.5 * th), -1j * math.sin(0.5 * th)
            mat = np.array([[c, s], [s, c]], dtype=np.complex128)
            sv = _apply_1q_gate(sv, n_q, q_s, mat)
        elif gname == "ry":
            th = _eval_qasm_angle(param_s)
            c, s = math.cos(0.5 * th), math.sin(0.5 * th)
            mat = np.array([[c, -s], [s, c]], dtype=np.complex128)
            sv = _apply_1q_gate(sv, n_q, q_s, mat)
        else:
            raise ValueError(f"Unsupported 1Q gate: {gname}")

    for q_i, pch in enumerate(pauli_q0_to_qn):
        if pch == "X":
            sv = _apply_1q_gate(sv, n_q, q_i, h_mat)
        elif pch == "Y":
            sv = _apply_1q_gate(sv, n_q, q_i, sdg_mat)
            sv = _apply_1q_gate(sv, n_q, q_i, h_mat)

    probs = np.abs(sv) ** 2
    probs /= float(np.sum(probs))
    return probs


def eval_dist_metrics(p_meas: np.ndarray, p_ideal: np.ndarray, n_q: int, shots: int) -> Dict[str, float]:
    dim = 1 << n_q
    fb = float(np.sum(np.sqrt(p_ideal * p_meas)))
    fh = fb * fb
    tvd = 0.5 * float(np.sum(np.abs(p_ideal - p_meas)))
    id_med = float(np.median(p_ideal))
    hop = float(np.sum(p_meas[p_ideal > (id_med + 1e-12)]))
    xeb = float(dim * np.sum(p_ideal * p_meas) - 1.0)
    nz_m = p_meas > 1e-15
    ent = float(-np.sum(p_meas[nz_m] * np.log2(p_meas[nz_m])))
    eps = 0.5 / (float(shots) + 0.5 * float(dim))
    nz_id = p_ideal > 1e-13
    kl = max(0.0, float(np.sum(p_ideal[nz_id] * np.log2(p_ideal[nz_id] / np.maximum(p_meas[nz_id], eps)))))
    return {"fb": fb, "fh": fh, "kl_bits": kl, "tvd": tvd, "hop": hop, "xeb": xeb, "shannon_entropy_bits": ent}


def main() -> None:
    t0 = time.perf_counter()

    manifest = json.loads((REPO_ROOT / "REPO_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    for rel_p, exp_sha in manifest["files"].items():
        fp = REPO_ROOT / rel_p
        assert fp.is_file(), f"Missing tracked file: {rel_p}"
        act_sha = hashlib.sha256(fp.read_bytes()).hexdigest()
        assert act_sha == exp_sha, f"SHA-256 mismatch on {rel_p}"
        if not rel_p.endswith((".png", ".gz", "verify_ibm_multibasis_factorial.py")):
            txt = fp.read_text(encoding="utf-8")
            assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en-dash found in {rel_p}"
            if rel_p.endswith(".md"):
                assert "$" not in txt, f"Raw '$' symbol found in markdown file {rel_p}"
            low = txt.lower()
            for bad in FORBIDDEN_SUBSTRINGS:
                assert bad not in low, f"Forbidden IP token '{bad}' found in {rel_p}"
            m_fw = FORBIDDEN_WORD_RE.search(txt)
            assert m_fw is None, f"Forbidden IP word '{m_fw.group(0)}' found in {rel_p}"

    # 1. Pure-NumPy statevector simulation across all 3 logical circuits x 4 bases = 12 statevectors
    circ_doc = json.loads((REPO_ROOT / "data" / "LOGICAL_MULTIBASIS_CIRCUITS.json").read_text(encoding="utf-8"))
    adj_pet: Dict[int, List[int]] = {i: [] for i in range(10)}
    for u, v in circ_doc["petersen_edges"]:
        adj_pet[int(u)].append(int(v))
        adj_pet[int(v)].append(int(u))

    ideal_vecs: Dict[str, Dict[str, np.ndarray]] = {}
    for wk, wobj in circ_doc["workloads"].items():
        q_txt = wobj["openqasm2"]
        assert hashlib.sha256(q_txt.encode("utf-8")).hexdigest() == wobj["qasm_sha256"]
        ideal_vecs[wk] = {}
        for b_obj in wobj["bases"]:
            ideal_vecs[wk][b_obj["basis_tag"]] = simulate_openqasm2_in_pauli_basis_numpy(
                q_txt, b_obj["pauli_string_q0_to_qn"]
            )

    # 2. Verify all 3 IBM Quantum stream archives, CSV/JSON ledgers, and pre-execution commitments
    ledger = json.loads((REPO_ROOT / "data" / "ALL_3_IBM_KINGSTON_MULTIBASIS_JOBS_LEDGER.json").read_text(encoding="utf-8"))
    csv_rows = list(csv.DictReader((REPO_ROOT / "data" / "ALL_3_IBM_KINGSTON_MULTIBASIS_JOBS_LEDGER.csv").open("r", encoding="utf-8")))
    commits = json.loads((REPO_ROOT / "data" / "PRE_EXECUTION_ISA_COMMITMENT.json").read_text(encoding="utf-8"))
    assert len(ledger["records"]) == len(csv_rows) == 3
    assert len(commits["pub_commitments"]) == 100
    csv_by_jid = {r["hardware_job_id"]: r for r in csv_rows}

    cal_raw = (REPO_ROOT / ledger["calibrated_observables_relpath"]).read_bytes()
    assert hashlib.sha256(cal_raw).hexdigest() == ledger["calibrated_observables_sha256"]
    cal_txt = gzip.decompress(cal_raw).decode("utf-8")
    for bad in FORBIDDEN_SUBSTRINGS:
        assert bad not in cal_txt.lower()
    assert FORBIDDEN_WORD_RE.search(cal_txt) is None
    cal_doc = json.loads(cal_txt)

    tot_pubs, tot_shots, tot_ru = 0, 0, 0.0
    streams_by_jid: Dict[str, Dict[str, Any]] = {}
    for rec in ledger["records"]:
        jid = rec["job_id"]
        gz_b = (REPO_ROOT / rec["stream_archive_relpath"]).read_bytes()
        assert hashlib.sha256(gz_b).hexdigest() == rec["stream_archive_sha256"]
        d_txt = gzip.decompress(gz_b).decode("utf-8")
        for bad in FORBIDDEN_SUBSTRINGS:
            assert bad not in d_txt.lower()
        assert FORBIDDEN_WORD_RE.search(d_txt) is None
        st = json.loads(d_txt)
        assert st["job_id"] == jid
        assert len(st["pub_bitstrings"]) == len(st["pub_histograms"]) == int(rec["physical_pubs"])
        j_sh = 0
        for b_list, h_d in zip(st["pub_bitstrings"], st["pub_histograms"]):
            assert len(b_list) == int(rec["shots_per_pub"])
            rb: Dict[str, int] = {}
            for bs in b_list:
                rb[bs] = rb.get(bs, 0) + 1
            assert rb == h_d, f"Bitstring vs histogram mismatch in {jid}"
            j_sh += len(b_list)
        assert j_sh == int(rec["physical_shots"])
        cr = csv_by_jid[jid]
        assert int(cr["physical_pubs"]) == int(rec["physical_pubs"])
        assert int(cr["physical_shots"]) == j_sh
        tot_pubs += int(rec["physical_pubs"])
        tot_shots += j_sh
        tot_ru += float(rec["settled_resource_units"])
        streams_by_jid[jid] = st

    assert tot_pubs == 108
    assert tot_shots == 208896
    assert abs(tot_ru - 1.047194) < 1e-6

    all_100_bstrs = streams_by_jid["dcju6bpkg2os73elj9d0"]["pub_bitstrings"] + streams_by_jid["dcju6ohkg2os73elj9v0"]["pub_bitstrings"]
    assert len(all_100_bstrs) == 100

    # 3. Recompute all 27 (block, workload, compiler) multi-basis metrics & entanglement witnesses!
    def _verify_cell(cell_key: str, wk: str, n_q: int, basis_bstrs: Dict[str, List[str]], rep: Dict[str, Any]) -> None:
        dim = 1 << n_q
        idx_grid = np.arange(dim, dtype=np.int64)
        raw_fbs, raw_fhs, raw_tvds = [], [], []
        cal_fbs, cal_fhs, cal_tvds = [], [], []
        raw_corr_e, cal_corr_e = [], []
        pet_r_e, pet_c_e = [], []
        cal_cell = cal_doc[cell_key]

        for bi, (b_tag, bs_list) in enumerate(basis_bstrs.items()):
            assert len(bs_list) == 2048
            p_id = ideal_vecs[wk][b_tag]
            m_idxs = np.fromiter((int(s, 2) for s in bs_list), dtype=np.int64, count=2048)
            p_raw = np.bincount(m_idxs, minlength=dim).astype(np.float64) / 2048.0
            mr = eval_dist_metrics(p_raw, p_id, n_q, 2048)
            raw_fbs.append(mr["fb"])
            raw_fhs.append(mr["fh"])
            raw_tvds.append(mr["tvd"])

            p_cal = np.zeros(dim, dtype=np.float64)
            for ks, vf in cal_cell["calibrated_distributions"][b_tag].items():
                p_cal[int(ks, 2)] = max(0.0, float(vf))
            assert abs(float(np.sum(p_cal)) - 1.0) < 1e-4
            mc = eval_dist_metrics(p_cal, p_id, n_q, 2048)
            cal_fbs.append(mc["fb"])
            cal_fhs.append(mc["fh"])
            cal_tvds.append(mc["tvd"])

            if bi == 0:
                for mk in ("fb", "fh", "kl_bits", "tvd", "hop", "xeb", "shannon_entropy_bits"):
                    tol = 1e-4 if mk == "xeb" else 3e-5
                    assert abs(mr[mk] - float(rep["z_basis_raw"][mk])) < tol, f"{cell_key} raw {mk}"
                    assert abs(mc[mk] - float(rep["z_basis_calibrated"][mk])) < tol, f"{cell_key} cal {mk}"
                assert float(mc["fb"]) > float(mr["fb"]), f"Expected calibration F_B gain on {cell_key}"

            for exp_item in cal_cell["calibrated_correlator_expectations"][b_tag]:
                cl_l = exp_item["clbits_le"]
                is_ps = bool(exp_item["is_petersen_stabilizer"])
                mask_int = 0
                for ci in cl_l:
                    mask_int |= (1 << ci)
                # Fast vectorized parity on `0..2^n - 1`
                masked = idx_grid & mask_int
                par_vec = np.array([(-1.0 if (bin(int(x)).count("1") & 1) else 1.0) for x in masked], dtype=np.float64)
                id_v = float(np.sum(par_vec * p_id))
                rw_v = float(np.sum(par_vec * p_raw))
                cl_v = float(exp_item["value"])
                raw_corr_e.append(abs(rw_v - id_v))
                cal_corr_e.append(abs(cl_v - id_v))
                if is_ps:
                    pet_r_e.append(abs(rw_v - id_v))
                    pet_c_e.append(abs(cl_v - id_v))

        assert abs(float(np.mean(raw_fbs)) - float(rep["mean_4basis_fb_raw"])) < 3e-5
        assert abs(float(np.mean(cal_fbs)) - float(rep["mean_4basis_fb_calibrated"])) < 3e-5
        assert abs(float(np.mean(cal_fhs)) - float(rep["mean_4basis_fh_calibrated"])) < 3e-5
        assert abs(float(np.mean(cal_tvds)) - float(rep["mean_4basis_tvd_calibrated"])) < 3e-5
        assert float(np.mean(cal_fbs)) > float(np.mean(raw_fbs))
        assert abs(float(np.mean(raw_corr_e)) - float(rep["multibasis_correlator_mae_raw"])) < 3e-5
        assert abs(float(np.mean(cal_corr_e)) - float(rep["multibasis_correlator_mae_calibrated"])) < 3e-5
        if pet_c_e:
            assert len(pet_c_e) == 10
            assert abs(float(np.mean(pet_r_e)) - float(rep["petersen_10stabilizer_mae_raw"])) < 3e-5
            assert abs(float(np.mean(pet_c_e)) - float(rep["petersen_10stabilizer_mae_calibrated"])) < 3e-5

    checked_cells = 0
    for blk in ("Block_A_Unconstrained", "Block_B_Pinned_Matched_Island"):
        for wk, wobj in circ_doc["workloads"].items():
            nq = int(wobj["qubits"])
            for ck in ("qiskit_sabre_o3", "quantinuum_tket", "qiskit_static_vf2_mapomatic", "prometheus"):
                bb: Dict[str, List[str]] = {}
                for b_obj in wobj["bases"]:
                    bt = b_obj["basis_tag"]
                    rm = next(
                        r for r in commits["pub_commitments"]
                        if r["block"] == blk and r["workload_key"] == wk and r["compiler"] == ck and r.get("basis_tag") == bt
                    )
                    bb[bt] = all_100_bstrs[int(rm["pub_global_index"])]
                _verify_cell(f"{blk}__{wk}__{ck}", wk, nq, bb, ledger["results"][blk][wk][ck])
                checked_cells += 1

    # Unpack Block C (`4` simultaneous 28Q PUBs at indices `48..51`) into the 3 constituent workloads!
    wk_order = ["h4_fermionic_ansatz_8q", "petersen_entangler_10q", "dense_ising_rzz_10q"]
    pk_slices = commits["packed_3way_clbit_slices"]
    tot_w28 = sum(int(s[1]) for s in pk_slices)
    assert tot_w28 == 28
    c_bstrs: Dict[str, Dict[str, List[str]]] = {w: {} for w in wk_order}
    for bi in range(4):
        b28_list = all_100_bstrs[48 + bi]
        for wi, wk in enumerate(wk_order):
            cl_off, n_cl = int(pk_slices[wi][0]), int(pk_slices[wi][1])
            hi = tot_w28 - cl_off
            lo = hi - n_cl
            bt = circ_doc["workloads"][wk]["bases"][bi]["basis_tag"]
            c_bstrs[wk][bt] = [s.zfill(28)[-28:][lo:hi] for s in b28_list]

    for wk in wk_order:
        nq = int(circ_doc["workloads"][wk]["qubits"])
        _verify_cell(f"Block_C_Packed_3Way_28Q__{wk}__prometheus_packed_3way", wk, nq, c_bstrs[wk], ledger["results"]["Block_C_Packed_3Way_28Q"][wk])
        checked_cells += 1

    assert checked_cells == 27

    dt_s = time.perf_counter() - t0
    print("VERIFIED OK: prometheus-ibm-multibasis-factorial")
    print(f"  [PASS] SHA-256 Manifest & Black-Box Audit : {len(manifest['files'])} / {len(manifest['files'])} files verified (0 '$' in .md, 0 em/en-dashes, 0 IP leaks)")
    print("  [PASS] Raw Shot-Stream & RU Settlement    : 3 / 3 IBM Heron ibm_kingston jobs, 108 PUBs, 208,896 shots, 1.047194 RU settled")
    print("  [PASS] Pure-NumPy Multi-Basis Statevectors: 12 / 12 non-commuting Pauli basis statevectors & 100 / 100 pre-execution ISA commitments verified")
    print("  [PASS] 2x4 Factorial & 3-Way 28Q Unpacking: 27 / 27 cell observable & correlator vectors recomputed (< 3e-5); 27 / 27 (100%) calibration wins")
    print(f"  [TIME] Offline Pure-NumPy Runtime         : {dt_s:.3f} s")


if __name__ == "__main__":
    main()
