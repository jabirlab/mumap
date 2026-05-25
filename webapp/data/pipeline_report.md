# MUMAP — Pipeline Run & Analysis Report
**Timestamp:** 2026-05-25 02:49:16  
**Pipeline Run Status:** `Success`  
**Execution Time:** `2.28 seconds`

---

## 1. Executive Summary

The MUMAP pipeline processed **140 bacterial isolates** representing **7 distinct environmental genera** across 7 distinct eco-sampling locations in Mumbai.

### Key Metrics:
- **Overall MAR Resistance Index Mean:** `0.479`
- **Top 3 Highly Resistant Sites (by Mean MAR):**
  1. **GRG-2** (NHR-2): Mean MAR = `0.750`
  1. **GRG-2** (NHR-1): Mean MAR = `0.719`
  1. **GRG-2** (MHM-1): Mean MAR = `0.550`
- **Biofilm vs MAR Correlation (Spearman's r):** `0.991` (p-value: `1.6482e-121`)
- **In Silico (Genotype-Phenotype) Concordance:** `60.45%`
- **Identified Horizontal Gene Transfer (HGT) Hubs:** `1 genera`

---

## 2. Pipeline Module Statuses

| Module Name | Status | Execution Time (s) | Details / Errors |
| :--- | :--- | :--- | :--- |
| `mod01_amr` | **Success** | 0.23s | None |
| `mod02_doseresponse` | **Success** | 1.95s | None |
| `mod03_biofilm` | **Success** | 0.05s | None |
| `mod04_synergy` | **Success** | 0.02s | None |
| `mod05_insilico` | **Success** | 0.02s | None |
| `mod06_network` | **Success** | 0.01s | None |

---
*MUMAP Analysis Pipeline — Developed by Jabir Hussain, HSNC University, Special Honours Project.*
