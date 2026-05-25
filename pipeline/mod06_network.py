import os
import json
import pandas as pd
import numpy as np
import networkx as nx

def run_network_module():
    print("--- Running Module 06: Network Analysis ---")
    
    # Paths
    amr_path = "webapp/data/amr_results.json"
    insilico_path = "webapp/data/insilico.json"
    output_dir = "webapp/data"
    output_path = os.path.join(output_dir, "network.json")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Read files
    if not os.path.exists(amr_path):
        print(f"Error: {amr_path} not found. Cannot proceed.")
        return
        
    with open(amr_path, "r", encoding="utf-8") as f:
        amr_data = json.load(f)
        
    isolates = amr_data["isolates"]
    
    # Map antibiotic to class
    abx_classes = {
        "AMP": "Penicillin",
        "CIP": "Fluoroquinolone",
        "TET": "Tetracycline",
        "GEN": "Aminoglycoside",
        "CHL": "Phenicol",
        "CTX": "Cephalosporin",
        "SXT": "Sulfonamide",
        "MEM": "Carbapenem"
    }
    
    # Identify unique genera
    genera = list(set(iso["genus"] for iso in isolates))
    sites = list(set(iso["site"] for iso in isolates))
    
    # 1. Build NetworkX Graph
    G = nx.Graph()
    G.add_nodes_from(genera)
    
    # Find resistant classes per genus per site
    # site_genus_resistance[site][genus] = set of resistant classes
    site_genus_resistance = {}
    for site in sites:
        site_genus_resistance[site] = {}
        for genus in genera:
            site_genus_resistance[site][genus] = set()
            
    for iso in isolates:
        site = iso["site"]
        genus = iso["genus"]
        
        for abx, sir in iso["sir"].items():
            if sir == "R":
                drug_class = abx_classes[abx]
                site_genus_resistance[site][genus].add(drug_class)

    # Compute shared resistance classes between genus pairs at same site
    # global_shared_edges[(genusA, genusB)] = set of shared classes across all sites
    global_shared_edges = {}
    
    for site in sites:
        site_genera = [g for g in genera if len(site_genus_resistance[site][g]) > 0]
        for idx1, gA in enumerate(site_genera):
            for idx2, gB in enumerate(site_genera):
                if idx1 < idx2:
                    shared = site_genus_resistance[site][gA].intersection(site_genus_resistance[site][gB])
                    if len(shared) > 0:
                        pair = tuple(sorted([gA, gB]))
                        if pair not in global_shared_edges:
                            global_shared_edges[pair] = set()
                        global_shared_edges[pair].update(shared)

    # Add edges to NetworkX graph
    for (gA, gB), shared_classes in global_shared_edges.items():
        G.add_edge(gA, gB, weight=len(shared_classes), shared_classes=list(shared_classes))
        
    # Remove isolated nodes to avoid centrality calculation errors
    # Wait, the prompt says "Nodes = unique bacterial genera", so let's keep them in the JSON list, but for NetworkX calculations we'll run on the graph G.
    
    # Calculate node weights (total resistant drug classes across all isolates of this genus)
    genus_resistance_classes = {g: set() for g in genera}
    for iso in isolates:
        genus = iso["genus"]
        for abx, sir in iso["sir"].items():
            if sir == "R":
                genus_resistance_classes[genus].add(abx_classes[abx])
                
    node_weights = {g: len(genus_resistance_classes[g]) for g in genera}

    # 2. Network Centralities
    # Handle possible empty graph edge cases
    if len(G.edges()) > 0:
        deg_centrality = nx.degree_centrality(G)
        bet_centrality = nx.betweenness_centrality(G)
        try:
            eig_centrality = nx.eigenvector_centrality(G, max_iter=1000)
        except Exception:
            # Fallback if eigenvector centrality doesn't converge
            eig_centrality = {g: 0.0 for g in G.nodes()}
    else:
        deg_centrality = {g: 0.0 for g in G.nodes()}
        bet_centrality = {g: 0.0 for g in G.nodes()}
        eig_centrality = {g: 0.0 for g in G.nodes()}

    # 3. Community Detection (Louvain)
    partition = {}
    communities_dict = {}
    
    # Multi-tier Louvain Fallback
    try:
        # Tier 1: NetworkX's louvain_communities
        from networkx.algorithms import community
        comms_list = list(community.louvain_communities(G))
        for idx, comm in enumerate(comms_list):
            for node in comm:
                partition[node] = idx
    except Exception:
        try:
            # Tier 2: python-louvain library
            import community as community_louvain
            partition = community_louvain.best_partition(G)
        except Exception:
            try:
                # Tier 3: Greedy modularity
                from networkx.algorithms.community import greedy_modularity_communities
                comms = list(greedy_modularity_communities(G))
                for idx, comm in enumerate(comms):
                    for node in comm:
                        partition[node] = idx
            except Exception:
                # Tier 4: Connected components fallback
                try:
                    comms = list(nx.connected_components(G))
                    for idx, comm in enumerate(comms):
                        for node in comm:
                            partition[node] = idx
                except Exception:
                    # Final worst-case fallback
                    partition = {node: 0 for node in G.nodes()}
                    
    # Fill in partition for any missing nodes (e.g. isolated nodes)
    for g in genera:
        if g not in partition:
            partition[g] = 99  # Isolated community code

    # Map communities to lists of genera
    for node, comm_id in partition.items():
        if comm_id not in communities_dict:
            communities_dict[comm_id] = []
        communities_dict[comm_id].append(node)

    # 4. HGT Hubs: top 25% by betweenness centrality
    sorted_betweenness = sorted(bet_centrality.items(), key=lambda x: x[1], reverse=True)
    hgt_cutoff = max(1, int(len(sorted_betweenness) * 0.25))
    hgt_hubs_set = set(k for k, v in sorted_betweenness[:hgt_cutoff] if v > 0.0)
    
    # If no nodes have betweenness (e.g., star or line network with small sizes), define hubs based on highest degree
    if len(hgt_hubs_set) == 0:
        sorted_degree = sorted(deg_centrality.items(), key=lambda x: x[1], reverse=True)
        hgt_cutoff = max(1, int(len(sorted_degree) * 0.25))
        hgt_hubs_set = set(k for k, v in sorted_degree[:hgt_cutoff] if v > 0.0)

    # Compile JSON Output structures
    nodes_json = []
    for g in genera:
        nodes_json.append({
            "id": g,
            "weight": int(node_weights.get(g, 0)),
            "degree_centrality": round(float(deg_centrality.get(g, 0.0)), 4),
            "betweenness": round(float(bet_centrality.get(g, 0.0)), 4),
            "eigenvector": round(float(eig_centrality.get(g, 0.0)), 4),
            "community": int(partition.get(g, 0)),
            "is_hgt_hub": bool(g in hgt_hubs_set)
        })
        
    edges_json = []
    for (gA, gB), shared_classes in global_shared_edges.items():
        edges_json.append({
            "source": gA,
            "target": gB,
            "weight": int(len(shared_classes)),
            "shared_classes": list(shared_classes)
        })

    # Prepare Cytoscape.js structure
    cyto_nodes = []
    for node in nodes_json:
        cyto_nodes.append({
            "data": {
                "id": node["id"],
                "weight": node["weight"],
                "degree_centrality": node["degree_centrality"],
                "betweenness": node["betweenness"],
                "eigenvector": node["eigenvector"],
                "community": node["community"],
                "is_hgt_hub": node["is_hgt_hub"],
                "label": node["id"]
            }
        })
        
    cyto_edges = []
    for edge in edges_json:
        cyto_edges.append({
            "data": {
                "id": f"{edge['source']}_{edge['target']}",
                "source": edge["source"],
                "target": edge["target"],
                "weight": edge["weight"],
                "shared_classes": edge["shared_classes"]
            }
        })

    output_json = {
        "metadata": {
            "title": "MUMAP Genus Resistance Co-occurrence Network",
            "last_updated": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        },
        "nodes": nodes_json,
        "edges": edges_json,
        "communities": {str(k): v for k, v in communities_dict.items()},
        "hgt_hubs": list(hgt_hubs_set),
        "cytoscape": {
            "nodes": cyto_nodes,
            "edges": cyto_edges
        }
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2)
        
    print(f"Saved network results to {output_path}")
    print("Module 06 completed successfully.\n")

if __name__ == "__main__":
    run_network_module()
