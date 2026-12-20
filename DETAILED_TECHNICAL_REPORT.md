# Detailed Technical Report: `156Q` IBM Heron r2 (`ibm_kingston`) Multi-Basis Entanglement-Witness, `2 x 4` Factorial & `3`-Way `28Q` Spatial Multiplexing Study

## 1. Chronological IBM Quantum Job Ledger & Pre-Execution Commitment (`1.047194 RU` Settled, `64.00 s` QPU Time)

All `100` workload Heron ISA circuits (`Block A`: `48` PUBs, `Block C`: `4` PUBs, `Block B`: `48` PUBs) were compiled after `Job 1` (`dcju5gm3bgfs73dpl3c0`) and cryptographically committed in [`data/PRE_EXECUTION_ISA_COMMITMENT.json`](data/PRE_EXECUTION_ISA_COMMITMENT.json) strictly prior to submitting `Job 2` (`dcju6bpkg2os73elj9d0`) and `Job 3` (`dcju6ohkg2os73elj9v0`). Within `Block A` and `Block B`, compilers were mirror-interleaved across measurement bases (`ABCD` on `B_0`, `DCBA` on `B_1`, `ABCD` on `B_2`, `DCBA` on `B_3`) inside single unified `SamplerV2` jobs (`0.0 s` inter-compiler queue drift). For every `(block, compiler, circuit)` cell, the state-preparation unitary was routed once and terminal native single-qubit Pauli basis rotations (`Z -> I`, `X -> rz(pi/2) sx rz(pi/2)`, `Y -> sx rz(pi/2)`) were appended immediately prior to measurement, guaranteeing `100.0%` identical physical qubits and `CZ` schedules across all `4` bases.

### Table 1: Chronological IBM Heron r2 (`ibm_kingston`) Hardware Job Ledger

| Order | IBM Quantum Job ID | Job Role | Submitted (`UTC`) | Completed (`UTC`) | Wall `s` (↓) | QPU `s` (↓) | Settled `RU` (↓) | Physical PUBs | Shots / PUB | Total Shots | Stream SHA-256 Prefix |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `1` | `dcju5gm3bgfs73dpl3c0` | `pre_execution_characterization_screen` | `14:14:26Z` | `14:15:20Z` | `53.72` | `4.00` | `0.053101` | `8` | `512` | `4,096` | `3e85d40db879...` |
| `2` | `dcju6bpkg2os73elj9d0` | `block_a_unconstrained_and_block_c_3way_multiplexed` | `14:16:15Z` | `14:16:59Z` | `43.86` | `31.00` | `0.516245` | `52` | `2,048` | `106,496` | `121d2993717c...` |
| `3` | `dcju6ohkg2os73elj9v0` | `block_b_pinned_matched_island_control` | `14:17:06Z` | `14:17:49Z` | `43.12` | `29.00` | `0.477848` | `48` | `2,048` | `98,304` | `e8c82ae240f8...` |

---

## 2. Per-Workload `2 x 4` Factorial & `3`-Way Multiplexed Evaluation (`2,048` Shots / PUB)

### Table 2: `8Q` Non-Local Fermionic Molecular Ansatz (`h4_fermionic_ansatz_8q.qasm`, `52` Logical `CX`, Bases `Z^8, X^8, Y^8, XXYYXXYY`)

