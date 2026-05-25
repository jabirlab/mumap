import os
import csv
import random
import numpy as np

# Set random seeds for reproducibility
random.seed(42)
np.random.seed(42)

# Ensure raw data directories exist
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/contributions", exist_ok=True)

# ---------------------------------------------------------
# 1. GENERATE sample_sites.csv
# ---------------------------------------------------------
sites_data = [
    {
        "site_code": "MHM-1",
        "site_name": "Mahim Creek Sample 1",
        "latitude": 19.0413,
        "longitude": 72.8423,
        "environment_type": "Urban sewage creek",
        "collection_date": "2025-07-15",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Overcast post-rain",
        "notes": "Strong sewage odour near main drain outlet, highly turbid water"
    },
    {
        "site_code": "MHM-2",
        "site_name": "Mahim Creek Sample 2",
        "latitude": 19.0415,
        "longitude": 72.8421,
        "environment_type": "Urban sewage creek",
        "collection_date": "2025-07-15",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Overcast",
        "notes": "Mid-creek bank sediment, organic rich black mud"
    },
    {
        "site_code": "MHM-3",
        "site_name": "Mahim Creek Sample 3",
        "latitude": 19.0410,
        "longitude": 72.8426,
        "environment_type": "Urban sewage creek",
        "collection_date": "2025-07-15",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Overcast",
        "notes": "Upstream from main drain, floating debris present"
    },
    {
        "site_code": "NHR-1",
        "site_name": "Nair Hospital Sample 1",
        "latitude": 18.9601,
        "longitude": 72.8200,
        "environment_type": "Hospital effluent zone",
        "collection_date": "2025-07-16",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Cloudy",
        "notes": "East side drain-adjacent soil near infectious disease ward outlet"
    },
    {
        "site_code": "NHR-2",
        "site_name": "Nair Hospital Sample 2",
        "latitude": 18.9603,
        "longitude": 72.8198,
        "environment_type": "Hospital effluent zone",
        "collection_date": "2025-07-16",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Cloudy",
        "notes": "West side perimeter soil, damp and shaded environment"
    },
    {
        "site_code": "GRG-1",
        "site_name": "Girgaon Beach Sample 1",
        "latitude": 18.9560,
        "longitude": 72.8132,
        "environment_type": "Coastal beach",
        "collection_date": "2025-07-17",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Rainy",
        "notes": "High tide line sand, high public recreational activity zone"
    },
    {
        "site_code": "GRG-2",
        "site_name": "Girgaon Beach Sample 2",
        "latitude": 18.9558,
        "longitude": 72.8130,
        "environment_type": "Coastal beach",
        "collection_date": "2025-07-17",
        "timepoint": "T1",
        "collector": "Jabir Hussain",
        "weather": "Rainy",
        "notes": "Low tide line sediment, organic debris washed up"
    }
]

