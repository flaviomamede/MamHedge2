import sqlite3
import json
import sys
import os

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
if src_path not in sys.path:
    sys.path.append(src_path)

conn = sqlite3.connect('mamhedge_operations.db')
cursor = conn.cursor()

cursor.execute("SELECT id, data_registro, operacao_terf_json, operacao_trava_json FROM operations")
rows = cursor.fetchall()

print(f"Total rows: {len(rows)}")
for row in rows:
    op_id = row[0]
    data_reg = row[1]
    terf_json = row[2]
    trava_json = row[3]
    
    print(f"ID: {op_id}")
    print(f"Data Registro (DB Column): {data_reg}")
    
    if terf_json:
        data = json.loads(terf_json)
        if data:
            print(f"TERF Data Busca (JSON): {data.get('data_busca')}")
    
    if trava_json:
        data = json.loads(trava_json)
        if data:
            print(f"Trava Data Busca (JSON): {data.get('data_busca')}")
    
    print("-" * 30)

conn.close()