| Block & Compiler Arm | IBM Job ID | Compiled `CZ` (↓) | `Z`-Basis `F_B` (`Cal`) (↑) | `Z`-Basis `F_H` (`Cal`) (↑) | `Z`-Basis `HOP` (`Cal`) (↑) | `Z`-Basis `XEB` (`Cal`) (↑) | `Z`-Basis Entropy (`Ideal = 2.4295`) (↓) | `Z`-Basis `|Delta <Z^8>|` (`Cal`) (↓) | `4`-Basis `F_B` (`Cal`) (↑) | `4`-Basis `TVD` (`Cal`) (↓) | Multi-Basis Correlator `MAE` (`Raw` / `Cal`) (↓) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Block A: Qiskit SABRE O3` | `dcju6bpkg2os73elj9d0` | `90` | **`0.8456`** | **`0.7151`** | **`0.7210`** | **`52.1203`** | `4.4942` | **`0.3803`** | `0.9202` | `0.2242` | `0.04740` / `0.04475` |
| `Block A: Quantinuum TKET` | `dcju6bpkg2os73elj9d0` | `118` | `0.7214` | `0.5204` | `0.5330` | `36.8657` | `5.3736` | `0.5964` | `0.8554` | `0.3459` | `0.07407` / `0.07020` |
| `Block A: 20-Seed Static VF2` | `dcju6bpkg2os73elj9d0` | **`85`** | `0.8443` | `0.7128` | `0.7203` | `51.7836` | `4.4692` | `0.3842` | **`0.9221`** | **`0.2081`** | `0.04308` / `0.04045` |
| **`Block A: Prometheus`** | `dcju6bpkg2os73elj9d0` | **`85`** | `0.8410` | `0.7072` | `0.7157` | `52.0239` | **`4.4641`** | `0.4097` | `0.9215` | `0.2179` | **`0.04272`** / **`0.03971`** |
| `Block B: Qiskit SABRE O3` | `dcju6ohkg2os73elj9v0` | `87` | **`0.8555`** | **`0.7318`** | **`0.7382`** | `53.0801` | **`4.3363`** | **`0.3536`** | `0.9242` | `0.2189` | `0.04565` / `0.04260` |
| `Block B: Quantinuum TKET` | `dcju6ohkg2os73elj9v0` | `100` | `0.8377` | `0.7017` | `0.7100` | `50.8406` | `4.5013` | `0.3610` | `0.9157` | `0.2323` | `0.05370` / `0.04998` |
| `Block B: 20-Seed Static VF2` | `dcju6ohkg2os73elj9v0` | **`85`** | `0.8545` | `0.7301` | `0.7347` | **`53.2754`** | `4.3490` | `0.3589` | **`0.9260`** | **`0.2088`** | `0.04505` / `0.04217` |
| **`Block B: Prometheus`** | `dcju6ohkg2os73elj9v0` | **`85`** | `0.8524` | `0.7266` | `0.7315` | `52.6795` | `4.4089` | `0.3894` | `0.9251` | `0.2107` | **`0.04473`** / **`0.04140`** |
| **`Block C: Prometheus 3-Way 28Q`** | `dcju6bpkg2os73elj9d0` | `425` (`28Q`) | `0.8273` | `0.6845` | `0.6940` | `50.3770` | `4.6531` | `0.4019` | `0.9123` | `0.2369` | `0.04809` / `0.04470` |

### Table 3: `10Q` Non-Planar Petersen Graph Entangler (`petersen_entangler_10q.qasm`, `45` Logical `CZ`, `3`-Coloring Stabilizer Bases)

| Block & Compiler Arm | IBM Job ID | Compiled `CZ` (↓) | `Z`-Basis `F_B` (`Cal`) (↑) | `Z`-Basis `F_H` (`Cal`) (↑) | `Z`-Basis `HOP` (`Cal`) (↑) | `Z`-Basis `XEB` (`Cal`) (↑) | `Z`-Basis Entropy (`Ideal = 8.7348`) (↓) | `4`-Basis `F_B` (`Cal`) (↑) | `4`-Basis `TVD` (`Cal`) (↓) | Multi-Basis Correlator `MAE` (`Cal`) (↓) | `10`-Stabilizer Witness `MAE` (`Raw` / `Cal`) (↓) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Block A: Qiskit SABRE O3` | `dcju6bpkg2os73elj9d0` | `195` | `0.8856` | `0.7843` | `0.7673` | `2.4326` | `8.9089` | `0.8891` | `0.3205` | `0.03717` | `0.07243` / `0.06859` |
| `Block A: Quantinuum TKET` | `dcju6bpkg2os73elj9d0` | `258` | `0.8535` | `0.7284` | `0.7540` | `2.0616` | `8.9051` | `0.8479` | `0.3956` | `0.05045` | `0.10828` / `0.10100` |
| `Block A: 20-Seed Static VF2` | `dcju6bpkg2os73elj9d0` | **`167`** | `0.8944` | `0.8000` | **`0.7954`** | `2.4598` | `8.8774` | `0.8923` | `0.3128` | `0.03599` | **`0.06926`** / **`0.06466`** |
| **`Block A: Prometheus`** | `dcju6bpkg2os73elj9d0` | `181` | **`0.8970`** | **`0.8045`** | `0.7947` | **`2.5410`** | **`8.8429`** | **`0.8935`** | **`0.3120`** | **`0.03276`** | `0.07829` / `0.07263` |
| `Block B: Qiskit SABRE O3` | `dcju6ohkg2os73elj9v0` | `194` | `0.8861` | `0.7852` | `0.7715` | `1.9766` | `9.0384` | `0.8904` | `0.3263` | `0.03993` | `0.08053` / `0.07732` |
| `Block B: Quantinuum TKET` | `dcju6ohkg2os73elj9v0` | `246` | `0.8814` | `0.7768` | `0.7801` | `2.2654` | `8.9237` | `0.8848` | `0.3249` | `0.03536` | `0.07692` / `0.07369` |
| `Block B: 20-Seed Static VF2` | `dcju6ohkg2os73elj9v0` | **`178`** | `0.8977` | `0.8058` | **`0.8155`** | **`2.5820`** | **`8.8075`** | `0.8912` | `0.3160` | `0.03389` | `0.06888` / `0.06413` |
| **`Block B: Prometheus`** | `dcju6ohkg2os73elj9v0` | `188` | **`0.9042`** | **`0.8175`** | `0.7958` | `2.3401` | `8.9321` | **`0.8998`** | **`0.3021`** | **`0.03233`** | **`0.05515`** / **`0.04978`** |
| **`Block C: Prometheus 3-Way 28Q`** | `dcju6bpkg2os73elj9d0` | `425` (`28Q`) | `0.8834` | `0.7805` | `0.7962` | `2.2161` | `8.9194` | `0.8925` | `0.3165` | `0.03297` | `0.06921` / `0.06249` |

