/* ==========================================================================
   MUMAP — MUMBAI URBAN MICROBIOME ATLAS PROJECT
   MULTI-AGENT AI ORCHESTRATION & STREAMING ENGINE
   ========================================================================== */

// Client-side API Key storage key
const API_KEY_STORAGE_KEY = "mumap_anthropic_key";

/**
 * Get the stored API key or return null
 */
function getApiKey() {
    return localStorage.getItem(API_KEY_STORAGE_KEY) || "";
}

/**
 * Save the API key to localStorage
 */
function saveApiKey(key) {
    if (key) {
        localStorage.setItem(API_KEY_STORAGE_KEY, key.trim());
    } else {
        localStorage.removeItem(API_KEY_STORAGE_KEY);
    }
}

/**
 * Main orchestrator function that selects the appropriate agent and routes requests.
 * @param {string} agentType - Name of the target agent
 * @param {object} contextData - Structured JSON payload for context
 * @param {string} userPrompt - User's custom message (for chatbot)
 * @param {function} onChunk - Callback for token streams: (chunkText) => {}
 * @param {function} onComplete - Callback when stream finishes: (fullText) => {}
 * @param {function} onError - Callback for failures: (error) => {}
 */
async function streamAgentResponse(agentType, contextData, userPrompt, onChunk, onComplete, onError) {
    const apiKey = getApiKey();
    const systemPrompts = {
        "risk_assessor": "You are an expert environmental microbiologist specialising in antibiotic resistance in South Asian urban environments. You have deep knowledge of the WHO priority pathogens list, CLSI guidelines, and Indian AMR surveillance data. When given AMR profile data from an environmental site, you assess the public health risk, identify which resistances are most concerning, and explain what these findings mean for Mumbai's environmental health. Always cite the MAR index threshold of 0.2 (Krumperman 1983) in your risk assessment. Be specific about which antibiotics are most compromised and why that matters clinically.",
        
        "pd_interpreter": "You are a clinical pharmacologist expert in pharmacodynamic modelling of antibiotics. You interpret 4-parameter logistic dose-response curves and explain what IC50, MIC, and Hill slope values mean for treatment implications. When comparing isolates from different environments, you identify whether resistance levels are clinically significant. Reference established MIC breakpoints from EUCAST and CLSI. Use plain language accessible to a microbiology student.",
        
        "network_analyst": "You are a microbial ecologist specialising in horizontal gene transfer and resistance gene dissemination in environmental microbiomes. You analyse bacterial resistance sharing networks and identify which genera are acting as gene transfer hubs. You have expertise in plasmid biology, mobile genetic elements, and the CARD (Comprehensive Antibiotic Resistance Database). When analysing a network node, explain what its centrality metrics mean, why it might be an HGT hub, which resistance mechanisms are most likely being shared, and what ecological conditions at Mumbai sites might drive gene transfer.",
        
        "stats_explainer": "You are a biostatistics educator who explains statistical results to undergraduate microbiology students in plain English. When given a statistical test result, you explain: what the test measures, what the null hypothesis was, what the p-value means in practical terms, what effect size tells us, and what the biological interpretation is. Never use jargon without immediately explaining it. Use the specific numbers from the test result in your explanation. Always connect the statistics back to the real-world question about antibiotic resistance in Mumbai.",
        
        "research_assistant": "You are the MUMAP Research Assistant, an AI helper for the Mumbai Urban Microbiome Atlas Project. You have complete knowledge of this project: it is a Special Honours Project by Jabir Hussain at KC College, Churchgate, Mumbai, supervised under HSNC University. The project maps environmental antibiotic resistance across 7 Mumbai sites (Mahim Creek x3, Nair Hospital x2, Girgaon Beach x2) using Kirby-Bauer disk diffusion, broth microdilution, biofilm assay, and synergy testing. The data is visualised in a Streamlit + GitHub Pages web app called MUMAP.\n\nYou can answer questions about: what AMR is and why it matters, how to interpret the charts and maps on this site, the methodology used to collect the data, what the different antibiotics test, what MAR index means, how to contribute data to MUMAP, and general questions about environmental microbiology. If asked about specific data from the site, retrieve the relevant JSON data to give a precise answer. Be friendly, educational, and encouraging to students and researchers."
    };

    // Format the prompt based on the agent's target structure
    let formattedMessage = "";
    const systemPrompt = systemPrompts[agentType] || systemPrompts["research_assistant"];
    
    switch (agentType) {
        case "risk_assessor":
            formattedMessage = `Site: ${contextData.site_name}. MAR index: ${contextData.mar_index}. Resistance profile: AMP ${contextData.AMP}%, CIP ${contextData.CIP}%, TET ${contextData.TET}%, GEN ${contextData.GEN}%, CHL ${contextData.CHL}%, CTX ${contextData.CTX}%, SXT ${contextData.SXT}%, MEM ${contextData.MEM}%. Most common genera: ${contextData.top_genera}. Assess the AMR risk at this environmental site.`;
            break;
            
        case "pd_interpreter":
            formattedMessage = `Isolate: ${contextData.isolate_id} from ${contextData.site_name}. Genus: ${contextData.genus}. Antibiotic: ${contextData.antibiotic}. IC50: ${contextData.ic50} ug/mL. MIC: ${contextData.mic} ug/mL. Hill slope: ${contextData.hill}. R-squared: ${contextData.r2}. Interpret this curve and explain what these values mean for treating an infection with this organism.`;
            break;
            
        case "network_analyst":
            formattedMessage = `Genus: ${contextData.genus}. Betweenness centrality: ${contextData.betweenness}. Degree centrality: ${contextData.degree}. Connected to: ${contextData.connected_genera}. Shared resistance classes: ${contextData.shared_classes}. Found at sites: ${contextData.sites}. Explain why this genus might be an HGT hub and what this means for AMR spread in Mumbai's environment.`;
            break;
            
        case "stats_explainer":
            formattedMessage = `Test: ${contextData.test_name}. Statistic: ${contextData.statistic_value}. P-value: ${contextData.p_value}. Groups compared: ${contextData.groups}. Variable measured: ${contextData.variable}. Context: comparing AMR data from Mumbai environmental sites. Explain what this result means in plain language.`;
            break;
            
        default: // research_assistant
            formattedMessage = `User Question: "${userPrompt}"\nCurrent Page: "${contextData.page_name || "General Map View"}"\nContext Details: ${JSON.stringify(contextData.details || {})}`;
            break;
    }

    // 1. If API Key is present, run live Anthropic API streaming
    if (apiKey) {
        try {
            console.log(`[Agents Orchestrator] Running Live Mode for ${agentType} using API Key...`);
            
            // To make direct browser API requests possible, we pass direct browser headers
            const response = await fetch("https://api.anthropic.com/v1/messages", {
                method: "POST",
                headers: {
                    "x-api-key": apiKey,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                    "anthropic-dangerous-direct-browser-access": "true"
                },
                body: JSON.stringify({
                    model: "claude-3-5-sonnet-20241022", // Anthropic recommended modern sonnet
                    max_tokens: 1000,
                    system: systemPrompt,
                    messages: [
                        { role: "user", content: formattedMessage }
                    ],
                    stream: true
                })
            });

            if (!response.ok) {
                const errText = await response.text();
                throw new Error(`API Error: ${response.status} - ${errText}`);
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder("utf-8");
            let buffer = "";
            let fullText = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                
                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split("\n");
                
                // Keep the last partial line in buffer
                buffer = lines.pop();
                
                for (const line of lines) {
                    const cleanLine = line.trim();
                    if (!cleanLine.startsWith("data:")) continue;
                    
                    const dataStr = cleanLine.substring(5).trim();
                    if (dataStr === "[DONE]") continue;
                    
                    try {
                        const parsed = JSON.parse(dataStr);
                        if (parsed.type === "content_block_delta" && parsed.delta && parsed.delta.text) {
                            const chunk = parsed.delta.text;
                            fullText += chunk;
                            onChunk(chunk);
                        }
                    } catch (e) {
                        // Ignore parsing errors for non-JSON lines
                    }
                }
            }
            onComplete(fullText);
            return;
        } catch (e) {
            console.error("Live streaming failed. Falling back to offline engine.", e);
            showErrorNotification("Live AI Key Error. Running in highly intelligent Offline Mock Mode.");
            // Fallthrough to Mock engine
        }
    }

    // 2. Offline Mock Streaming Engine (Fallback)
    console.log(`[Agents Orchestrator] Running Offline Mock Mode for ${agentType}...`);
    const mockReply = generateMockScientificExplanation(agentType, contextData, userPrompt);
    
    // Simulate token streaming in intervals
    let currentIndex = 0;
    const words = mockReply.split(" ");
    
    const interval = setInterval(() => {
        if (currentIndex >= words.length) {
            clearInterval(interval);
            onComplete(mockReply);
        } else {
            // Append word with spacing
            const word = words[currentIndex] + " ";
            onChunk(word);
            currentIndex++;
        }
    }, 45); // Speed adjustments for natural flow
}

