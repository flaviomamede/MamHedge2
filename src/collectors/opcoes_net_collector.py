"""
Collector for fetching real-time (delayed) prices from opcoes.net.br.
"""
import requests
import re
from bs4 import BeautifulSoup
from typing import Optional

class OpcoesNetCollector:
    BASE_URL = "https://opcoes.net.br"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_price(self, ticker: str) -> Optional[float]:
        """
        Fetches the latest price for a given ticker (Option or Stock).
        Returns float or None if failed.
        """
        # Try generic URL first
        url1 = f"{self.BASE_URL}/{ticker}"
        price = self._fetch_price_from_url(url1, ticker)
        if price: return price
        
        # If failed and it looks like a stock (len <= 5), try /opcoes/bovespa/ URL
        if len(ticker) <= 5:
            url2 = f"{self.BASE_URL}/opcoes/bovespa/{ticker}"
            print(f"Retrying {ticker} at {url2}...")
            price = self._fetch_price_from_url(url2, ticker)
            if price: return price
            
        return None

    def _fetch_price_from_url(self, url: str, ticker: str) -> Optional[float]:
        print(f"Fetching {ticker} from {url}...")
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            tables = soup.find_all('table')
            
            # Strategy 1: Look for specific class 'cotacao-valor'
            price_span = soup.find('span', class_='cotacao-valor')
            if price_span:
                 text = price_span.get_text(strip=True)
                 clean = text.replace('.', '').replace(',', '.')
                 return float(clean)

            # Strategy 2: Look for 'Últ' in tables
            if tables:
                for table in tables:
                    rows = table.find_all('tr')
                    if len(rows) < 2: continue
                    
                    header_text = rows[0].get_text().lower() + (rows[1].get_text().lower() if len(rows) > 1 else "")
                    
                    if 'ult' in header_text or 'últ' in header_text:
                        target_row_idx = 2
                        if len(rows) == 2: target_row_idx = 1
                        
                        if len(rows) > target_row_idx:
                            cells = rows[target_row_idx].find_all('td')
                            if len(cells) >= 4:
                                for i in [3, 2, 4]: 
                                    try:
                                        txt = cells[i].get_text(strip=True)
                                        val = float(txt.replace('.', '').replace(',', '.'))
                                        if val > 0: return val
                                    except:
                                        continue
            
            # Strategy 3: Regex on full text
            full_text = soup.get_text()
            # 3a. Labelled Price
            match = re.search(r'(?:Fechamento|Cotação|Último|Preço)\s*:?\s*([\d\.,]+)', full_text, re.IGNORECASE)
            if match:
                try:
                    val_str = match.group(1).replace('.', '').replace(',', '.')
                    return float(val_str)
                except:
                    pass
            
            # 3b. Header Price (R$ 11,79)
            # Find R$ followed by digits, spaces allowed
            # Exclude large numbers that might be volume if possible, but price usually appears early
            # Look for R$ XX,XX pattern
            match_r = re.search(r'R\$\s*([\d\.,]+)', full_text, re.IGNORECASE)
            if match_r:
                try:
                    val_str = match_r.group(1).replace('.', '').replace(',', '.')
                    return float(val_str)
                except:
                    pass
                                    
            return None

        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None

    def get_stock_via_option(self, option_ticker: str, stock_ticker: str) -> Optional[float]:
        """
        Attempts to scrape stock price from an option page (e.g. scrape ITSA4 price from ITSAA128 page).
        This is a robust fallback if direct stock pages are blocked/layout-changed.
        """
        url = f"{self.BASE_URL}/{option_ticker}"
        print(f"Fetching Stock {stock_ticker} via Option {option_ticker} at {url}...")
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # The Option Page contains a main table with 3 sections in header:
            # 1. Option Quotes (colspan 7)
            # 2. Implied Volatility (colspan 5)
            # 3. Stock Quotes (colspan 5) -> "VALE3 - Cotação não ajustada"
            
            # We look for the table that contains the Stock Name in the header
            tables = soup.find_all('table')
            for table in tables:
                # Check headers
                if stock_ticker in table.get_text():
                    # Found candidate table
                    rows = table.find_all('tr')
                    
                    # We need to find the data row (usually inside tbody)
                    # But simpler: just look for the first row with enough numeric columns
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 17: # We need at least index 16
                             # Check if it looks like a data row (first cell date)
                             first_cell = cells[0].get_text(strip=True)
                             if '/' in first_cell: # Date format
                                 # We expect Stock Ult to be at Index 16
                                 # (Date:0, Opt:1-7, Vol:8-12, Stock: 13-17)
                                 # Stock Ult is 16
                                 
                                 # Verify header matches just to be safe? 
                                 # Actually, if we found the stock ticker in the table text, 
                                 # and the row has 18 columns (0-17), it's likely the right one.
                                 # Let's try to extract index 16.
                                 
                                 # Extra robustness: check if previous columns look like numbers
                                 try:
                                     val_str = cells[16].get_text(strip=True)
                                     val = float(val_str.replace('.', '').replace(',', '.'))
                                     
                                     # Also grab the Option price (Index 4) just for debug/sanity?
                                     # opt_val = float(cells[4].get_text(strip=True).replace('.', '').replace(',', '.'))
                                     # print(f"DEBUG: Found Stock {val} at idx 16. Option {opt_val} at idx 4.")
                                     
                                     return val
                                 except ValueError:
                                     continue
            
            return None
            
        except Exception as e:
            print(f"Error scraping stock via option {url}: {e}")
            return None
