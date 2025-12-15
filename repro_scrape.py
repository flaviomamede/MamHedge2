import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

class OpcoesNetCollector:
    BASE_URL = "https://opcoes.net.br"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_option_data(self, codigo_opcao: str):
        url = f"{self.BASE_URL}/{codigo_opcao}"
        print(f"Fetching {url}...")
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            print("Page fetched. Analyzing tables...")
            
            tables = soup.find_all('table')
            if not tables:
                print("No tables found.")
                return None

            print(f"Found {len(tables)} tables.")
            
            # The legacy code assumed table[0] rows[1] cells[3] for 'Ult'
            # Let's print the headers if possible to verify
            first_table = tables[0]
            rows = first_table.find_all('tr')
            
            if len(rows) > 0:
                header_cells = rows[0].find_all(['th', 'td'])
                headers = [c.get_text(strip=True) for c in header_cells]
                print(f"Table 0 Headers: {headers}")

                if len(rows) > 1:
                    latest_row = rows[1]
                    cells = latest_row.find_all('td')
                    cell_texts = [c.get_text(strip=True) for c in cells]
                    print(f"Row 1 Data: {cell_texts}")

            if len(rows) > 2:
                data_row = rows[2]
                cells = data_row.find_all('td')
                cell_texts = [c.get_text(strip=True) for c in cells]
                print(f"Row 2 Data: {cell_texts}")
                
                if len(cells) >= 4:
                    ult_text = cells[3].get_text(strip=True)
                    print(f"Extracted 'Ult' from Row 2: {ult_text}")
                    return ult_text
            
            return None

        except Exception as e:
            print(f"Error: {e}")
            return None

if __name__ == "__main__":
    collector = OpcoesNetCollector()
    # Testing with a code likely to exist from the user's radar
    # WEGEA518 - Jan 2026 Strike 51.35
    price = collector.get_option_data("WEGEA518") 
    print(f"Final Result: {price}")