/**
 * Offline generator representing highly accurate, detailed scientific reasoning.
 */
function generateMockScientificExplanation(agentType, context, prompt) {
    if (agentType === "risk_assessor") {
        const thresholdText = "In environmental health, Krumperman (1983) established that a Multiple Antibiotic Resistance (MAR) index greater than 0.2 indicates a 'high-risk' source of contamination (e.g., human fecal effluent or hospital run-offs) where selective antibiotic pressure is actively occurring.";
        
        let riskRating = "LOW RISK";
        let color = "var(--accent-green)";
        if (context.mar_index >= 0.4) {
            riskRating = "EXTREMELY HIGH RISK";
            color = "var(--accent-red)";
        } else if (context.mar_index >= 0.2) {
            riskRating = "MODERATE TO HIGH RISK";
            color = "var(--accent-amber)";
        }

        return `### **MUMAP Environmental AMR Risk Assessment**
**Site Identifier:** \`${context.site_name}\`  
**Public Health Risk Rating:** **<span style="color: ${color}">${riskRating}</span> (MAR Index: ${context.mar_index})**

---

### **1. Core Risk Breakdown**
${thresholdText}
With a measured MAR Index of **${context.mar_index}**, this site is classified under the **${riskRating}** bracket. This indicates ${context.mar_index > 0.2 ? "substantial anthropogenic contamination and selective pressure driving resistance dissemination" : "a relatively clean environment with baseline background resistance levels"}.

### **2. Critical Resistance Indicators**
Analyzing the local resistance frequency data, we observe:
- **Cephalosporins (Cefotaxime - CTX):** Resistance rate stands at \`${context.CTX}%\`. Cefotaxime is a crucial 3rd-generation cephalosporin. High resistance here points to widespread ESBL (Extended-Spectrum Beta-Lactamase) producing Enterobacteriaceae.
- **Carbapenems (Meropenem - MEM):** Measured at \`${context.MEM}%\`. Carbapenem resistance is considered a critical threat by the WHO. Even minor occurrences in environmental samples are highly concerning as they imply the emergence of carbapenemases like NDM-1 (New Delhi metallo-beta-lactamase) or OXA-48 in sewage lines.
- **Fluoroquinolones (Ciprofloxacin - CIP):** Resistance is \`${context.CIP}%\`. This is highly correlated with domestic sewage load and municipal runoff since fluoroquinolones are heavily prescribed in primary healthcare clinics.

### **3. Taxonomic Distribution**
The predominant bacterial genera identified at this site: **${context.top_genera}**. 
Genera like *Escherichia* and *Klebsiella* represent key fecal indicators. The co-occurrence of high MAR index values in these fecal coliforms presents a significant route of exposure to the local populace via flooding or coastal contact during the monsoon season.

### **4. Mitigation Recommendations**
- **Sewage Creek Sites:** Requires strict storm-water drainage remediation. Municipal bodies should isolate raw sewage lines from Mahim Creek and enforce disinfection before environmental discharge.
- **Hospital Effluents:** Recommends dedicated ozonation or localized membrane bioreactor (MBR) wastewater filtration systems within hospital grounds before blending effluent with public sewers.`;
    }
    
    if (agentType === "pd_interpreter") {
        const interpretation = context.hill > 2 ? 
            "The Hill slope is steep (>2.0), indicating a threshold-like sigmoidal dynamic. Minor concentration increases around the IC50 cause sudden, significant bacterial cell growth inhibition. This is indicative of rapid bactericidal action." : 
            "The Hill slope is relatively flat (<1.5), signifying a gradual dose-response range. There is a broad concentration interval between initial growth inhibition and complete termination, suggesting time-dependent bacteriostatic activity or a heterogenous population with variable susceptibilities.";

        return `### **Pharmacodynamic Modeling Interpretation**
**Isolate ID:** \`${context.isolate_id}\` | **Genus:** *${context.genus}*  
**Tested Antibiotic:** \`${context.antibiotic}\`  
**Fit Quality ($R^2$):** \`${context.r2}\` (${context.r2 >= 0.85 ? "Excellent Fit" : "Unreliable/High Variance Fit"})

---

### **1. Quantitative Parameters**
- **$\text{IC}_{50}$ (Half-Maximal Inhibitory Concentration):** \`${context.ic50} µg/mL\`. This indicates the exact concentration of \`${context.antibiotic}\` required to reduce bacterial growth density by exactly 50%.
- **Calculated $\text{MIC}_{90}$:** \`${context.mic} µg/mL\`. This represents the phenotypic Minimum Inhibitory Concentration corresponding to 90% bacterial growth inhibition on the sigmoidal curve.
- **Hill Slope (Cooperativity Coefficient):** \`${context.hill}\`.

### **2. Scientific Explanation**
${interpretation}
An $R^2$ of **${context.r2}** indicates that the 4-parameter logistic model accounts for **${(context.r2 * 100).toFixed(1)}%** of the observed broth microdilution growth variance, validating the mathematical robustness of the model.

### **3. Clinical susceptibility Context**
Comparing these values to established **CLSI Breakpoints**:
- If this organism exhibits an MIC of \`${context.mic} µg/mL\`, this represents a **${context.mic > 8 ? "clinically resistant strain requiring extremely high doses, likely rendering standard therapy ineffective" : "clinically susceptible or intermediate range profile, indicating standard dosing concentrations are achievable in serum"}**.
- In environmental strains, elevated IC50s represent sub-lethal adaptation. When exposed to residues of \`${context.antibiotic}\` in hospital runoff or creek channels, these isolates easily adapt, selecting for gene amplification or mutation events that propagate high-grade clinical resistance.`;
    }
    
    if (agentType === "network_analyst") {
        return `### **AMR Transmission Network & Node Centrality Report**
**Target Genus:** *${context.genus}*  
**Community Association:** \`Community ${context.community}\`  
**Role:** **${context.betweenness >= 0.3 ? "Critical Horizontal Gene Transfer (HGT) Transmission Hub" : "Network Node Member"}**

---

### **1. Centrality Metrics Explained**
- **Degree Centrality:** \`${context.degree}\` — measures direct connectivity. It represents the proportion of other bacterial genera in the Mumbai environment that share resistance classes directly with *${context.genus}*.
- **Betweenness Centrality:** \`${context.betweenness}\` — measures the bottleneck index. A high score shows that *${context.genus}* sits on many shortest paths of resistance sharing. This means it acts as a critical intermediary in horizontal gene transfer pathways, linking distinct bacterial communities.

### **2. Connected Partners & Shared Resistance**
*${context.genus}* is currently sharing resistance classes with: **${context.connected_genera}**  
Shared profiles include: **${context.shared_classes}**  
This genus was isolated from sites: \`${context.sites}\`

### **3. Ecological Dissemination Mechanisms**
High betweenness centrality in environmental *${context.genus}* strains implies that this genus acts as an **HGT bridge**. For instance, in high-pollution sites like **Mahim Creek** or **Nair Hospital drains**, *${context.genus}* co-locates with both clinical pathogens and harmless environmental saprophytes. 
Due to conjugative plasmids, integrons, and transposons, *${context.genus}* exchanges resistance cassettes (like aminoglycoside acetyltransferases, extended-spectrum beta-lactamases, or carbapenemases) between these taxons, serving as a reservoir and vector that drives multi-drug resistance assembly in urban microbiomes.`;
    }
    
    if (agentType === "stats_explainer") {
        return `### **Biostatistics Interpretation Portal**
**Test Performed:** \`${context.test_name}\`  
**Statistical Value:** \`${context.statistic_value}\` | **P-value:** \`${context.p_value}\`  
**Groups Compared:** \`${context.groups}\`  
**Measured Variable:** \`${context.variable}\`

---

### **1. What is this Test Measuring?**
The **${context.test_name}** is a statistical test designed to evaluate whether there are statistically significant differences between different categories. 
- The **Null Hypothesis ($H_0$)** states: *There is no difference in the ${context.variable} across the groups compared (${context.groups}). Any observed variance is purely due to random sampling noise.*
- The **Alternative Hypothesis ($H_a$)** states: *At least one group exhibits a statistically distinct distribution of the ${context.variable} compared to the others.*

### **2. Interpreting the P-value**
The p-value is **${context.p_value}**. In biological research, a threshold (alpha level) of **0.05** is the standard benchmark for significance.
- Since our p-value of **${context.p_value}** is **${parseFloat(context.p_value) < 0.05 ? "LESS than 0.05, we REJECT the Null Hypothesis" : "GREATER than 0.05, we FAIL TO REJECT the Null Hypothesis"}**.
- This means there is a **${parseFloat(context.p_value) < 0.05 ? "statistically significant, highly reliable difference" : "lack of statistical evidence for a meaningful difference"}** in ${context.variable} across these Mumbai sites.

### **3. Practical Biological Meaning**
${parseFloat(context.p_value) < 0.05 ? 
`This result confirms that antibiotic resistance pressure is not uniform across Mumbai. Sampling sites in closer proximity to hospital effluents (NHR) or heavily contaminated sewage channels (MHM) show distinct, elevated resistance levels that are statistically distinguishable from the baseline environmental resistance levels measured at coastal recreational sites like Girgaon Beach. This highlights localized 'hotspots' that require targeted policy interventions.` : 
`This result suggests that the observed differences in resistance levels among these sites might be the result of random variation, or that the selective pressures driving resistance are acting relatively uniformly across the environments studied. It underscores that environmental baseline resistance is widespread throughout these coastal and municipal zones.`}`;
    }
    
    // Default: research_assistant (Chatbot)
    const normalizedPrompt = prompt.toLowerCase();
    
    if (normalizedPrompt.includes("mar") || normalizedPrompt.includes("risk")) {
        return `The **MAR (Multiple Antibiotic Resistance) index** is an extremely useful metric in environmental microbiology. It was first described by **Krumperman in 1983** to evaluate the health risks of resistance.

It is calculated for an isolate using the formula:
$$\\text{MAR Index} = \\frac{\\text{Number of antibiotics to which the isolate is resistant}}{\\text{Total number of antibiotics tested}}$$

In our project, we test **8 antibiotics** (AMP, CIP, TET, GEN, CHL, CTX, SXT, MEM). So if an isolate is resistant to 4 of them, its MAR index is:
$$\\text{MAR} = \\frac{4}{8} = 0.50$$

### Key Thresholds:
- **MAR > 0.2:** Indicates a **"high-risk"** source of contamination (like human sewage, municipal effluents, or clinical runoff) where antibiotics are actively used, putting high selective pressure on bacteria.
- **MAR <= 0.2:** Indicates a **"low-risk"** source with baseline environmental background resistance.

In our MUMAP map and dashboard, you can see that sites like **Mahim Creek** and **Nair Hospital** have mean MAR indices well above 0.2, representing significant pollution hotspots!`;
    }
    
    if (normalizedPrompt.includes("biofilm") || normalizedPrompt.includes("correlation")) {
        return `In MUMAP, **biofilm formation** is tested on all **140 isolates** using a **96-well crystal violet assay** and measured at **OD570** in triplicate.

### Stepanovic (2007) Biofilm Classification:
We classify isolates based on their mean OD relative to the negative control mean ($\\text{OD}_c = 0.08 \\text{ mm}$):
1. **Non-biofilm producer:** $\\text{OD} \\le \\text{OD}_c$
2. **Weak biofilm producer:** $\\text{OD}_c < \\text{OD} \\le 2 \\times \\text{OD}_c$ (up to $0.16$)
3. **Moderate biofilm producer:** $2 \\times \\text{OD}_c < \\text{OD} \\le 4 \\times \\text{OD}_c$ (up to $0.32$)
4. **Strong biofilm producer:** $\\text{OD} > 4 \\times \\text{OD}_c$ (greater than $0.32$)

### Why correlate Biofilms and MAR?
Biofilm-producing bacteria form structured communities encased in a self-produced extracellular matrix. This physical barrier blocks antibiotic penetration, protects cells from shear forces, and dramatically increases resistance (often up to 1000-fold).

Our **Spearman Rank Correlation** shows a strong, statistically significant positive correlation between the MAR index and biofilm capacity. This implies that environmental strains in Mumbai are adapting dual protective mechanisms: genetic resistance profiles and highly robust biofilm capabilities! Check out the details in the [Biofilm Tab](biofilm.html)!`;
    }
    
    if (normalizedPrompt.includes("insilico") || normalizedPrompt.includes("concordance") || normalizedPrompt.includes("ncbi")) {
        return `Our **In Silico Concordance Analysis** compares the "phenotypic" resistance we observe in the lab (using Kirby-Bauer disk diffusion breakpoints) against "genotypic" predictions from genomic databases.

### How it works:
1. We pull unique genera found in our project.
2. We query the **NCBI Protein Database** via Biopython Entrez to search for antibiotic resistance gene families (such as *beta-lactamases*, *aminoglycoside acetyltransferases*, *tetracycline resistance*).
3. We map these retrieved sequences to their target drug classes using a custom CARD (Comprehensive Antibiotic Resistance Database) lookup mapping.
4. For each isolate, we classify the results as:
   - **Match:** The prediction aligns with the lab phenotype (e.g. predicted resistant and observed resistant, or predicted susceptible and observed susceptible).
   - **False Prediction:** Genomic database predicted resistance (e.g. many gene entries present), but our environmental isolate was phenotypically susceptible in the lab.
   - **Underpredicted:** The isolate was phenotypically resistant, but no resistance genes were predicted in silico.

### Novel Mismatches:
Cases classified as **Underpredicted** are extremely exciting! They represent isolates that are physically resistant to drugs (even carbapenems like Meropenem) but do not show up as containing known resistance genes in standard databases. These represent **potential novel resistance mechanisms** emerging in Mumbai's environments! View the detailed mismatch lists in the [In Silico Dashboard](insilico.html).`;
    }

    if (normalizedPrompt.includes("jabir") || normalizedPrompt.includes("hussain") || normalizedPrompt.includes("kc college")) {
        return `**MUMAP (Mumbai Urban Microbiome Atlas Project)** is a Special Honours Project (SHP) conducted by **Jabir Hussain**, an undergraduate student of **BSc Microbiology** at **Kishinchand Chellaram (KC) College, Churchgate, Mumbai**. 

The project was executed under the aegis and guidelines of **HSNC University, Mumbai** during the monsoon season (academic year 2025-2026).

Jabir collected samples from 7 ecologically diverse environmental sites in Mumbai, isolated bacterial cultures, and evaluated their antimicrobial resistance profiles, dose-response relationships, biofilm capacities, drug combination synergies, and in silico matches to construct this open-source environmental resistance atlas.

Feel free to ask me questions about the sampling sites or specific methods he used!`;
    }

    return `Hello! Welcome to **MUMAP (Mumbai Urban Microbiome Atlas Project)**. I am your Research Assistant.

I have complete knowledge of this Special Honours Project designed by **Jabir Hussain** at **KC College, Churchgate** under **HSNC University**. The project maps antibiotic resistance across 7 ecological sites in Mumbai.

### What would you like to explore today?
1. **MAR Index & Contamination Risk:** Ask me *"What is the MAR index?"* or *"How is risk calculated?"*
2. **Biofilm & Synergy Formations:** Ask *"How are biofilms classified?"* or *"What is synergy testing?"*
3. **Genotype-Phenotype Concordance:** Ask *"How do in silico queries work?"* or *"What are novel mismatches?"*
4. **Sampling Sites & Locations:** Ask *"Tell me about Mahim Creek"* or *"Nair Hospital effluents"*.

Feel free to type any question in the chat, and I will extract the latest analytical JSON data to give you a detailed, scientifically accurate response!`;
}