with open("data/raw/sample_sites.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=sites_data[0].keys())
    writer.writeheader()
    writer.writerows(sites_data)

print("Generated sample_sites.csv")

# ---------------------------------------------------------
# 2. GENERATE zone_diameters.csv
# ---------------------------------------------------------
# Breakpoints definition:
# AMP: R<=13, S>=17
# CIP: R<=15, S>=21
# TET: R<=14, S>=19
# GEN: R<=12, S>=15
# CHL: R<=12, S>=18
# CTX: R<=14, S>=23
# SXT: R<=10, S>=16
# MEM: R<=19, S>=23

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

genera_options = ["Escherichia", "Klebsiella", "Pseudomonas", "Acinetobacter", "Enterobacter", "Salmonella", "Citrobacter"]

# We will generate 20 isolates for each of the 7 sites. Total = 140 isolates.
isolates = []
isolate_id_counter = 1

for site in sites_data:
    site_code = site["site_code"]
    site_name = site["site_name"]
    env_type = site["environment_type"]
    
    # Establish resistance profile baselines depending on site type
    if env_type == "Hospital effluent zone":
        # Extremely high resistance, frequently multi-drug resistant
        res_prob = {"AMP": 0.90, "CIP": 0.85, "TET": 0.80, "GEN": 0.70, "CHL": 0.60, "CTX": 0.80, "SXT": 0.80, "MEM": 0.45}
    elif env_type == "Urban sewage creek":
        # High resistance baseline
        res_prob = {"AMP": 0.80, "CIP": 0.65, "TET": 0.70, "GEN": 0.40, "CHL": 0.50, "CTX": 0.55, "SXT": 0.60, "MEM": 0.15}
    else:  # Coastal beach
        # Lower resistance baseline
        res_prob = {"AMP": 0.35, "CIP": 0.15, "TET": 0.25, "GEN": 0.10, "CHL": 0.15, "CTX": 0.15, "SXT": 0.20, "MEM": 0.02}

    for i in range(1, 21):
        isolate_id = f"{site_code}-{i:03d}"
        genus = random.choice(genera_options)
        gram_result = "Gram-negative"
        
        row = {
            "isolate_id": isolate_id,
            "site_code": site_code,
            "site_name": site_name,
            "genus": genus,
            "gram_result": gram_result
        }
        
        for abx in abx_list:
            prob = res_prob[abx]
            rand_val = random.random()
            
            bp = breakpoints[abx]
            if rand_val < prob:
                # Resistant (R)
                # Zone diameter should be between 6mm and R breakpoint
                zone = random.randint(6, bp["R"])
            elif rand_val < prob + 0.10:
                # Intermediate (I)
                # Zone diameter between R+1 and S-1
                zone = random.randint(bp["R"] + 1, bp["S"] - 1)
            else:
                # Susceptible (S)
                # Zone diameter between S and 35mm
                zone = random.randint(bp["S"], 35)
                
            row[abx] = zone
            
        isolates.append(row)

with open("data/raw/zone_diameters.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=isolates[0].keys())
    writer.writeheader()
    writer.writerows(isolates)

print("Generated zone_diameters.csv")

# ---------------------------------------------------------
# 3. GENERATE od600_microdilution.csv
# ---------------------------------------------------------
# 40 selected isolates x 5 antibiotics (CIP, AMP, TET, GEN, MEM) x 10 concentrations x 3 replicates
# We will select 40 isolates evenly across sites.
selected_isolates = []
isolates_per_site_code = {}
for iso in isolates:
    site_code = iso["site_code"]
    if site_code not in isolates_per_site_code:
        isolates_per_site_code[site_code] = []
    isolates_per_site_code[site_code].append(iso)

for site_code, list_iso in isolates_per_site_code.items():
    # Pick 5 or 6 isolates from each site to sum up to 40
    num_to_pick = 6 if site_code in ["MHM-1", "NHR-1", "GRG-1", "MHM-2", "NHR-2"] else 5
    selected_isolates.extend(list_iso[:num_to_pick])

# Trim to exactly 40 isolates
selected_isolates = selected_isolates[:40]

micro_abx = ["CIP", "AMP", "TET", "GEN", "MEM"]
concs = [128.0, 64.0, 32.0, 16.0, 8.0, 4.0, 2.0, 1.0, 0.5, 0.25]

micro_rows = []
for iso in selected_isolates:
    isolate_id = iso["isolate_id"]
    
    for abx in micro_abx:
        # Determine the SIR category of this isolate for this antibiotic based on zone diameter
        zone = iso[abx]
        bp = breakpoints[abx]
        if zone <= bp["R"]:
            sir = "R"
        elif zone >= bp["S"]:
            sir = "S"
        else:
            sir = "I"
            
        # Determine biologically consistent IC50 based on resistance status
        if sir == "R":
            ic50 = random.uniform(16.0, 64.0)
            hill = random.uniform(1.2, 3.5)
        elif sir == "I":
            ic50 = random.uniform(2.0, 8.0)
            hill = random.uniform(0.8, 2.0)
        else:  # Susceptible
            ic50 = random.uniform(0.1, 1.2)
            hill = random.uniform(1.5, 4.0)

        # For 1-2 isolates, make the curve noisy to cause an R-squared < 0.85
        make_unreliable = False
        if isolate_id in ["MHM-1-001", "NHR-2-005"] and abx in ["CIP", "MEM"] and random.random() < 0.5:
            make_unreliable = True
            
        for rep in ["rep1", "rep2", "rep3"]:
            # Baseline controls
            growth_ctrl = random.uniform(0.88, 0.98)
            sterility_ctrl = random.uniform(0.03, 0.05)
            
            row = {
                "isolate_id": isolate_id,
                "antibiotic": abx,
                "replicate": rep
            }
            
            for c in concs:
                # 4-parameter logistic formula: y = Bottom + (Top-Bottom)/(1 + (IC50/x)**Hill)
                # In terms of growth, y represents OD600.
                # y ranges from Sterility (maximum inhibition) to Growth Control (minimum inhibition)
                inhib = 100.0 / (1.0 + (ic50 / c) ** hill)
                
                # Convert inhibition % to actual growth OD600
                od = growth_ctrl * (1.0 - inhib / 100.0) + sterility_ctrl
                
                # Add noise
                noise_std = 0.08 if make_unreliable else 0.015
                od += random.normalvariate(0, noise_std)
                
                # Clip OD to physiological bounds
                od = max(sterility_ctrl, min(growth_ctrl + 0.05, od))
                
                # Round to 2 decimal places
                row[f"c{c if c % 1 != 0 else int(c)}"] = round(od, 2)
                
            row["growth_control"] = round(growth_ctrl, 2)
            row["sterility_control"] = round(sterility_ctrl, 2)
            micro_rows.append(row)

with open("data/raw/od600_microdilution.csv", "w", newline="", encoding="utf-8") as f:
    # Get columns
    colnames = ["isolate_id", "antibiotic", "replicate"] + [f"c{c if c % 1 != 0 else int(c)}" for c in concs] + ["growth_control", "sterility_control"]
    writer = csv.DictWriter(f, fieldnames=colnames)
    writer.writeheader()
    writer.writerows(micro_rows)

print("Generated od600_microdilution.csv")

# ---------------------------------------------------------
# 4. GENERATE biofilm_scores.csv
# ---------------------------------------------------------
# All 140 isolates in triplicate
# Stepanovic classification:
# ODc = negative_ctrl_mean = 0.08
# Non: OD <= ODc | Weak: ODc < OD <= 2xODc | Moderate: 2xODc < OD <= 4xODc | Strong: OD > 4xODc
# Positive correlation with MAR index.

biofilm_rows = []
ODc = 0.08

for iso in isolates:
    isolate_id = iso["isolate_id"]
    site_code = iso["site_code"]
    genus = iso["genus"]
    
    # Calculate this isolate's MAR index (number of resistant classes / 8)
    num_res = 0
    for abx in abx_list:
        zone = iso[abx]
        bp = breakpoints[abx]
        if zone <= bp["R"]:
            num_res += 1
    mar_index = num_res / 8.0
    
    # Base OD570 is driven by MAR index to guarantee statistical significance
    # Base ranges from 0.04 (MAR = 0) to 0.75 (MAR = 1)
    base_od = 0.05 + 0.70 * mar_index
    
    # Replicates
    od_rep1 = max(0.02, base_od + random.normalvariate(0, 0.03))
    od_rep2 = max(0.02, base_od + random.normalvariate(0, 0.03))
    od_rep3 = max(0.02, base_od + random.normalvariate(0, 0.03))
    
    mean_od = (od_rep1 + od_rep2 + od_rep3) / 3.0
    
    if mean_od <= ODc:
        cat = "Non-biofilm"
    elif mean_od <= 2 * ODc:
        cat = "Weak"
    elif mean_od <= 4 * ODc:
        cat = "Moderate"
    else:
        cat = "Strong"
        
    biofilm_rows.append({
        "isolate_id": isolate_id,
        "site_code": site_code,
        "genus": genus,
        "od570_rep1": round(od_rep1, 2),
        "od570_rep2": round(od_rep2, 2),
        "od570_rep3": round(od_rep3, 2),
        "negative_ctrl_mean": ODc,
        "biofilm_category": cat
    })

with open("data/raw/biofilm_scores.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=biofilm_rows[0].keys())
    writer.writeheader()
    writer.writerows(biofilm_rows)

print("Generated biofilm_scores.csv")

# ---------------------------------------------------------
# 5. GENERATE synergy_results.csv
# ---------------------------------------------------------
# MDR isolates only (MAR index > 0.5)
# Tests 3 drug pairs: AMP+CIP, CIP+GEN, CTX+MEM.
# FIC = (combo_A/alone_A) + (combo_B/alone_B)
# Synergy (FIC<=0.5), Additive (0.5<FIC<=4), Antagonism (FIC>4)

synergy_rows = []

for iso in isolates:
    isolate_id = iso["isolate_id"]
    site_code = iso["site_code"]
    
    # Calculate MAR index
    num_res = 0
    for abx in abx_list:
        zone = iso[abx]
        bp = breakpoints[abx]
        if zone <= bp["R"]:
            num_res += 1
    mar_index = num_res / 8.0
    
    if mar_index > 0.5:
        # MDR isolate! Perform checkerboard synergy tests for the 3 drug pairs
        drug_pairs = [("AMP", "CIP"), ("CIP", "GEN"), ("CTX", "MEM")]
        
        for dA, dB in drug_pairs:
            # Let's decide alone MIC based on their resistance
            # If R, MIC alone is high (e.g. 16, 32, 64, 128)
            # If S, MIC alone is low (e.g. 0.5, 1, 2)
            zone_A = iso[dA]
            bp_A = breakpoints[dA]
            mic_A_alone = 64 if zone_A <= bp_A["R"] else 4
            
            zone_B = iso[dB]
            bp_B = breakpoints[dB]
            mic_B_alone = 32 if zone_B <= bp_B["R"] else 2
            
            # Now determine synergy class based on drug pair and site
            # Hospital isolates NHR have higher rates of synergy for CTX+MEM (carbapenem + cephalosporin double beta-lactam)
            # Mahim sewage has additive effects, maybe some antagonism
            pair_name = f"{dA}+{dB}"
            
            rand_val = random.random()
            if pair_name == "CTX+MEM" and "NHR" in site_code:
                # Synergy!
                fic_class = "Synergy"
                mic_A_combo = mic_A_alone / 4
                mic_B_combo = mic_B_alone / 4
            elif pair_name == "CIP+GEN" and rand_val < 0.4:
                # Synergy!
                fic_class = "Synergy"
                mic_A_combo = mic_A_alone / 4
                mic_B_combo = mic_B_alone / 4
            elif rand_val < 0.15:
                # Antagonism
                fic_class = "Antagonism"
                mic_A_combo = mic_A_alone * 2
                mic_B_combo = mic_B_alone * 2
            else:
                # Additive
                fic_class = "Additive"
                mic_A_combo = mic_A_alone / 2
                mic_B_combo = mic_B_alone
                
            fic_index = (mic_A_combo / mic_A_alone) + (mic_B_combo / mic_B_alone)
            
            synergy_rows.append({
                "isolate_id": isolate_id,
                "site_code": site_code,
                "drug_A": dA,
                "drug_B": dB,
                "mic_A_alone": mic_A_alone,
                "mic_B_alone": mic_B_alone,
                "mic_A_combo": mic_A_combo,
                "mic_B_combo": mic_B_combo,
                "fic_index": round(fic_index, 2),
                "synergy_class": fic_class
            })

with open("data/raw/synergy_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=synergy_rows[0].keys())
    writer.writeheader()
    writer.writerows(synergy_rows)

print("Generated synergy_results.csv")
print("Data generation complete!")
