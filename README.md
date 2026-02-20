Cyberintel
Graph-Based Money Muling Detection Engine

An enterprise-style financial crime intelligence system that detects hidden money muling networks using graph theory and behavioral analysis.

🧠 Overview

GraphSentinel transforms transaction CSV data into a directed graph and detects:

🔁 Circular fund routing (Cycles 3–5)

🌊 Smurfing (Fan-in / Fan-out within 72 hours)

🧵 Shell layering chains

💸 Amount layering patterns

⚡ Transaction velocity anomalies

📡 Risk propagation across network

It generates an interactive dashboard + exact JSON output for fraud investigation.

🏗 How It Works
CSV Upload
   ↓
Directed Graph (NetworkX)
   ↓
Pattern Detection Engine
   ↓
Centrality + Behavioral Analysis
   ↓
Risk Scoring (0–100)
   ↓
Explainable JSON Output
   ↓
Interactive D3.js Dashboard

📊 Key Features

✅ Directed transaction graph

✅ Role detection (Controller, Aggregator, Relay, etc.)

✅ Suspicion score (0–100)

✅ Confidence score

✅ Risk propagation engine

✅ False positive protection

✅ Enterprise dark-themed dashboard

✅ Downloadable JSON file

📥 Input Format

CSV must contain:

| transaction_id | sender_id | receiver_id | amount | timestamp |

Format: YYYY-MM-DD HH:MM:SS

📤 Output Format

Generates structured JSON:

suspicious_accounts

fraud_rings

summary

Accounts sorted by suspicion score (descending).

⚙️ Tech Stack

Backend

FastAPI

Pandas

NetworkX

Frontend

TailwindCSS

D3.js

Deployment

Render / Railway / Cloud Platform




🎯 Highlights

Handles up to 10K transactions

Graph centrality intelligence

Temporal fraud modeling

Enterprise UI design

Explainable risk scoring
