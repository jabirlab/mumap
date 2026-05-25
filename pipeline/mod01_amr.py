import os
import json
import pandas as pd
import numpy as np
from scipy import stats

def run_amr_module():
    print("--- Running Module 01: AMR Analysis ---")
    
    # Paths
    sites_path = "data/raw/sample_sites.csv"
    zone_path = "data/raw/zone_diameters.csv"
    output_dir = "webapp/data"
    output_path = os.path.join(output_dir, "amr_results.json")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Read files
    sites_df = pd.read_csv(sites_path)
    zone_df = pd.read_csv(zone_path)
    
    # Constants
    abx_list = ["AMP", "CIP", "TET", "GEN", "CHL", "CTX", "SXT", "MEM"]
    breakpoints = {
        "AMP": {"R": 13, "S": 17},
        "CIP": {"R": 15, "S": 21},
        "TET": {"R": 14, "S": 19},
        "GEN": {"R": 12, "S": 15},
        "CHL": {"R": 12, "S": 18},
        "CTX": {"R": 14, "S": 23},
        "SXT": {"R": 10, "S": 16},
        "MEM": {"R": 19, "S": 23}
    }
    
    # 1. Classify diameters as S, I, R and calculate MAR
    isolates_list = []
    site_stats_data = {}
    
    for idx, row in zone_df.iterrows():
        isolate_id = row["isolate_id"]
        site_code = row["site_code"]
        genus = row["genus"]
        gram = row["gram_result"]
        
        sir = {}
        r_count = 0
        
        for abx in abx_list:
            val = row[abx]
            bp = breakpoints[abx]
            if val <= bp["R"]:
                res = "R"
                r_count += 1
            elif val >= bp["S"]:
                res = "S"
            else:
                res = "I"
            sir[abx] = res
            
        mar_index = r_count / len(abx_list)
        
        isolates_list.append({
            "id": isolate_id,
            "site": site_code,
            "genus": genus,
            "gram": gram,
            "sir": sir,
            "mar_index": mar_index
        })

    # Prepare DataFrame for statistical calculations
    proc_df = pd.DataFrame(isolates_list)
    
    # 2. Site level stats
    unique_sites = list(sites_df["site_code"].unique())
    site_stats = {}
    
    for site in unique_sites:
        site_isolates = proc_df[proc_df["site"] == site]
        mars = site_isolates["mar_index"].values
        
        # Details from sites_df
        site_info = sites_df[sites_df["site_code"] == site].iloc[0]
        
        site_stats[site] = {
            "site_name": site_info["site_name"],
            "latitude": float(site_info["latitude"]),
            "longitude": float(site_info["longitude"]),
            "environment_type": site_info["environment_type"],
            "collection_date": site_info["collection_date"],
            "weather": site_info["weather"],
            "notes": site_info["notes"],
            "mean_mar": float(np.mean(mars)),
            "median_mar": float(np.median(mars)),
            "std_mar": float(np.std(mars)),
            "n_isolates": int(len(mars))
        }

    # 3. Resistance frequency (% R) per site per antibiotic
    res_freq = {}
    for site in unique_sites:
        res_freq[site] = {}
        site_isolates = proc_df[proc_df["site"] == site]
        n_iso = len(site_isolates)
        
        for abx in abx_list:
            # Count R
            r_count = sum(1 for iso in site_isolates["sir"] if iso[abx] == "R")
            res_freq[site][abx] = float(r_count / n_iso) if n_iso > 0 else 0.0

    # 4. Statistical tests
    statistics = {}
    
    # Kruskal-Wallis test across all sites
    groups = [proc_df[proc_df["site"] == site]["mar_index"].values for site in unique_sites]
    try:
        kw_stat, kw_p = stats.kruskal(*groups)
        statistics["kruskal_wallis"] = {
            "H": float(kw_stat),
            "p": float(kw_p)
        }
    except Exception as e:
        statistics["kruskal_wallis"] = {"error": str(e)}

    # Mann-Whitney U pairwise test
    mw_results = {}
    for idx1, s1 in enumerate(unique_sites):
        for idx2, s2 in enumerate(unique_sites):
            if idx1 < idx2:
                g1 = proc_df[proc_df["site"] == s1]["mar_index"].values
                g2 = proc_df[proc_df["site"] == s2]["mar_index"].values
                try:
                    u_stat, p_val = stats.mannwhitneyu(g1, g2, alternative="two-sided")
                    mw_results[f"{s1}_vs_{s2}"] = {
                        "U": float(u_stat),
                        "p": float(p_val)
                    }
                except Exception as e:
                    mw_results[f"{s1}_vs_{s2}"] = {"error": str(e)}
    statistics["mann_whitney"] = mw_results

    # Chi-square test per antibiotic across sites
    chi_results = {}
    for abx in abx_list:
        # Build contingency table: rows = sites, columns = S/I/R counts
        contingency = []
        for site in unique_sites:
            site_isolates = proc_df[proc_df["site"] == site]
            s_count = sum(1 for iso in site_isolates["sir"] if iso[abx] == "S")
            i_count = sum(1 for iso in site_isolates["sir"] if iso[abx] == "I")
            r_count = sum(1 for iso in site_isolates["sir"] if iso[abx] == "R")
            contingency.append([s_count, i_count, r_count])
            
        contingency = np.array(contingency)
        # Drop columns or rows with all zeros to prevent scipy error
        contingency = contingency[:, ~np.all(contingency == 0, axis=0)]
        
        try:
            if contingency.shape[1] > 1: # Must have at least 2 categories to compare
                chi2_stat, p_val, dof, expected = stats.chi2_contingency(contingency)
                chi_results[abx] = {
                    "chi2": float(chi2_stat),
                    "p": float(p_val),
                    "dof": int(dof)
                }
            else:
                chi_results[abx] = {"note": "No variation in susceptibility across sites"}
        except Exception as e:
            chi_results[abx] = {"error": str(e)}
            
    statistics["chi_square"] = chi_results

    # 5. Build final JSON structure
    output_json = {
        "metadata": {
            "title": "MUMAP Antibiotic Resistance Profiles",
            "last_updated": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "sites": unique_sites,
        "isolates": isolates_list,
        "site_stats": site_stats,
        "resistance_frequency": res_freq,
        "statistics": statistics
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2)
        
    print(f"Saved results to {output_path}")
    print("Module 01 completed successfully.\n")

if __name__ == "__main__":
    run_amr_module()
