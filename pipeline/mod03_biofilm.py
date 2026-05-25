import os
import json
import pandas as pd
import numpy as np
from scipy import stats

def run_biofilm_module():
    print("--- Running Module 03: Biofilm Analysis ---")
    
    # Paths
    biofilm_path = "data/raw/biofilm_scores.csv"
    amr_path = "webapp/data/amr_results.json"
    output_dir = "webapp/data"
    output_path = os.path.join(output_dir, "biofilm.json")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Read files
    bio_df = pd.read_csv(biofilm_path)
    
    # Load MAR indices from amr_results.json
    mar_map = {}
    if os.path.exists(amr_path):
        with open(amr_path, "r", encoding="utf-8") as f:
            amr_data = json.load(f)
        for iso in amr_data["isolates"]:
            mar_map[iso["id"]] = iso["mar_index"]
    else:
        print(f"Warning: {amr_path} not found. Running with mock MAR indices.")
        # Fallback in case mod01 hasn't run (though main.py ensures it)
        for iso_id in bio_df["isolate_id"]:
            mar_map[iso_id] = 0.25
            
    isolates_list = []
    
    # 1. Process replicates and categories
    for idx, row in bio_df.iterrows():
        iso_id = row["isolate_id"]
        site = row["site_code"]
        genus = row["genus"]
        
        rep1 = row["od570_rep1"]
        rep2 = row["od570_rep2"]
        rep3 = row["od570_rep3"]
        neg_ctrl = row["negative_ctrl_mean"]
        
        mean_od = (rep1 + rep2 + rep3) / 3.0
        
        # Stepanovic criteria
        if mean_od <= neg_ctrl:
            cat = "Non-biofilm"
        elif mean_od <= 2 * neg_ctrl:
            cat = "Weak"
        elif mean_od <= 4 * neg_ctrl:
            cat = "Moderate"
        else:
            cat = "Strong"
            
        mar = mar_map.get(iso_id, 0.0)
        
        isolates_list.append({
            "isolate_id": iso_id,
            "site_code": site,
            "genus": genus,
            "od570_mean": round(float(mean_od), 3),
            "biofilm_category": cat,
            "mar_index": float(mar)
        })

    proc_df = pd.DataFrame(isolates_list)

    # 2. Spearman correlation
    spearman_r, spearman_p = stats.spearmanr(proc_df["mar_index"], proc_df["od570_mean"])
    
    # 3. ANOVA and Normality testing
    # Check normality of mean OD570 using Shapiro-Wilk
    try:
        shapiro_stat, shapiro_p = stats.shapiro(proc_df["od570_mean"])
        normality = {
            "shapiro_wilk_W": float(shapiro_stat),
            "p": float(shapiro_p),
            "is_normal": bool(shapiro_p > 0.05)
        }
    except Exception as e:
        normality = {"error": str(e)}

    # One-way ANOVA across sites
    unique_sites = list(proc_df["site_code"].unique())
    site_groups = [proc_df[proc_df["site_code"] == site]["od570_mean"].values for site in unique_sites]
    
    try:
        f_stat, anova_p = stats.f_oneway(*site_groups)
        anova = {
            "F": float(f_stat),
            "p": float(anova_p)
        }
    except Exception as e:
        anova = {"error": str(e)}

    # 4. Biofilm category frequencies per site
    site_biofilm = {}
    for site in unique_sites:
        site_isolates = proc_df[proc_df["site_code"] == site]
        total = len(site_isolates)
        
        counts = site_isolates["biofilm_category"].value_counts()
        site_biofilm[site] = {
            "Strong": float(counts.get("Strong", 0) / total) if total > 0 else 0.0,
            "Moderate": float(counts.get("Moderate", 0) / total) if total > 0 else 0.0,
            "Weak": float(counts.get("Weak", 0) / total) if total > 0 else 0.0,
            "Non-biofilm": float(counts.get("Non-biofilm", 0) / total) if total > 0 else 0.0
        }

    # 5. Cross-tabulation: biofilm category vs MAR risk class
    # High risk: MAR > 0.2
    proc_df["mar_risk"] = proc_df["mar_index"].apply(lambda x: "High Risk (>0.2)" if x > 0.2 else "Low Risk (<=0.2)")
    crosstab = pd.crosstab(proc_df["biofilm_category"], proc_df["mar_risk"])
    
    crosstab_json = {}
    for cat in ["Non-biofilm", "Weak", "Moderate", "Strong"]:
        crosstab_json[cat] = {
            "Low Risk": int(crosstab.loc[cat, "Low Risk (<=0.2)"]) if cat in crosstab.index and "Low Risk (<=0.2)" in crosstab.columns else 0,
            "High Risk": int(crosstab.loc[cat, "High Risk (>0.2)"]) if cat in crosstab.index and "High Risk (>0.2)" in crosstab.columns else 0
        }

    # Build output
    output_json = {
        "metadata": {
            "title": "MUMAP Biofilm Analysis and AMR Correlation",
            "last_updated": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "isolates": isolates_list,
        "spearman": {
            "r": float(spearman_r),
            "p": float(spearman_p)
        },
        "normality": normality,
        "anova": anova,
        "site_biofilm": site_biofilm,
        "crosstab": crosstab_json
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2)
        
    print(f"Saved biofilm results to {output_path}")
    print("Module 03 completed successfully.\n")

if __name__ == "__main__":
    run_biofilm_module()
