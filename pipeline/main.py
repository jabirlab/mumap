import os
import sys
import time
import json
import traceback

# Add pipeline folder to path so modules can import correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all module entry points
from mod01_amr import run_amr_module
from mod02_doseresponse import run_doseresponse_module
from mod03_biofilm import run_biofilm_module
from mod04_synergy import run_synergy_module
from mod05_insilico import run_insilico_module
from mod06_network import run_network_module

def main():
    print("=========================================================")
    print("      MUMAP PIPELINE ORCHESTRATOR — RUNNING ALL MODS     ")
    print("=========================================================")
    start_time = time.time()
    
    # Track execution summary
    pipeline_summary = {
        "status": "In Progress",
        "modules": {},
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    modules_to_run = [
        ("mod01_amr", run_amr_module),
        ("mod02_doseresponse", run_doseresponse_module),
        ("mod03_biofilm", run_biofilm_module),
        ("mod04_synergy", run_synergy_module),
        ("mod05_insilico", run_insilico_module),
        ("mod06_network", run_network_module)
    ]
    
    failed = False
    
    for mod_name, mod_func in modules_to_run:
        mod_start = time.time()
        print(f"\n>>> Starting {mod_name}...")
        try:
            mod_func()
            duration = time.time() - mod_start
            pipeline_summary["modules"][mod_name] = {
                "status": "Success",
                "duration_seconds": round(duration, 3)
            }
            print(f">>> Finished {mod_name} successfully in {duration:.2f}s")
        except Exception as e:
            failed = True
            duration = time.time() - mod_start
            err_msg = str(e)
            tb = traceback.format_exc()
            pipeline_summary["modules"][mod_name] = {
                "status": "Failed",
                "duration_seconds": round(duration, 3),
                "error": err_msg,
                "traceback": tb
            }
            print(f"CRITICAL ERROR in {mod_name}: {err_msg}", file=sys.stderr)
            print(tb, file=sys.stderr)
            
    # Compute totals
    total_duration = time.time() - start_time
    pipeline_summary["total_duration_seconds"] = round(total_duration, 3)
    pipeline_summary["status"] = "Failed" if failed else "Success"
    
    # Save pipeline report to json
    os.makedirs("webapp/data", exist_ok=True)
    with open("webapp/data/pipeline_summary.json", "w", encoding="utf-8") as f:
        json.dump(pipeline_summary, f, indent=2)
        
    # Generate a gorgeous markdown report
    generate_markdown_report(pipeline_summary, total_duration)
    
    print("\n=========================================================")
    print(f" MUMAP PIPELINE RUN COMPLETE. Status: {pipeline_summary['status']}")
    print(f" Total Duration: {total_duration:.2f} seconds")
    print("=========================================================")
    
    if failed:
        sys.exit(1)
    else:
        sys.exit(0)

def generate_markdown_report(summary, duration):
    report_path = "webapp/data/pipeline_report.md"
    
    # Collect some statistics from generated files if they exist
    num_isolates = 0
    num_genera = 0
    top_sites = []
    overall_mar_mean = 0.0
    spearman_r = 0.0
    spearman_p = 1.0
    concordance = 0.0
    num_hgt_hubs = 0
    
    try:
        # Load AMR
        if os.path.exists("webapp/data/amr_results.json"):
            with open("webapp/data/amr_results.json", "r", encoding="utf-8") as f:
                amr = json.load(f)
            num_isolates = len(amr["isolates"])
            num_genera = len(set(iso["genus"] for iso in amr["isolates"]))
            
            site_list = []
            for code, stats in amr["site_stats"].items():
                site_list.append((code, stats["mean_mar"]))
            site_list.sort(key=lambda x: x[1], reverse=True)
            top_sites = site_list[:3]
            
            all_mars = [iso["mar_index"] for iso in amr["isolates"]]
            overall_mar_mean = sum(all_mars) / len(all_mars) if len(all_mars) > 0 else 0.0
            
        # Load Biofilm
        if os.path.exists("webapp/data/biofilm.json"):
            with open("webapp/data/biofilm.json", "r", encoding="utf-8") as f:
                bio = json.load(f)
            spearman_r = bio["spearman"]["r"]
            spearman_p = bio["spearman"]["p"]
            
        # Load In Silico
        if os.path.exists("webapp/data/insilico.json"):
            with open("webapp/data/insilico.json", "r", encoding="utf-8") as f:
                ins = json.load(f)
            concordance = ins["summary"]["overall_concordance_pct"]
            
        # Load Network
        if os.path.exists("webapp/data/network.json"):
            with open("webapp/data/network.json", "r", encoding="utf-8") as f:
                net = json.load(f)
            num_hgt_hubs = len(net["hgt_hubs"])
    except Exception as e:
        print(f"Warning: Could not parse results for summary report: {e}")

    md = f"""# MUMAP — Pipeline Run & Analysis Report
**Timestamp:** {summary['timestamp']}  
**Pipeline Run Status:** `{summary['status']}`  
**Execution Time:** `{duration:.2f} seconds`

---

## 1. Executive Summary

The MUMAP pipeline processed **{num_isolates} bacterial isolates** representing **{num_genera} distinct environmental genera** across 7 distinct eco-sampling locations in Mumbai.

### Key Metrics:
- **Overall MAR Resistance Index Mean:** `{overall_mar_mean:.3f}`
- **Top 3 Highly Resistant Sites (by Mean MAR):**
{chr(10).join([f"  1. **{code}** ({stats[0]}): Mean MAR = `{stats[1]:.3f}`" for idx, stats in enumerate(top_sites)]) if top_sites else "  *(No site data)*"}
- **Biofilm vs MAR Correlation (Spearman's r):** `{spearman_r:.3f}` (p-value: `{spearman_p:.4e}`)
- **In Silico (Genotype-Phenotype) Concordance:** `{concordance:.2f}%`
- **Identified Horizontal Gene Transfer (HGT) Hubs:** `{num_hgt_hubs} genera`

---

## 2. Pipeline Module Statuses

| Module Name | Status | Execution Time (s) | Details / Errors |
| :--- | :--- | :--- | :--- |
"""
    for mod, data in summary["modules"].items():
        err = data.get("error", "None")
        md += f"| `{mod}` | **{data['status']}** | {data['duration_seconds']:.2f}s | {err} |\n"
        
    md += """
---
*MUMAP Analysis Pipeline — Developed by Jabir Hussain, HSNC University, Special Honours Project.*
"""
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Generated pipeline report at {report_path}")

if __name__ == "__main__":
    main()