### Table 4: `10Q` All-to-All `K_10` Dense Ising `R_ZZ` Evolution (`dense_ising_rzz_10q.qasm`, `90` Logical `CX`, Bases `Z^10, X^10, Y^10, X^5 Z^5`)

| Block & Compiler Arm | IBM Job ID | Compiled `CZ` (↓) | `Z`-Basis `F_B` (`Cal`) (↑) | `Z`-Basis `F_H` (`Cal`) (↑) | `Z`-Basis `HOP` (`Cal`) (↑) | `Z`-Basis `XEB` (`Cal`) (↑) | `Z`-Basis Entropy (`Ideal = 9.4976`) (↑) | `Z`-Basis `|Delta <Z^10>|` (`Cal`) (↓) | `4`-Basis `F_B` (`Cal`) (↑) | `4`-Basis `TVD` (`Cal`) (↓) | Multi-Basis Correlator `MAE` (`Raw` / `Cal`) (↓) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Block A: Qiskit SABRE O3` | `dcju6bpkg2os73elj9d0` | `149` | **`0.9018`** | **`0.8132`** | `0.6844` | `0.6030` | `9.3762` | `0.0129` | `0.8939` | `0.3235` | `0.08990` / `0.08580` |
| `Block A: Quantinuum TKET` | `dcju6bpkg2os73elj9d0` | `206` | `0.8885` | `0.7895` | `0.6576` | `0.4413` | **`9.4171`** | **`0.0093`** | `0.8824` | `0.3488` | `0.11045` / `0.10147` |
| `Block A: 20-Seed Static VF2` | `dcju6bpkg2os73elj9d0` | `140` | `0.8906` | `0.7932` | `0.7032` | `0.6134` | `9.2864` | `0.0241` | `0.8853` | `0.3361` | `0.08872` / `0.08535` |
| **`Block A: Prometheus`** | `dcju6bpkg2os73elj9d0` | **`132`** | `0.8988` | `0.8079` | **`0.7293`** | **`0.7466`** | `9.2377` | `0.0336` | **`0.8980`** | **`0.3105`** | **`0.08239`** / **`0.07822`** |
| `Block B: Qiskit SABRE O3` | `dcju6ohkg2os73elj9v0` | `153` | `0.8999` | `0.8099` | `0.6989` | **`0.7238`** | `9.2988` | `0.0084` | `0.8958` | **`0.3155`** | **`0.08359`** / **`0.08021`** |
| `Block B: Quantinuum TKET` | `dcju6ohkg2os73elj9v0` | `164` | `0.8950` | `0.8009` | `0.6866` | `0.5924` | `9.3536` | `0.0372` | `0.8876` | `0.3326` | `0.09793` / `0.09469` |
| `Block B: 20-Seed Static VF2` | `dcju6ohkg2os73elj9v0` | `146` | **`0.9044`** | **`0.8179`** | `0.6787` | `0.5798` | **`9.4035`** | **`0.0026`** | **`0.8966`** | `0.3189` | `0.08863` / `0.08421` |
| `Block B: Prometheus` | `dcju6ohkg2os73elj9v0` | **`141`** | `0.8815` | `0.7770` | **`0.7117`** | `0.5786` | `9.2348` | `0.0131` | `0.8801` | `0.3485` | `0.09289` / `0.09015` |
| **`Block C: Prometheus 3-Way 28Q`** | `dcju6bpkg2os73elj9d0` | `425` (`28Q`) | `0.8850` | `0.7832` | `0.6785` | `0.7219` | `9.2544` | `0.0947` | `0.8806` | `0.3524` | `0.09966` / `0.08987` |
