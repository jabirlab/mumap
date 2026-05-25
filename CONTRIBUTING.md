# Contributing to MUMAP

Thank you for your interest in contributing to the **Mumbai Urban Microbiome Atlas Project (MUMAP)**! We welcome contributions of environmental antimicrobial susceptibility profiling data from researchers, students, and institutions across Mumbai.

By contributing your data, you help construct a high-resolution, crowd-sourced atlas mapping antimicrobial resistance (AMR) across Mumbai's distinct aquatic and terrestrial ecosystems.

---

## Data Collection Schema

We enforce a strict raw data schema to ensure that all submissions can be programmatically parsed and analyzed by the MUMAP data pipeline. 

Your contribution must be submitted as a single-row or multi-row CSV file containing the following columns:

| Column Name | Type | Description | Validation Boundaries |
| :--- | :--- | :--- | :--- |
| `contributor_name` | String | Full name of the researcher | Required, non-empty |
| `institution` | String | Affiliated college or university | Required |
| `email` | String | Academic/professional email | Must be a valid email format |
| `site_name` | String | Name of the sampling location | Required |
| `environment_type` | String | Category of environmental site | Must be: `Urban sewage creek`, `Hospital effluent zone`, `Coastal beach`, or `Domestic canal` |
| `latitude` | Decimal | GPS Latitude coordinates | Must be within Mumbai boundaries: `[18.8500, 19.3500]` |
| `longitude` | Decimal | GPS Longitude coordinates | Must be within Mumbai boundaries: `[72.7000, 73.1500]` |
| `collection_date` | Date | Date when samples were collected | Format: `YYYY-MM-DD` (cannot be in the future) |
| `AMP` | Integer | Ampicillin disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `CIP` | Integer | Ciprofloxacin disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `TET` | Integer | Tetracycline disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `GEN` | Integer | Gentamicin disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `CHL` | Integer | Chloramphenicol disk zone diameter (mm)| Must be an integer `[6, 50]` |
| `CTX` | Integer | Cefotaxime disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `SXT` | Integer | Co-trimoxazole disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `MEM` | Integer | Meropenem disk zone diameter (mm) | Must be an integer `[6, 50]` |
| `notes` | String | Site observations / remarks | Optional |

---

## Submission Workflow (GitHub Pull Request)

Our CI/CD pipeline automated workflow will validate your submission before merging it into the master database. 

1. **Fork** the [MUMAP GitHub Repository](https://github.com/jabir-hussain/mumap).
2. Create a new staging branch:
   ```bash
   git checkout -b contribution/your-name
   ```
3. Prepare your contribution CSV file. You can fill out the form on our interactive [Submit Data](https://jabir-hussain.github.io/mumap/submit.html) portal and download your validated file.
4. Save the CSV file inside the `data/contributions/` folder. Name it using the convention: `contribution_[your_name].csv`.
5. Push your branch and open a **Pull Request (PR)** against the `main` branch.
6. The automated **Contribution Validator GitHub Action** will run:
   - If validations pass: The PR will be flagged for merge.
   - If validations fail: The action will post a PR comment highlighting specific errors (e.g. coordinates outside Mumbai, invalid disk sizes) so you can edit and push corrections.
7. Once merged, the deploy pipeline runs, executes the analysis pipeline, and updates the public atlas. Your sampling marker will appear live on the map!
