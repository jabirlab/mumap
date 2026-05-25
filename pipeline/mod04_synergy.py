import os
import json
import pandas as pd
import numpy as np

def run_synergy_module():
    print("--- Running Module 04: Synergy Analysis ---")
    
    # Paths
    synergy_path = "data/raw/synergy_results.csv"
    output_dir = "webapp/data"
    output_path = os.path.join(output_dir, "synergy.json")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Read files
    syn_df = pd.read_csv(synergy_path)
    
    results = []
    
    # Track summary per drug pair
    summary = {
        "AMP+CIP": {"Synergy": 0, "Additive": 0, "Antagonism": 0},
        "CIP+GEN": {"Synergy": 0, "Additive": 0, "Antagonism": 0},
        "CTX+MEM": {"Synergy": 0, "Additive": 0, "Antagonism": 0}
    }
    
    # Track synergy rates per site per drug pair
    site_summary = {}
    
    for idx, row in syn_df.iterrows():
        iso_id = row["isolate_id"]
        site = row["site_code"]
        dA = row["drug_A"]
        dB = row["drug_B"]
        mic_A_alone = row["mic_A_alone"]
        mic_B_alone = row["mic_B_alone"]
        mic_A_combo = row["mic_A_combo"]
        mic_B_combo = row["mic_B_combo"]
        
        # Calculate FIC
        fic_index = (mic_A_combo / mic_A_alone) + (mic_B_combo / mic_B_alone)
        
        # Classify
        if fic_index <= 0.5:
            syn_class = "Synergy"
        elif fic_index > 4.0:
            syn_class = "Antagonism"
        else:
            syn_class = "Additive"
            
        drug_pair = f"{dA}+{dB}"
        
        results.append({
            "isolate_id": iso_id,
            "site_code": site,
            "drug_pair": drug_pair,
            "mic_A_alone": float(mic_A_alone),
            "mic_B_alone": float(mic_B_alone),
            "mic_A_combo": float(mic_A_combo),
            "mic_B_combo": float(mic_B_combo),
            "fic_index": round(float(fic_index), 2),
            "class": syn_class
        })
        
        # Accumulate global summary
        if drug_pair in summary:
            summary[drug_pair][syn_class] += 1
            
        # Accumulate site summaries
        if site not in site_summary:
            site_summary[site] = {}
        if drug_pair not in site_summary[site]:
            site_summary[site][drug_pair] = {"Synergy": 0, "Additive": 0, "Antagonism": 0, "total": 0}
            
        site_summary[site][drug_pair][syn_class] += 1
        site_summary[site][drug_pair]["total"] += 1

    # Format site summary for JSON export
    site_synergy_json = {}
    for site, pairs in site_summary.items():
        site_synergy_json[site] = {}
        for pair, counts in pairs.items():
            tot = counts["total"]
            site_synergy_json[site][pair] = {
                "Synergy": float(counts["Synergy"] / tot) if tot > 0 else 0.0,
                "Additive": float(counts["Additive"] / tot) if tot > 0 else 0.0,
                "Antagonism": float(counts["Antagonism"] / tot) if tot > 0 else 0.0,
                "n_tested": int(tot)
            }

    # Build final JSON
    output_json = {
        "metadata": {
            "title": "MUMAP Antibiotic Combination Synergy Results",
            "last_updated": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "results": results,
        "summary": summary,
        "site_synergy_summary": site_synergy_json
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2)
        
    print(f"Saved synergy results to {output_path}")
    print("Module 04 completed successfully.\n")

if __name__ == "__main__":
    run_synergy_module()
