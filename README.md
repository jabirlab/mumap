# 🦠 MUMAP — Mumbai Urban Microbiome Atlas Project

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python Version" />
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white" alt="Streamlit App" />
  <img src="https://img.shields.io/badge/GitHub%20Pages-222222?style=for-the-badge&logo=GitHub&logoColor=white" alt="GitHub Pages" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License" />
</p>

### **Antimicrobial Resistance (AMR) Environmental Surveillance Platform**
#### *Science Honours Program (SHP) | HSNC University, Mumbai*

---

### 🌐 Live Platform Access
*   **GitHub Repository:** [github.com/jabirlab/mumap](https://github.com/jabirlab/mumap)
*   **Live Interactive Web Atlas:** [jabirlab.github.io/mumap](https://jabirlab.github.io/mumap)
*   **Interactive Streamlit Portal:** [mymumap.streamlit.app](https://mymumap.streamlit.app)

---

## 1. Executive Summary & Core Objectives

**MUMAP** is a production-grade, open-source, full-stack environmental surveillance web application designed to map, visualize, and analyze antimicrobial resistance (AMR) profiles, sigmoidal dose-response kinetics, biofilm formation capacity, drug synergies, and genotypic-phenotypic concordance. The platform interprets real-world datasets collected across **7 ecologically distinct sampling sites in Mumbai** (comprising hospital effluents, domestic canals, sewage creeks, and coastal beaches) during the high-monsoon season of 2026.

MUMAP leverages a dual-interface architecture powered by a unified programmatic data analysis pipeline:
1.  **Component A — Flagship Static Web Atlas (GitHub Pages):** A premium, dark-mode client-side SPA driven by Leaflet.js, Plotly, Cytoscape.js, and an **in-browser 5-Agent AI Orchestrator** providing instant, scientifically detailed interpretations of hotspots, dose-response fits, and horizontal gene transfer (HGT) transmission networks.
2.  **Component B — Dynamic Researcher Portal (Streamlit Cloud):** A high-performance dashboard for dynamic filtering, statistical testing, sigmoidal fitting, and a secure data contribution validation queue.

---

## 2. Scientific & Mathematical Formulations

MUMAP automates computations across five advanced environmental and pharmacodynamic dimensions:

### A. Phenotypic Susceptibility & Multiple Antibiotic Resistance (MAR) Index
Isolate zone diameters are categorized into **Susceptible (S)**, **Intermediate (I)**, or **Resistant (R)** using standard **CLSI M100 breakpoints** for *Enterobacteriaceae*. The **MAR Index** is calculated per isolate according to Krumperman (1983):

$$\text{MAR Index} = \frac{\text{Number of Resistant Antibiotics}}{\text{Total Antibiotics Tested (8)}}$$

> [!IMPORTANT]
> A MAR Index **$> 0.2$** indicates a high-risk contamination source under active selective pressure (e.g., untreated sewage, hospital effluents), while values $\le 0.2$ indicate baseline environmental exposure.

### B. Pharmacodynamic Dose-Response Fitting & Growth Kinetics
Broth microdilution growth density readings ($\text{OD}_{600}$) across 10 concentrations ($128$ to $0.25\ \mu\text{g/mL}$) are normalized to **% Inhibition**:

$$\text{Inhibition \%} = \left(1 - \frac{\text{OD}_{\text{well}} - \text{OD}_{\text{sterility}}}{\text{OD}_{\text{growth}} - \text{OD}_{\text{sterility}}}\right) \times 100$$

A **4-Parameter Logistic (4PL) Sigmoidal Model** is fitted using non-linear least squares (`scipy.optimize.curve_fit`):

$$y = d + \frac{a - d}{1 + \left(\frac{x}{c}\right)^b}$$

Where:
*   $a$ = Minimum asymptotic response (Bottom plateau, $\approx 0\%$)
*   $d$ = Maximum asymptotic response (Top plateau, $\approx 100\%$)
*   $c$ = **$\text{IC}_{50}$** (Inhibitory concentration at $50\%$ response)
*   $b$ = **Hill Slope** (Cooperativity factor; $b > 2.0$ represents steep bactericidal activity; $b < 1.5$ indicates gradual time-dependent bacteriostatic activity)
*   **$\text{MIC}_{90}$** is calculated analytically from the fitted parameters as the concentration yielding $90\%$ growth inhibition.

### C. Stepanovic Biofilm Capacity Assessment
Biofilm crystal violet absorbance values ($\text{OD}_{570}$) are classified relative to the negative control mean ($\text{OD}_c$) following Stepanovic (2007) standards:
*   **Non-producer:** $\text{OD} \le \text{OD}_c$
*   **Weak producer:** $\text{OD}_c < \text{OD} \le 2 \times \text{OD}_c$
*   **Moderate producer:** $2 \times \text{OD}_c < \text{OD} \le 4 \times \text{OD}_c$
*   **Strong producer:** $\text{OD} > 4 \times \text{OD}_c$

A non-parametric **Spearman Rank Correlation** ($r_s, p$) is computed between biofilm capacity and MAR indices to evaluate co-selection dynamics.

### D. Combination Synergy Checkerboard Assays
To assess therapeutic rescue potential against multi-drug resistant (MDR) isolates, checkerboard combination assays are evaluated using the **Fractional Inhibitory Concentration (FIC) Index**:

$$\text{FIC Index} = \text{FIC}_A + \text{FIC}_B = \frac{\text{MIC}_{A\ \text{combo}}}{\text{MIC}_{A\ \text{alone}}} + \frac{\text{MIC}_{B\ \text{combo}}}{\text{MIC}_{B\ \text{alone}}}$$

Interpreted thresholds:
*   **Synergy:** $\text{FIC} \le 0.5$ (potent cooperative inhibition)
*   **Additive/No Interaction:** $0.5 < \text{FIC} \le 4.0$
*   **Antagonism:** $\text{FIC} > 4.0$ (drugs interfere with each other)

### E. Co-occurrence Transmission Networks
We model gene-flow and spatial co-occurrence using a NetworkX undirected transmission graph:
*   **Nodes:** Bacterial Genera. Node size is scaled by resistance density.
*   **Edges:** Shared resistance profiles at identical sampling sites, weighted by the number of shared classes.
*   **Modularity:** Louvain Modularity Partitioning.
*   **Centrality:** Betweenness Centrality identifies horizontal gene transfer (HGT) bridge vectors. Genera in the top 25th percentile are flagged as **HGT Hubs**.

---

## 3. Five-Agent AI Orchestrator

MUMAP incorporates an active, client-side Multi-Agent AI system to deliver context-specific, scientifically rich explanations of environmental surveillance data.

| Agent Name | Trigger Event | Contextual Data Feed | Role & Specialization |
| :--- | :--- | :--- | :--- |
| **AMR Risk Assessor** | Click Site Marker on Leaflet Map | Site MAR Index, resistance rates, genus composition | Assesses exposure risks, WHO priority pathogen threat level, and public health mitigation strategies. |
| **PD Interpreter** | Select Isolate Dose-Response Curve | $\text{IC}_{50}$, $\text{MIC}_{90}$, Hill slope, $R^2$ fit | Translates sigmoidal parameters into clinical pharmacodynamic susceptibility categories. |
| **Network Analyst** | Select Genera Node in Cytoscape Graph | Centrality metrics, modularity class, shared edges | Identifies horizontal gene transfer (HGT) risks, plasmid exchange pathways, and environmental reservoirs. |
| **Statistical Explainer**| Interact with statistical indicators | Kruskal-Wallis $H$, Chi-Square $\chi^2$, p-values | Educates researchers on hypothesis testing, independence tests, and ANOVA assumptions. |
| **Research Assistant** | Globally accessible floating chat interface | Full JSON metadata, site statistics, raw bibliography | An interactive, friendly chatbot providing explanations of project methods, coliform limits, and bibliography. |

*Note: The flagship web atlas (`agents.js`) utilizes direct, streaming Anthropic Claude API calls if a key is provided, and automatically falls back to an offline intelligent mock streaming engine that generates high-fidelity, scientifically contextualized interpretations.*

---

## 4. Repository Structure

```
mumap/
├── README.md                    ← Flagship documentation & setup guide
├── LICENSE                      ← MIT License
├── CONTRIBUTING.md              ← Researcher guidelines & data schema
├── requirements.txt             ← Python dependencies
├── app.py                       ← High-performance Plotly & Folium Streamlit app
│
├── data/
│   ├── raw/
│   │   ├── sample_sites.csv     ← GPS Coordinates, weather & metadata
│   │   ├── zone_diameters.csv   ← Kirby-Bauer disk readings
│   │   ├── od600_microdilution.csv ← Microplate growth density readings
│   │   ├── biofilm_scores.csv   ← Crystal violet assays in triplicate
│   │   └── synergy_results.csv  ← Checkerboard synergy assays
│   └── contributions/           ← Researcher submission staging directory
│
├── pipeline/
│   ├── main.py                  ← Pipeline orchestrator & markdown compiler
│   ├── mod01_amr.py             ← Breakpoints, MAR index, & statistical tests
│   ├── mod02_doseresponse.py    ← SciPy sigmoidal curve-fitting
│   ├── mod03_biofilm.py         ← Biofilm Stepanovic classifications & ANOVA
│   ├── mod04_synergy.py         ← FIC combination synergy analyzer
│   ├── mod05_insilico.py        ← Genotype-phenotype database matching
│   ├── mod06_network.py         ← NetworkX centralities & Louvain partitions
│   └── validate_contribution.py ← Biological boundary & coordinate validator
│
└── webapp/
    ├── index.html               ← Flagship Leaflet map with AI assistant
    ├── resistance.html          ← Interactive S/I/R heatmaps, Boxplots, Bar charts
    ├── doseresponse.html        ← Sigmoidal scatter-line PD curve explorer
    ├── biofilm.html             ← Biofilm scatter correlations & synergy checkers
    ├── network.html             ← Cytoscape.js force-directed transmission graph
    ├── insilico.html            ← Genotype-phenotype concordance matrix dashboards
    ├── submit.html              ← Staging contribution forms with coordinate picker
    ├── style.css                ← Premium dark navy stylesheet
    ├── app.js                   ← Active link navigations & CSV table exporters
    └── agents.js                ← 5-agent AI orchestrator & mock streaming engine
```

---

## 5. Local Setup & Execution

### A. Prerequisite Installation
Ensure you have Python 3.10+ installed. Clone the repository and install all dependencies:
```bash
git clone https://github.com/jabirlab/mumap.git
cd mumap
pip install -r requirements.txt
```

### B. Execute the Data Pipeline
Running the programmatic pipeline processes the raw CSV tables, performs curve-fitting and network calculations, and outputs optimized JSON structures to `webapp/data/` for the web app:
```bash
python pipeline/main.py
```

### C. Launch the Streamlit Dashboard
Launch the high-performance Streamlit dashboard locally:
```bash
streamlit run app.py
```

### D. Serve the Flagship Web Atlas
Serve the `webapp` folder using a local HTTP server:
```bash
python -m http.server 8000
```
Open **`http://localhost:8000`** in your browser.

---

## 👨‍🔬 Developed By
*   **Student Investigator:** **Jabir Hussain** (BSc Microbiology, KC College, Churchgate, Mumbai)
*   **Academic Affiliation:** **Kishinchand Chellaram (KC) College, HSNC University, Mumbai**
*   **Program:** Science Honours Program (SHP) 2026
