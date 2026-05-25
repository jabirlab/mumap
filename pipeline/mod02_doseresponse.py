import os
import json
import pandas as pd
import numpy as np
from scipy.optimize import curve_fit
from scipy import stats

def logistic4(x, bottom, top, ic50, hill):
    # To prevent division by zero or negative powers
    x = np.clip(x, 1e-5, None)
    return bottom + (top - bottom) / (1.0 + (ic50 / x) ** hill)

def run_doseresponse_module():
    print("--- Running Module 02: Dose-Response Analysis ---")
    
    # Paths
    micro_path = "data/raw/od600_microdilution.csv"
    output_dir = "webapp/data"
    output_path = os.path.join(output_dir, "curves.json")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Read files
    df = pd.read_csv(micro_path)
    
    # Load genus mapping from zone_diameters.csv
    zone_path = "data/raw/zone_diameters.csv"
    genus_map = {}
    if os.path.exists(zone_path):
        zone_df = pd.read_csv(zone_path)
        for _, row in zone_df.iterrows():
            genus_map[row["isolate_id"]] = row["genus"]
            
    # Unique isolates and antibiotics
    isolates = list(df["isolate_id"].unique())
    abxs = list(df["antibiotic"].unique())
    concs = [128.0, 64.0, 32.0, 16.0, 8.0, 4.0, 2.0, 1.0, 0.5, 0.25]
    
    curves_list = []
    
    # Let's map isolates to their sites
    # Extract site from isolate_id (e.g. MHM-1-001 -> MHM-1)
    def get_site_code(iso_id):
        return "-".join(iso_id.split("-")[:-1])
        
    site_ic50s = {}
    
    for iso_id in isolates:
        site_code = get_site_code(iso_id)
        if site_code not in site_ic50s:
            site_ic50s[site_code] = {abx: [] for abx in abxs}
            
        for abx in abxs:
            sub = df[(df["isolate_id"] == iso_id) & (df["antibiotic"] == abx)]
            if len(sub) == 0:
                continue
                
            # Average replicates
            growth_ctrl = float(sub["growth_control"].mean())
            sterility_ctrl = float(sub["sterility_control"].mean())
            
            avg_ods = []
            for c in concs:
                col = f"c{c if c % 1 != 0 else int(c)}"
                avg_ods.append(float(sub[col].mean()))
                
            avg_ods = np.array(avg_ods)
            
            # Calculate % inhibition: (1 - OD/Growth_Ctrl)*100
            # Clip between 0 and 100
            denom = growth_ctrl - sterility_ctrl
            if denom <= 0:
                denom = 1.0
                
            inhibition_pct = []
            for od in avg_ods:
                val = (1.0 - (od - sterility_ctrl) / denom) * 100.0
                val = max(0.0, min(100.0, val))
                inhibition_pct.append(round(val, 2))
                
            # Fit 4-parameter logistic curve
            xdata = np.array(concs)
            ydata = np.array(inhibition_pct)
            
            # Sorted concentrations ascending for fitting
            sort_idx = np.argsort(xdata)
            x_fit = xdata[sort_idx]
            y_fit = ydata[sort_idx]
            
            # Try to fit
            reliable = True
            try:
                # bounds: bottom[-10, 20], top[80, 110], ic50[0.01, 512], hill[0.5, 10]
                popt, pcov = curve_fit(
                    logistic4, x_fit, y_fit,
                    p0=[0.0, 100.0, 2.0, 1.5],
                    bounds=([-10.0, 80.0, 0.01, 0.5], [20.0, 110.0, 512.0, 10.0]),
                    maxfev=5000
                )
                bottom, top, ic50, hill = popt
                
                # Calculate R-squared
                residuals = y_fit - logistic4(x_fit, *popt)
                ss_res = np.sum(residuals**2)
                ss_tot = np.sum((y_fit - np.mean(y_fit))**2)
                r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
                
                if r_squared < 0.85:
                    reliable = False
                    
            except Exception as e:
                # Fallback estimation if fit fails
                reliable = False
                bottom = 0.0
                top = 100.0
                
                # Estimate IC50 as the concentration where inhibition is closest to 50%
                diffs = np.abs(y_fit - 50.0)
                ic50 = float(x_fit[np.argmin(diffs)])
                hill = 1.0
                r_squared = 0.5
                
            # Calculate MIC at 90% inhibition
            # Formula: MIC = IC50 * ((Top-Bottom)/(90-Bottom) - 1)**(1/Hill)
            if top > 90.0 and bottom < 90.0:
                try:
                    mic_factor = ((top - bottom) / (90.0 - bottom)) - 1.0
                    if mic_factor > 0:
                        mic = ic50 * (mic_factor ** (1.0 / hill))
                    else:
                        mic = ic50 * (9.0 ** (1.0 / hill))
                except Exception:
                    mic = ic50 * (9.0 ** (1.0 / hill))
            else:
                mic = ic50 * (9.0 ** (1.0 / hill))
                
            # Cap MIC at 256 for physical realism
            mic = min(256.0, max(0.01, mic))
            
            curves_list.append({
                "isolate_id": iso_id,
                "site_code": site_code,
                "genus": genus_map.get(iso_id, "Unknown"),
                "antibiotic": abx,
                "concentrations": list(concs),
                "inhibition_pct": list(inhibition_pct),
                "ic50": round(float(ic50), 3),
                "mic": round(float(mic), 3),
                "hill": round(float(hill), 3),
                "r_squared": round(float(r_squared), 4),
                "reliable": bool(reliable)
            })
            
            # Store IC50 for site summary statistics
            if reliable:
                site_ic50s[site_code][abx].append(float(ic50))

    # Calculate site summaries
    site_ic50_summary = {}
    for site, abx_data in site_ic50s.items():
        site_ic50_summary[site] = {}
        for abx, values in abx_data.items():
            if len(values) > 0:
                site_ic50_summary[site][abx] = {
                    "mean_ic50": round(float(np.mean(values)), 3),
                    "median_ic50": round(float(np.median(values)), 3),
                    "std_ic50": round(float(np.std(values)), 3),
                    "n_fits": int(len(values))
                }
            else:
                site_ic50_summary[site][abx] = {
                    "mean_ic50": 0.0, "median_ic50": 0.0, "std_ic50": 0.0, "n_fits": 0
                }

    # Kruskal-Wallis across sites per antibiotic on IC50s
    kruskal_results = {}
    for abx in abxs:
        site_groups = []
        for site in site_ic50_summary.keys():
            vals = site_ic50s[site][abx]
            if len(vals) >= 3: # Need at least 3 points to be statistically sound
                site_groups.append(vals)
                
        if len(site_groups) > 1:
            try:
                kw_stat, kw_p = stats.kruskal(*site_groups)
                kruskal_results[abx] = {
                    "H": float(kw_stat),
                    "p": float(kw_p)
                }
            except Exception as e:
                kruskal_results[abx] = {"error": str(e)}
        else:
            kruskal_results[abx] = {"note": "Insufficient data points across sites for Kruskal-Wallis"}

    # Build final output
    output_json = {
        "metadata": {
            "title": "MUMAP Isolate Dose-Response Curve Fittings",
            "last_updated": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "curves": curves_list,
        "site_ic50_summary": site_ic50_summary,
        "kruskal_wallis_ic50": kruskal_results
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2)
        
    print(f"Saved dose-response results to {output_path}")
    print("Module 02 completed successfully.\n")

if __name__ == "__main__":
    run_doseresponse_module()
