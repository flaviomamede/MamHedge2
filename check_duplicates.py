import sqlite3
import json
import sys
import os

conn = sqlite3.connect('mamhedge_operations.db')
cursor = conn.cursor()

cursor.execute("SELECT id, data_registro, operacao_terf_json FROM operations")
rows = cursor.fetchall()

print(f"Total rows: {len(rows)}")
wege_count = 0
for row in rows:
    op_id = row[0]
    data_reg = row[1]
    terf_json = row[2]
    
    if terf_json:
        data = json.loads(terf_json)
        if data and data.get('acao') == 'WEGE3':
            wege_count += 1
            print(f"WEGE3 Found | ID: {op_id} | Reg: {data_reg}")
            print(f"  > Rent: Baixo={data.get('rentabilidade_baixo')} | Miolo={data.get('rentabilidade_miolo')} | Cima={data.get('rentabilidade_cima')}")

print(f"\nTotal WEGE3 entries: {wege_count}")
conn.close()
