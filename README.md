# MUMAP — Mumbai Urban Microbiome Atlas Project
### **Antimicrobial Resistance (AMR) Environmental Surveillance System**
#### *Special Honours Project (SHP) | HSNC University, Mumbai*

**Student Investigator:** Jabir Hussain (BSc Microbiology, KC College, Churchgate, Mumbai)  
**GitHub Repository:** [github.com/jabir-hussain/mumap](https://github.com/jabir-hussain/mumap)  
**Live Static Web Atlas:** [jabir-hussain.github.io/mumap](https://jabir-hussain.github.io/mumap)  
**Interactive Streamlit Portal:** [jabir-hussain.streamlit.app](https://jabir-hussain.streamlit.app)  

---

## 1. Executive Summary & Goals

**MUMAP** is a production-ready, open-source, full-stack web application designed to visualize and interpret antibiotic resistance (AMR) profiles, dose-response relationships, biofilm capacities, drug synergies, and genotypic-phenotypic concordance data collected across **7 ecologically distinct sampling sites in Mumbai** (Mahim Creek x3, Nair Hospital drains x2, Girgaon Beach x2) during the high-monsoon season (July 2025). 

The platform has two core visual interfaces reading from a shared automated Python data analysis pipeline:
1. **Component A (Static Web Atlas - GitHub Pages):** An interactive, client-side HTML5/CSS3/JavaScript website driven by Leaflet.js, Chart.js, Cytoscape.js, and a 5-agent AI orchestrator. Runs entirely in the browser.
2. **Component B (Interactive Streamlit App - Streamlit Cloud):** A Python-based dashboard for real-time mathematical filtering, dynamic Plotly visualizations, and a secure staging queue for researcher contributions.

---

## 2. Scientific & Mathematical Formulations

MUMAP automates statistical calculations across 5 distinct experimental dimensions:

### A. Phenotypic Susceptibility & MAR Index
Isolate zone diameters (mm) are classified into **Susceptible (S)**, **Intermediate (I)**, or **Resistant (R)** using standard **CLSI M100 breakpoints** for Enterobacteriaceae. The **Multiple Antibiotic Resistance (MAR) Index** is calculated per isolate according to Krumperman (1983):
$$\text{MAR Index} = \frac{\text{Number of Resistant Antibiotics}}{\text{Total Antibiotics Tested (8)}}$$
A MAR index **$> 0.2$** represents a high-risk source of contamination with active selective pressure (human fecal or hospital effluent).

### B. Pharmacodynamic Dose-Response Fitting
Broth microdilution growth density readings ($\text{OD}_{600}$) across 10 concentrations ($128$ to $0.25\ \mu\text{g/mL}$) are averaged and converted to **% Inhibition**:
$$\text{Inhibition \%} = \left(1 - \frac{\text{OD}_{\text{well}} - \text{OD}_{\text{sterility}}}{\text{OD}_{\text{growth}} - \text{OD}_{\text{sterility}}}\right) \times 100$$
We fit a **4-parameter logistic sigmoidal curve** using SciPy:
$$y = \text{Bottom} + \frac{\text{Top} - \text{Bottom}}{1 + \left(\frac{\text{IC}_{50}}{x}\right)^{\text{Hill}}}$$
From the fitted parameters, we extract **$\text{IC}_{50}$**, **$\text{MIC}_{90}$** (concentration causing 90% inhibition), and the cooperativity **Hill slope** (slopes $>2$ indicate steep bactericidal activity; slopes $<1.5$ indicate gradual time-dependent bacteriostatic activity).

### C. Biofilm Stepanovic Classification
Biofilm CV values ($\text{OD}_{570}$) are classified relative to the negative control mean ($\text{OD}_c = 0.08$) using Stepanovic (2007) criteria:
- **Non-biofilm producer:** $\text{OD} \le \text{OD}_c$
- **Weak biofilm producer:** $\text{OD}_c < \text{OD} \le 2 \times \text{OD}_c$
- **Moderate biofilm producer:** $2 \times \text{OD}_c < \text{OD} \le 4 \times \text{OD}_c$
- **Strong biofilm producer:** $\text{OD} > 4 \times \text{OD}_c$

We run a **Spearman Rank Correlation** ($r_s, p$) between biofilm capacity and MAR index to evaluate co-defense emergence.

### D. Combination Synergy Checkerboard
Calculates the **Fractional Inhibitory Concentration (FIC) Index** for MDR isolates:
$$\text{FIC Index} = \frac{\text{MIC}_{\text{A combo}}}{\text{MIC}_{\text{A alone}}} + \frac{\text{MIC}_{\text{B combo}}}{\text{MIC}_{\text{B alone}}}$$
Classified as **Synergy** ($\text{FIC} \le 0.5$), **Additive** ($0.5 < \text{FIC} \le 4.0$), or **Antagonism** ($\text{FIC} > 4.0$).

### E. Co-occurrence Network Analysis
We build a NetworkX undirected graph where:
- **Nodes:** Bacterial genera.
- **Node Size:** Resistance burden.
- **Edges:** Genera sharing resistance profiles at the same site, weighted by the number of shared classes.
- **Metrics:** Betweenness, Degree, and Eigenvector centralities.
- **Clustering:** Louvain modularity community detection. Genera in the top 25% betweenness are flagged as **HGT hubs** (vectors for horizontal gene transfer).

---

## 3. Five-Agent AI Orchestrator

MUMAP incorporates a 5-agent AI framework to deliver context-specific, scientifically detailed analysis. 

| Agent Name | Trigger Action | Context Data | Role / Specialization |
| :--- | :--- | :--- | :--- |
| **AMR Risk Assessor** | Click Site Marker on Map | Site MAR, % Resistance, Genus | Evaluates environmental exposure risks, WHO priority pathogen statuses, and mitigation steps. |
| **PD Interpreter** | Click Sigmoidal Curve | $\text{IC}_{50}$, $\text{MIC}_{90}$, Hill, $R^2$ | Translates logistic parameters into clinical susceptibility context (bactericidal vs. bacteriostatic). |
| **Network Analyst** | Click Network Node | Node centralities, HGT status | Explains co-occurrence sharing, plasmid transmission vectors, and ecological reservoirs. |
| **Statistical Explainer** | Click p-value badge | Test statistic, expected, p-value | Educates students on Kruskal-Wallis, Chi-Square, and ANOVA interpretations. |
| **Research Assistant** | Globally available Chat | Full site JSON metadata | A friendly chatbot that answers questions about project methods, coliform counts, and AMR. |

*Note: The browser app (`agents.js`) supports direct, streamed Anthropic Claude API calls if a key is provided, or seamlessly falls back to a highly intelligent, scientifically rich offline streaming engine that generates contextualized interpretations.*

---

## 4. Repository Structure

```
mumap/
    README.md                    ← Detailed documentation & project context
    LICENSE                      ← MIT License
    CONTRIBUTING.md              ← Guide for uploading data contributions
    requirements.txt             ← Python dependencies
    streamlit_app.py             ← Wide-layout Plotly & Folium Streamlit dashboard

    data/
        raw/
            sample_sites.csv     ← GPS & Site metadata
            zone_diameters.csv   ← Kirby-Bauer disk readings
            od600_microdilution.csv ← Broth microdilution growth values
            biofilm_scores.csv   ← Crystal violet readings in triplicate
            synergy_results.csv  ← Checkerboard synergy assays
        contributions/           ← Researcher submission staging directory

    pipeline/
        main.py                  ← Pipeline orchestrator & markdown log compiler
        mod01_amr.py             ← Breakpoints, MAR index, & statistical tests
        mod02_doseresponse.py    ← SciPy sigmoidal curve-fitting
        mod03_biofilm.py         ← Biofilm Stepanovic classifications & ANOVA
        mod04_synergy.py         ← FIC combination synergy analyzer
        mod05_insilico.py        ← Genotype-phenotype database matching
        mod06_network.py         ← NetworkX centralities & Louvain partitions
        validate_contribution.py ← Biological boundary & coordinate validation

    webapp/
        index.html               ← Flagship Leaflet map with popups & AI assistant
        resistance.html          ← Interactive S/I/R heatmaps, Boxplots, Bar charts
        doseresponse.html        ← Sigmoidal scatter-line PD curve explorer
        biofilm.html             ← Biofilm scatter correlations & synergy checkers
        network.html             ← Cytoscape.js force-directed transmission graph
        insilico.html            ← Genotype-phenotype concordance matrix dashboards
        submit.html              ← Staging contribution forms with coordinate picker
        style.css                ← Premium dark navy stylesheet
        app.js                   ← Active link navigations & CSV table exporters
        agents.js                ← 5-agent AI orchestrator & mock streaming engine
        data/                    ← JSON files compiled by pipeline
```

---

## 5. Local Setup & Execution

### A. Prerequisite Installation
Ensure you have Python 3.10+ installed. Clone the repository and install dependencies:
```bash
git clone https://github.com/jabir-hussain/mumap.git
cd mumap
pip install -r requirements.txt
```

### B. Run the Analysis Pipeline
Executing the pipeline processes all raw CSV datasets, performs statistics, and outputs JSON files to `webapp/data/` for the web interface:
```bash
python pipeline/main.py
```

### C. Launch the Streamlit Dashboard
Execute the interactive Streamlit dashboard locally:
```bash
streamlit run streamlit_app.py
```

### D. Serve the Web Atlas
Serve the `webapp` directory using any static web server. For python:
```bash
python -m http.server 8000
# Open http://localhost:8000 in your browser
```
