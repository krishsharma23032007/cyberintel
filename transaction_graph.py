import pandas as pd
import networkx as nx
from flask import Flask, jsonify, send_from_directory, request, redirect, url_for
import os
import json
from datetime import datetime
import werkzeug

app = Flask(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'transactions.csv')
HTML_FILE = 'cyber_intel_dashboard.html'
LOGIN_FILE = 'login.html'
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def analyze_intelligence():
    # 1. Load Data
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        return {"error": f"Failed to read CSV: {str(e)}"}

    # Flexible Column Mapping
    col_map = {
        'sender_id': ['sender_id', 'source', 'from_account', 'origin', 'sender'],
        'receiver_id': ['receiver_id', 'target', 'to_account', 'destination', 'receiver'],
        'amount': ['amount', 'value', 'transaction_amount', 'amt'],
        'timestamp': ['timestamp', 'date', 'time', 'txn_time']
    }

    final_map = {}
    for standard_col, synonyms in col_map.items():
        found = False
        for syn in synonyms:
            if syn in df.columns:
                final_map[syn] = standard_col
                found = True
                break
            # Case-insensitive check
            for actual_col in df.columns:
                if syn.lower() == str(actual_col).lower():
                    final_map[actual_col] = standard_col
                    found = True
                    break
            if found: break
        
        if not found and standard_col != 'timestamp': # Timestamp can be optional/generated
             return {"error": f"Missing required column: {standard_col}. Found: {list(df.columns)}"}

    df = df.rename(columns=final_map)
    
    # Ensure standard columns exist
    required = ['sender_id', 'receiver_id', 'amount']
    if not all(c in df.columns for c in required):
        return {"error": f"Missing required columns after mapping. Need sender_id, receiver_id, amount."}

    if 'timestamp' not in df.columns:
        df['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Create directed graph
    G = nx.from_pandas_edgelist(df, 'sender_id', 'receiver_id', ['amount', 'timestamp'], create_using=nx.DiGraph())
    
    # 2. Pattern Detection
    cycles = list(nx.simple_cycles(G))
    cycle_nodes = set()
    for cycle in cycles:
        for node in cycle:
            cycle_nodes.add(node)
            
    # Structuring/Fan-in Detection (Many small amounts to one target)
    structuring_nodes = set()
    for node in G.nodes():
        in_edges = G.in_edges(node, data=True)
        if len(in_edges) >= 5: # Threshold for high-volume intake
            structuring_nodes.add(node)
            
    # 3. Metric Calculation
    
    # Centrality (using degree centrality for importance)
    centrality = nx.degree_centrality(G)
    
    # Suspicion Score Logic
    nodes_data = []
    for node in G.nodes():
        score = 20 # Baseline
        patterns = []
        explanation = "Normal transactional activity."
        
        if node in cycle_nodes:
            score += 40
            patterns.append("Circular Transfer")
            explanation = "Involved in a closed fund loop."
            
        if node in structuring_nodes:
            score += 35
            patterns.append("Structuring")
            explanation = "High-velocity intake from multiple sources."
            
        # Add boost for centrality
        score += int(centrality[node] * 50)
        score = min(score, 99)
        
        confidence = 70 + (20 if len(patterns) > 0 else 0)
        
        nodes_data.append({
            "id": node,
            "role": "Mule" if score > 75 else ("Merchant" if centrality[node] > 0.3 else "Individual"),
            "score": score,
            "confidence": confidence,
            "patterns": patterns,
            "centrality_score": centrality[node],
            "explanation": explanation
        })
        
    links_data = []
    for u, v, data in G.edges(data=True):
        links_data.append({
            "source": u,
            "target": v,
            "amount": data['amount'],
            "timestamp": int(pd.to_datetime(data['timestamp']).timestamp() * 1000)
        })
        
    return {
        "nodes": nodes_data,
        "links": links_data,
        "rings": [
            {
                "id": f"RING-{i}",
                "pattern": "Circular Transfer" if i % 2 == 0 else "Structuring",
                "memberCount": len(c),
                "score": 85 + i,
                "members": c
            } for i, c in enumerate(cycles)
        ]
    }

@app.route('/analyze')
def analyze():
    try:
        data = analyze_intelligence()
        if isinstance(data, dict) and "error" in data:
            return jsonify(data), 400
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file and file.filename.endswith('.csv'):
        filename = "transactions.csv" # Overwrite current transactions for transparency
        filepath = os.path.join(BASE_DIR, filename)
        file.save(filepath)
        return jsonify({"success": True, "message": "Intelligence imported successfully"})
    return jsonify({"error": "Invalid file type. Please upload a CSV."}), 400

@app.route('/')
def index():
    return send_from_directory(BASE_DIR, LOGIN_FILE)

@app.route('/dashboard')
def dashboard():
    return send_from_directory(BASE_DIR, HTML_FILE)

if __name__ == '__main__':
    print(f"Starting Intelligent Backend at http://127.0.0.1:5000")
    app.run(debug=True, port=5005)
