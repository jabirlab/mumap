import os
import sys
import csv
from datetime import datetime

def validate_csv(file_path):
    print(f"=== Validating Contribution File: {file_path} ===")
    
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' does not exist.")
        return False, ["File not found."]
        
    errors = []
    
    # Required columns
    required_cols = [
        "contributor_name", "institution", "email", "site_name", 
        "latitude", "longitude", "collection_date", "environment_type",
        "AMP", "CIP", "TET", "GEN", "CHL", "CTX", "SXT", "MEM"
    ]
    
    # Mumbai bounding box coordinates
    lat_min, lat_max = 18.85, 19.35
    lng_min, lng_max = 72.70, 73.15
    
    abx_list = ["AMP", "CIP", "TET", "GEN", "CHL", "CTX", "SXT", "MEM"]
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            # Check for dialect/header
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            
            if not headers:
                return False, ["CSV file is empty or missing headers."]
                
            # Verify headers
            missing_cols = [col for col in required_cols if col not in headers]
            if missing_cols:
                return False, [f"Missing required columns in CSV: {missing_cols}"]
                
            row_count = 0
            for idx, row in enumerate(reader):
                row_count += 1
                row_num = idx + 2 # 1-based indexing + header row
                
                # Check empty values
                for col in required_cols:
                    if not row.get(col) or str(row[col]).strip() == "":
                        errors.append(f"Row {row_num}: Column '{col}' is empty.")
                        
                # Validate Email
                email = str(row.get("email", ""))
                if "@" not in email or "." not in email:
                    errors.append(f"Row {row_num}: Invalid email format '{email}'.")
                    
                # Validate Latitude
                try:
                    lat = float(row.get("latitude", 0.0))
                    if not (lat_min <= lat <= lat_max):
                        errors.append(f"Row {row_num}: Latitude {lat} is outside Mumbai boundaries [{lat_min}, {lat_max}].")
                except ValueError:
                    errors.append(f"Row {row_num}: Latitude is not a decimal number.")
                    
                # Validate Longitude
                try:
                    lng = float(row.get("longitude", 0.0))
                    if not (lng_min <= lng <= lng_max):
                        errors.append(f"Row {row_num}: Longitude {lng} is outside Mumbai boundaries [{lng_min}, {lng_max}].")
                except ValueError:
                    errors.append(f"Row {row_num}: Longitude is not a decimal number.")
                    
                # Validate Date
                date_str = str(row.get("collection_date", ""))
                try:
                    date_val = datetime.strptime(date_str, "%Y-%m-%d")
                    if date_val > datetime.now():
                        errors.append(f"Row {row_num}: Collection date '{date_str}' is in the future.")
                except ValueError:
                    errors.append(f"Row {row_num}: Invalid date format '{date_str}', must be YYYY-MM-DD.")
                    
                # Validate Antibiotics (zone diameters in mm)
                for abx in abx_list:
                    val_str = row.get(abx, "")
                    try:
                        val = int(val_str)
                        if not (6 <= val <= 50):
                            errors.append(f"Row {row_num}: Antibiotic {abx} zone diameter {val}mm is out of biological bounds [6, 50].")
                    except ValueError:
                        errors.append(f"Row {row_num}: Antibiotic {abx} value '{val_str}' must be an integer.")
                        
            if row_count == 0:
                errors.append("CSV file contains headers but has no data rows.")
                
    except Exception as e:
        return False, [f"Exception encountered while parsing CSV: {str(e)}"]
        
    if errors:
        print(f"Validation FAILED with {len(errors)} errors:")
        for err in errors[:10]:
            print(f" - {err}")
        if len(errors) > 10:
            print(f" ... and {len(errors) - 10} more errors.")
        return False, errors
    else:
        print("Validation PASSED successfully! All constraints satisfied.")
        return True, []

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python validate_contribution.py <path_to_csv>")
        sys.exit(1)
        
    csv_file = sys.argv[1]
    success, err_list = validate_csv(csv_file)
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
