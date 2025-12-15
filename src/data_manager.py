import os
import sys
import sys
from typing import List, Optional
import datetime # Added for now()
import pandas as pd

# Update path to include src if running from root
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from parsers.everhedge_parser import EverHedgeParser, TERFOperation
from parsers.trava_parser import TravaParser, TravaOperation
from storage.models import RegisteredOperation, OperationStatus, AccountType
from storage.database import OperationDatabase
from collectors.opcoes_net_collector import OpcoesNetCollector

class DataManager:
    """
    Manages data flow between parsers and storage for the Web App.
    """
    def __init__(self, db_path: str = "mamhedge_operations.db"):
        self.db = OperationDatabase(db_path)
    
    def ingest_text_data(self, text: str) -> dict:
        """
        Parses text data containing TERFs and/or Travas and saves to DB.
        
        Returns:
            Dict summary of results (count of imported items).
        """
        results = {"novas_terfs": 0, "novas_travas": 0, "apenas_atualizadas": 0}
        
        # 1. Parse TERFs
        terf_parser = EverHedgeParser()
        terf_ops = terf_parser.parse_all_operations(text)
        
        # 2. Parse Travas
        trava_parser = TravaParser()
        trava_ops = trava_parser.parse_all_operations(text)
        
        # 3. Save to Database
        # Note: Since the parsers don't generate unique IDs based on content (hash),
        # we are creating NEW entries every time for now unless we implement deduplication.
        # For this prototype, we will just insert them.
        
        for op in terf_ops:
            # TODO: Check if already exists (deduplication logic)
            # For now, just create a new registered operation
            reg_op = RegisteredOperation.from_terf_operation(op)
            self.db.save_operation(reg_op)
            results["novas_terfs"] += 1
            
        for op in trava_ops:
            # Create new registered operation for Trava
            reg_op = RegisteredOperation.from_trava_operation(op)
            self.db.save_operation(reg_op)
            results["novas_travas"] += 1

        return results

    def get_all_operations(self) -> pd.DataFrame:
        """
        Retrieves all operations for display.
        """
        ops = self.db.list_operations()
        data = []
        for op in ops:
            # Determine data based on type
            # Determine data based on type
            payoff = 0.0
            if op.operacao_trava:
                payoff = op.operacao_trava.payoff
            elif op.operacao_terf:
                 payoff = op.operacao_terf.rentabilidade_miolo

            item = {
                "ID": op.id,
                "Ativo": op.operacao_terf.acao if op.operacao_terf else (op.operacao_trava.acao if op.operacao_trava else "N/A"),
                "Tipo de Estratégia": op.operacao_trava.tipo_trava if op.operacao_trava else (op.operacao_terf.tipo if op.operacao_terf.tipo != "U" else "TERF" if op.operacao_terf else "TERF"),
                "Rating": op.operacao_terf.rating if op.operacao_terf else "-",
                "Payoff": payoff,
                "Rent. Baixa": op.operacao_terf.rentabilidade_baixo if op.operacao_terf else 0.0,
                "Rent. Alta": op.operacao_terf.rentabilidade_cima if op.operacao_terf else 0.0,
                "Distância": op.operacao_trava.distancia_ativo if op.operacao_trava else 0.0,
                "Status": op.status.value,
                "Conta": op.conta_tipo.value if op.conta_tipo else "-",
                "Lucro Atual": f"{op.resultado_atual_pct}%" if op.resultado_atual_pct else "-",
                "Data Sugestão": (op.operacao_terf.data_busca if op.operacao_terf else op.operacao_trava.data_busca).strftime("%d/%m/%Y")
            }
            
            # Reorder dict for dataframe column order preference
            # Python 3.7+ preserves insertion order.
            ordered_item = {
                "Tipo de Estratégia": item["Tipo de Estratégia"],
                "Ativo": item["Ativo"],
                "ID": item["ID"], # Keeping ID accessible but maybe can hide later
                "Rating": item["Rating"],
                "Payoff": item["Payoff"],
                "Rent. Baixa": item["Rent. Baixa"],
                "Rent. Alta": item["Rent. Alta"],
                "Distância": item["Distância"],
                "Status": item["Status"],
                "Conta": item["Conta"],
                "Lucro Atual": item["Lucro Atual"],
                "Data Sugestão": item["Data Sugestão"]
            }
            data.append(ordered_item)
        return pd.DataFrame(data)

    def get_operation_details(self, op_id: str):
        """Pass-through to get full operation object by ID"""
        return self.db.get_operation(op_id)

    def update_operation_full(
        self, 
        op_id: str, 
        new_status: str, 
        account_type: str = None, 
        custo_montagem: float = None,
        quantidade: int = None,
        detalhes_execucao: dict = None
    ):
        """
        Updates full operation details safely (Status, Account, Costs, Legs).
        """
        op = self.db.get_operation(op_id)
        if not op:
            return
            
        # Update Status & Account
        op.status = OperationStatus(new_status)
        if account_type:
            op.conta_tipo = AccountType(account_type)
            
        # Update Costs
        if custo_montagem is not None:
            op.custo_montagem = custo_montagem
            
        # Update Quantity
        if quantidade is not None:
            op.quantidade = quantidade
            
        # Update Leg Details
        if detalhes_execucao is not None:
             op.detalhes_execucao = detalhes_execucao
             
        op.data_atualizacao = datetime.datetime.now()
        self.db.save_operation(op)


    def update_quote(self, op_id: str):
        """
        Updates the current market price of the operation by scraping individual legs.
        Returns: Tuple (New Price, P&L Pct)
        """
        op = self.db.get_operation(op_id)
        if not op:
            return None
            
        collector = OpcoesNetCollector()
        current_value = 0.0
        
        # 1. Trava Logic (Long - Short)
        if op.operacao_trava:
            p_long = collector.get_price(op.operacao_trava.codigo_comprada)
            p_short = collector.get_price(op.operacao_trava.codigo_vendida)
            
            if p_long is not None and p_short is not None:
                current_value = p_long - p_short
            else:
                 # One of them failed
                 raise ValueError("Não foi possível coletar preço de uma das opções da TRAVA.")
                
        # 2. TERF Logic (Stock + Put - Call)
        elif op.operacao_terf:
            # Need Stock Price
            p_stock = collector.get_price(op.operacao_terf.acao)
            p_call = collector.get_price(op.operacao_terf.codigo_call)
            p_put = collector.get_price(op.operacao_terf.codigo_put)
            
            # RETRY STOCK VIA OPTION PAGE (Fallback)
            if p_stock is None:
                # Use one of the options to find stock price
                retry_ticker = op.operacao_terf.codigo_call or op.operacao_terf.codigo_put
                if retry_ticker:
                    p_stock_retry = collector.get_stock_via_option(retry_ticker, op.operacao_terf.acao)
                    if p_stock_retry:
                        p_stock = p_stock_retry

            if p_stock is not None and p_call is not None and p_put is not None:
                current_value = p_stock + p_put - p_call
            else:
                missing = []
                if p_stock is None: missing.append(op.operacao_terf.acao)
                if p_call is None: missing.append(op.operacao_terf.codigo_call)
                if p_put is None: missing.append(op.operacao_terf.codigo_put)
                raise ValueError(f"Falha ao coletar: {', '.join(missing)}")
                
        # Update Operation
        op.preco_atual = current_value
        
        # Calculate P&L if possible
        if op.custo_montagem and op.custo_montagem != 0:
            # If Debit: Profit = (Current - Cost) / Cost
            op.resultado_atual_pct = ((current_value - op.custo_montagem) / op.custo_montagem) * 100
        else:
             # Try to use 'custo_total' from Trava data if not set manually
             estimated_cost = 0.0
             if op.operacao_trava: estimated_cost = op.operacao_trava.custo_total
             elif op.operacao_terf: estimated_cost = op.operacao_terf.coeficiente
             
             if estimated_cost and estimated_cost != 0:
                  op.resultado_atual_pct = ((current_value - estimated_cost) / estimated_cost) * 100
        
        # Update History
        history_point = {
            "data": datetime.datetime.now().isoformat(),
            "preco": current_value,
            "pct": op.resultado_atual_pct if op.resultado_atual_pct is not None else 0.0,
        }
        # Ensure list exists
        if op.historico_precos is None:
            op.historico_precos = []
        op.historico_precos.append(history_point)
        
        op.data_atualizacao = datetime.datetime.now()
        self.db.save_operation(op)
        
        return current_value, op.resultado_atual_pct

