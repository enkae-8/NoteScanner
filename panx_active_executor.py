#!/usr/bin/env python3
import json
import sqlite3
from pathlib import Path

def generate_live_orchestration():
    harvest_path = Path("/Users/asmameklati/CORE/mini-assistant-repo/HARVESTED_INTELLIGENCE.json")
    db_path = Path("/Users/asmameklati/ALPAP_DATA/panx_bi.db")
    
    if not harvest_path.exists():
        print("❌ HARVESTED_INTELLIGENCE.json is missing! Run the harvest first.")
        return

    with open(harvest_path, 'r', encoding='utf-8') as f:
        harvest_data = json.load(f)
    
    functions = harvest_data.get("discovered_functions", [])
    
    print("\n⚡ [PANX EXECUTION PROTOCOL] ⚡")
    print(f"Mapping {len(functions)} dynamic functional tracks directly to local execution hooks...\n")
    
    file_maps = {}
    for func in functions:
        file_maps.setdefault(func['file'], []).append(func['function_name'])
    
    print("📋 === GENERATED COMMAND HOOKS FOR YOUR FORGOTTEN FILES ===")
    count = 0
    for file_name, funcs in file_maps.items():
        if count >= 5: break
        print(f"\n📂 Module: {file_name}")
        print(f"   💡 Available Functions to trigger: {funcs}")
        print(f"   🚀 Run Command: python3 -c \"import sys; sys.path.append('/Users/asmameklati'); from {file_name.replace('.py', '')} import {funcs[0]}; {funcs[0]}()\"")
        count += 1
    print("==========================================================")
    
    if db_path.exists():
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE system_telemetry SET status = 'ORCHESTRATED' WHERE id = (SELECT MAX(id) FROM system_telemetry)")
        conn.commit()
        conn.close()
        print("\n📊 Database Telemetry State: Locked to 'ORCHESTRATED' inside panx_bi.db.")


def query_harvest(query: str, harvest_path: Path = None):
    """Query the HARVESTED_INTELLIGENCE.json using greeting_cli.search_harvest and return matches.

    Designed for PANX to ask a question and receive structured results.
    """
    if harvest_path is None:
        harvest_path = Path("/Users/asmameklati/CORE/mini-assistant-repo/HARVESTED_INTELLIGENCE.json")
    try:
        from greeting_cli import search_harvest
    except Exception as e:
        print("❌ greeting_cli.search_harvest not available:", e)
        return []
    matches = search_harvest(harvest_path, query)
    if not matches:
        print(f"No matches for query: {query}")
        return matches
    print(f"\n🗣️ PANX -> greeting_cli results for '{query}':")
    for m in matches[:20]:
        if m.get("function"):
            print(f" - {m['module']} -> {m['function']}")
        else:
            print(f" - {m['module']}")
    return matches


if __name__ == "__main__":
    generate_live_orchestration()
