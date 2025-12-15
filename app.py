import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
if src_path not in sys.path:
    sys.path.append(src_path)

from data_manager import DataManager

# Page Config
st.set_page_config(
    page_title="MamHedge 2.0",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    h1, h2, h3 {
        color: #00ff7f !important;
    }
    .stMetricValue {
        color: #00ff7f !important;
    }
    div[data-testid="stMetricValue"] > div {
        color: #00ff7f !important;
    }
    /* Card Styles */
    .op-card {
        background-color: #1a1c24;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #333;
        margin-top: 20px;
    }
    .op-header {
        display: flex;
        justify-content: space-between;
        border-bottom: 1px solid #333;
        padding-bottom: 10px;
        margin-bottom: 15px;
        font-weight: bold;
        font-size: 1.1em;
    }
    .op-row {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;
        padding: 8px;
        background-color: #262730;
        border-radius: 5px;
    }
    .op-footer {
        margin-top: 15px;
        padding-top: 10px;
        border-top: 1px solid #333;
        font-size: 0.9em;
        color: #aaa;
        display: flex;
        justify-content: space-between;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize DataManager
@st.cache_resource
def get_manager():
    return DataManager()

manager = get_manager()

def render_detail_card(op):
    """Renders a detailed card view for an operation."""
    st.markdown("### 🔎 Detalhes da Estrutura")
    
    if op.operacao_trava:
        trava = op.operacao_trava
        
        # HTML Layout mimicking the robot
        # HTML Layout mimicking the robot
        html = f"""
<div class="op-card">
<div class="op-header">
<span>Ação: {trava.acao}</span>
<span>Preço: R$ {trava.preco_acao:.2f}</span>
<span>Data: {trava.data_busca.strftime('%d/%m/%Y')}</span>
</div>
<div class="op-row">
<span style="color: #4CAF50;">C: {trava.codigo_comprada}</span>
<span>Strike: R$ {trava.strike_comprada:.2f}</span>
<span>Valor: R$ {trava.valor_comprada:.2f}</span>
</div>
<div class="op-row">
<span style="color: #F44336;">V: {trava.codigo_vendida}</span>
<span>Strike: R$ {trava.strike_vendida:.2f}</span>
<span>Valor: R$ {trava.valor_vendida:.2f}</span>
</div>
<div class="op-footer">
<span>Distância: {trava.distancia_ativo:.2f}%</span>
<span>Custo: R$ {trava.custo_total:.2f}</span>
<span style="color: #00ff7f;">Payoff: {trava.payoff:.2f}%</span>
</div>
</div>
"""
        st.markdown(html, unsafe_allow_html=True)

    elif op.operacao_terf:
        terf = op.operacao_terf
        html = f"""
<div class="op-card">
<div class="op-header">
<span>Ação: {terf.acao}</span>
<span>Preço: R$ {terf.preco_acao:.2f}</span>
<span>Data: {terf.data_busca.strftime('%d/%m/%Y')}</span>
</div>
<div class="op-row">
<span style="color: #F44336;">V Call: {terf.codigo_call}</span>
<span>Str: R$ {terf.strike_call:.2f}</span>
<span>Venc: {terf.vencimento_call.strftime('%d/%m/%Y')}</span>
<span>Val: R$ {terf.valor_call:.2f}</span>
</div>
<div class="op-row">
<span style="color: #4CAF50;">C Put: {terf.codigo_put}</span>
<span>Str: R$ {terf.strike_put:.2f}</span>
<span>Venc: {terf.vencimento_put.strftime('%d/%m/%Y')}</span>
<span>Val: R$ {terf.valor_put:.2f}</span>
</div>
<div class="op-footer">
<span>Coef: R$ {terf.coeficiente:.2f}</span>
<span>Rentabilidade: <span style="color: #F44336;">&#8595; {terf.rentabilidade_baixo}%</span> <span style="color: #2979FF;">&#94; {terf.rentabilidade_miolo}%</span> <span style="color: #4CAF50;">&#8593; {terf.rentabilidade_cima}%</span></span>
<span>Meses: {terf.meses} ({terf.cdi_periodo}%)</span>
<span style="color: gold;">{terf.rating}</span>
</div>
</div>
"""
        st.markdown(html, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("MamHedge 2.0 🚀")
    page = st.radio("Navegação", ["Oportunidades", "Dashboard"])
    
    st.markdown("---")
    st.header("📥 Ingestão de Dados")
    uploaded_file = st.file_uploader("Carregar Radar (MD/Txt)", type=['md', 'txt'])
    
    if uploaded_file is not None:
        stringio = uploaded_file.getvalue().decode("utf-8")
        if st.button("Processar Arquivo"):
            results = manager.ingest_text_data(stringio)
            st.success(f"Importado!\nTERFs: {results['novas_terfs']}\nTravas: {results['novas_travas']}")
            # Limpa cache para recarregar dados
            st.rerun()

    # Opção para carregar o radar.md padrão se existir
    if st.button("Carregar radar.md padrão"):
        try:
            with open("radar.md", "r") as f:
                content = f.read()
                results = manager.ingest_text_data(content)
                st.success(f"Importado!\nTERFs: {results['novas_terfs']}\nTravas: {results['novas_travas']}")
                st.rerun()
        except FileNotFoundError:
            st.error("Arquivo radar.md não encontrado na raiz.")

# Page 1: Oportunidades
if page == "Oportunidades":
    st.title("📋 Base de Oportunidades")
    
    # Reload data
    df = manager.get_all_operations()
    
    if df.empty:
        st.info("Nenhuma oportunidade registrada. Use o painel lateral para carregar dados.")
    else:
        # Filters Layout
        st.markdown("### 🔍 Filtros")
        c1, c2, c3, c4 = st.columns(4)
        
        with c1:
             filter_tipo = st.multiselect("Tipo de Estratégia", df['Tipo de Estratégia'].unique(), default=[])
        
        with c2:
            # Asset Filter with "All" option
            assets = sorted(df['Ativo'].unique())
            filter_ativo = st.multiselect("Ativo", assets, default=[])
        
        with c3:
            filter_status = st.multiselect("Status", df['Status'].unique(), default=[])
        
        with c4:
            filter_conta = st.multiselect("Conta", df['Conta'].unique(), default=[])
            
        # Apply filters
        df_filtered = df.copy()
        if filter_ativo:
            df_filtered = df_filtered[df_filtered['Ativo'].isin(filter_ativo)]
        if filter_status:
            df_filtered = df_filtered[df_filtered['Status'].isin(filter_status)]
        if filter_tipo:
            df_filtered = df_filtered[df_filtered['Tipo de Estratégia'].isin(filter_tipo)]
        if filter_conta:
             df_filtered = df_filtered[df_filtered['Conta'].isin(filter_conta)]
        
        # Display Table with Selection
        st.markdown(f"Total: **{len(df_filtered)}** operações")
        
        # Default Sort: Payoff Descending
        if not df_filtered.empty and "Payoff" in df_filtered.columns:
            df_filtered = df_filtered.sort_values(by="Payoff", ascending=False)
            
        # Configure Grid with selection
        event = st.dataframe(
            df_filtered,
            use_container_width=True,
            column_config={
                "Payoff": st.column_config.NumberColumn("Payoff", format="%.2f%%"),
                "Rent. Baixa": st.column_config.NumberColumn("Rent. Baixa", format="%.2f%%"),
                "Lucro Atual": st.column_config.TextColumn("Lucro Atual"),
                "Rating": st.column_config.TextColumn("Rating"),
            },
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row"
        )
        
        # Handle Selection
        selected_rows = event.selection.rows
        
        if selected_rows:
            # Get ID of select row
            selected_idx = selected_rows[0]
            # Must map back to filtered dataframe using iloc
            row_data = df_filtered.iloc[selected_idx]
            op_id = row_data["ID"]
            
            # Retrieve full object
            op_obj = manager.get_operation_details(op_id)
            
            if op_obj:
                # Render Detailed Card
                render_detail_card(op_obj)
                
                # Edit Section
                st.markdown("---")
                st.markdown("#### ⚙️ Gerenciar Operação")
                c_edit1, c_edit2, c_btn = st.columns([2, 2, 1])
                
                with c_edit1:
                    new_status = st.selectbox("Status", 
                                            ["sugerida", "acompanhada", "investida", "encerrada"],
                                            index=["sugerida", "acompanhada", "investida", "encerrada"].index(op_obj.status.value)
                                            )
                with c_edit2:
                    curr_acc_type = op_obj.conta_tipo.value if op_obj.conta_tipo else "-"
                    acc_idx = 0
                    if curr_acc_type == "real": acc_idx = 0
                    elif curr_acc_type == "simulada": acc_idx = 1
                    new_acc = st.selectbox("Conta", ["-", "real", "simulada"], 
                                         index=["-", "real", "simulada"].index(curr_acc_type if curr_acc_type != "-" else "-"))
                
                # --- Entry Price Editing (If Invested) ---
                new_entry_price = 0.0
                new_leg_details = {}
                
                # Pre-fill defaults
                if op_obj.custo_montagem:
                    new_entry_price = op_obj.custo_montagem
                else:
                    if op_obj.operacao_trava: new_entry_price = op_obj.operacao_trava.custo_total
                    elif op_obj.operacao_terf: new_entry_price = op_obj.operacao_terf.coeficiente
                
                # Identify Legs to Edit
                legs_to_edit = [] # List of tuples (label, default_val, key)
                if op_obj.operacao_trava:
                    legs_to_edit.append( (f"Longa ({op_obj.operacao_trava.codigo_comprada})", op_obj.operacao_trava.valor_comprada, op_obj.operacao_trava.codigo_comprada) )
                    legs_to_edit.append( (f"Curta ({op_obj.operacao_trava.codigo_vendida})", op_obj.operacao_trava.valor_vendida, op_obj.operacao_trava.codigo_vendida) )
                elif op_obj.operacao_terf:
                    legs_to_edit.append( (f"Ação ({op_obj.operacao_terf.acao})", op_obj.operacao_terf.preco_acao, op_obj.operacao_terf.acao) )
                    legs_to_edit.append( (f"Put Longa ({op_obj.operacao_terf.codigo_put})", op_obj.operacao_terf.valor_put, op_obj.operacao_terf.codigo_put) )
                    legs_to_edit.append( (f"Call Curta ({op_obj.operacao_terf.codigo_call})", op_obj.operacao_terf.valor_call, op_obj.operacao_terf.codigo_call) )

                # --- Reactivity Logic ---
                def update_total_cost(oid, strat_type):
                    """Callback to recalculate total cost based on leg inputs."""
                    try:
                        total = 0.0
                        if strat_type == "TRAVA":
                            # Long - Short
                            long_val = st.session_state.get(f"leg_{oid}_long", 0.0)
                            short_val = st.session_state.get(f"leg_{oid}_short", 0.0)
                            total = long_val - short_val
                        elif strat_type == "TERF":
                            # Stock + Put - Call
                            stock_val = st.session_state.get(f"leg_{oid}_stock", 0.0)
                            put_val = st.session_state.get(f"leg_{oid}_put", 0.0)
                            call_val = st.session_state.get(f"leg_{oid}_call", 0.0)
                            total = stock_val + put_val - call_val
                            
                        # Update the Total Input Key
                        st.session_state[f"total_{oid}"] = total
                    except Exception as e:
                        print(f"Error updating total: {e}")

                if new_status == "investida":
                    with st.expander("💰 Dados de Execução (Edição)", expanded=True):
                        st.caption("Edite o valor total OU os valores individuais (o total será recalculado se você editar as pernas).")
                        
                        col_total, col_qtd, col_legs = st.columns([1, 1, 2])
                        
                        # Define Inputs first to render them, but use key for state
                        
                        strategies_map = "TERF" if op_obj.operacao_terf else "TRAVA"
                        
                        with col_legs:
                            st.markdown("**Valores por Perna:**")
                            
                            # Render inputs based on strategy type to allows specific keys
                            if op_obj.operacao_trava:
                                l_key = f"leg_{op_id}_long"
                                s_key = f"leg_{op_id}_short"
                                
                                # Long
                                st.number_input(
                                    f"Longa ({op_obj.operacao_trava.codigo_comprada})",
                                    value=float(op_obj.detalhes_execucao.get(op_obj.operacao_trava.codigo_comprada, op_obj.operacao_trava.valor_comprada)),
                                    step=0.01, format="%.2f", key=l_key,
                                    on_change=update_total_cost, args=(op_id, "TRAVA")
                                )
                                # Short
                                st.number_input(
                                    f"Curta ({op_obj.operacao_trava.codigo_vendida})",
                                    value=float(op_obj.detalhes_execucao.get(op_obj.operacao_trava.codigo_vendida, op_obj.operacao_trava.valor_vendida)),
                                    step=0.01, format="%.2f", key=s_key,
                                    on_change=update_total_cost, args=(op_id, "TRAVA")
                                )
                                
                                # Capture for save
                                new_leg_details = {
                                    op_obj.operacao_trava.codigo_comprada: st.session_state.get(l_key),
                                    op_obj.operacao_trava.codigo_vendida: st.session_state.get(s_key)
                                }
                                
                            elif op_obj.operacao_terf:
                                st_key = f"leg_{op_id}_stock"
                                p_key = f"leg_{op_id}_put"
                                c_key = f"leg_{op_id}_call"
                                
                                # Stock
                                st.number_input(
                                    f"Ação ({op_obj.operacao_terf.acao})",
                                    value=float(op_obj.detalhes_execucao.get(op_obj.operacao_terf.acao, op_obj.operacao_terf.preco_acao)),
                                    step=0.01, format="%.2f", key=st_key,
                                    on_change=update_total_cost, args=(op_id, "TERF")
                                )
                                # Put
                                st.number_input(
                                    f"Put Longa ({op_obj.operacao_terf.codigo_put})",
                                    value=float(op_obj.detalhes_execucao.get(op_obj.operacao_terf.codigo_put, op_obj.operacao_terf.valor_put)),
                                    step=0.01, format="%.2f", key=p_key,
                                    on_change=update_total_cost, args=(op_id, "TERF")
                                )
                                # Call
                                st.number_input(
                                    f"Call Curta ({op_obj.operacao_terf.codigo_call})",
                                    value=float(op_obj.detalhes_execucao.get(op_obj.operacao_terf.codigo_call, op_obj.operacao_terf.valor_call)),
                                    step=0.01, format="%.2f", key=c_key,
                                    on_change=update_total_cost, args=(op_id, "TERF")
                                )
                                
                                # Capture for save
                                new_leg_details = {
                                    op_obj.operacao_terf.acao: st.session_state.get(st_key),
                                    op_obj.operacao_terf.codigo_put: st.session_state.get(p_key),
                                    op_obj.operacao_terf.codigo_call: st.session_state.get(c_key)
                                }

                        with col_total:
                            # Render Total Input (Controlled by state)
                            # Current value comes from session state if available (from callback), else from saved/calculated
                            val_key = f"total_{op_id}"
                            if val_key not in st.session_state:
                                st.session_state[val_key] = float(new_entry_price)
                                
                            new_entry_price = st.number_input(
                                "Custo Unitário (R$)", 
                                step=0.01, 
                                format="%.2f",
                                key=val_key
                            )
                            
                        with col_qtd:
                            new_qtd = st.number_input(
                                "Quantidade",
                                value=int(op_obj.quantidade) if op_obj.quantidade else 100,
                                step=100,
                                key=f"qtd_{op_id}"
                            )
                            st.caption(f"Total: R$ {new_entry_price * new_qtd:,.2f}")
                
                with c_btn:
                    # Spacing
                    st.write("")
                    st.write("")
                    if st.button("💾 Salvar Alterações"):
                        # Use SAFE update method
                        manager.update_operation_full(
                            op_id=op_id,
                            new_status=new_status,
                            account_type=new_acc if new_acc != "-" else None,
                            custo_montagem=new_entry_price if new_status == "investida" else None,
                            quantidade=new_qtd if new_status == "investida" else None,
                            detalhes_execucao=new_leg_details if new_status == "investida" else None
                        )
                            
                        st.balloons()
                        st.rerun()

                # --- Live Monitoring Section ---
                if op_obj.status.value in ["investida", "acompanhada"]:
                    st.markdown("---")
                    st.subheader("📡 Monitoramento em Tempo Real")
                    
                    c_mon1, c_mon2, c_mon3 = st.columns(3)
                    
                    with c_mon1:
                        current_p = op_obj.preco_atual if op_obj.preco_atual is not None else 0.0
                        st.metric("Preço Atual (Estimado)", f"R$ {current_p:.2f}")
                    
                    with c_mon2:
                         res_pct = op_obj.resultado_atual_pct if op_obj.resultado_atual_pct is not None else 0.0
                         st.metric("Lucro/Prej (%)", f"{res_pct:+.2f}%", delta=f"{res_pct:+.2f}%")
                         
                    with c_mon3:
                        st.write("")
                        if st.button("🔄 Atualizar Cotação"):
                            with st.spinner("Buscando dados no opcoes.net.br..."):
                                try:
                                    val, pct = manager.update_quote(op_id)
                                    st.success(f"Atualizado! R$ {val:.2f} ({pct:+.2f}%)")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Erro ao atualizar: {e}")


        # --- Trava Chart Section ---
        st.markdown("---")
        st.subheader("Análise de Travas: Payoff x Distância")
        
        # Filter for only Travas (where Distância is relevant/present)
        # We assume Travas have 'Trava' in their type string or Distância != 0
        df_chart = df_filtered[df_filtered['Tipo de Estratégia'].str.contains("Trava", case=False, na=False)].copy()
        
        if not df_chart.empty:
            import plotly.express as px
            
            fig = px.scatter(
                df_chart,
                x="Distância",
                y="Payoff",
                color="Ativo",
                hover_data=["Tipo de Estratégia", "Rating"],
                title="Payoff vs Distância do Ativo",
                labels={"Distância": "Distância do Ativo (%)", "Payoff": "Payoff (%)"}
            )
            
            # Improve visual style
            fig.update_layout(
                height=600,  # Increased height as requested
                xaxis_title="Distância do Ativo (%)",
                yaxis_title="Payoff Máximo (%)"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nenhuma trava selecionada para exibir o gráfico.")
            
        # --- TERF Chart Section (Radar/Spider) ---
        st.markdown("---")
        st.subheader("Perfil de Risco TERF: Triângulo de Rentabilidade")
        st.caption("Comparação das estruturas nos 3 cenários. Formas mais 'abertas' indicam maior retorno total, mas observe onde estão as pontas negativas.")
        
        # Filter for TERFs
        df_terf = df_filtered[df_filtered['Tipo de Estratégia'].str.contains("TERF", case=False, na=False)].copy()
        
        if not df_terf.empty:
            import plotly.express as px
            import pandas as pd
            
            # Prepare data for Radar Chart (Long Format)
            # We need columns: [ID, Ativo, Cenario, Rentabilidade]
            radar_data = []
            
            for index, row in df_terf.iterrows():
                # Queda
                radar_data.append({
                    "ID": row["ID"],
                    "Ativo": f"{row['Ativo']} ({row['ID'][:4]})", # Add ID suffix to distinguish same asset
                    "Cenario": "1. Queda (↓)",
                    "Rentabilidade": row["Rent. Baixa"]
                })
                # Miolo
                radar_data.append({
                    "ID": row["ID"],
                    "Ativo": f"{row['Ativo']} ({row['ID'][:4]})",
                    "Cenario": "2. Miolo (^)",
                    "Rentabilidade": row["Payoff"]
                })
                # Alta
                radar_data.append({
                    "ID": row["ID"],
                    "Ativo": f"{row['Ativo']} ({row['ID'][:4]})",
                    "Cenario": "3. Alta (↑)",
                    "Rentabilidade": row["Rent. Alta"]
                })
            
            df_radar = pd.DataFrame(radar_data)
            
            fig_radar = px.line_polar(
                df_radar,
                r="Rentabilidade",
                theta="Cenario",
                color="Ativo",
                line_close=True,
                markers=True,
                title="Perfil de Rentabilidade (Radar)"
            )
            
            fig_radar.update_traces(fill='toself')
            fig_radar.update_layout(
                height=700, # Increased diameter/size
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[df_radar["Rentabilidade"].min() - 1, df_radar["Rentabilidade"].max() + 1] 
                    )
                )
            )
            
            st.plotly_chart(fig_radar, use_container_width=True)
        else:
            st.info("Nenhuma TERF selecionada para exibir o Radar.")

# Page 2: Dashboard
elif page == "Dashboard":
    st.title("📊 Dashboard Patrimonial")
    
    # Reload data
    df = manager.get_all_operations()
    
    if df.empty:
        st.warning("Sem dados para exibir.")
    else:
        # Metrics Mockup (Real logic would calculate sum of allocations)
        # Assuming we can parse 'Alocação' if stored, currently we don't have allocation value in the list view explicitly
        # We will count operations for now as proxy
        
        total_ops = len(df)
        real_ops = len(df[df['Conta'] == 'real'])
        sim_ops = len(df[df['Conta'] == 'simulada'])
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Oportunidades", total_ops)
        col2.metric("Em Conta Real", real_ops)
        col3.metric("Em Conta Simulada", sim_ops)
        col4.metric("Patrimônio (Simulado)", "R$ 500.000")
        
        # Charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("Alocação por Tipo de Estrutura")
            # Count by Type
            fig_pie = px.pie(df, names='Tipo de Estratégia', title='Distribuição TERF vs Trava', hole=0.4,
                             color_discrete_sequence=['#00ff7f', '#00bfff'])
            fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col_chart2:
            st.subheader("Status das Operações")
            fig_bar = px.bar(df, x='Status', color='Status', title='Contagem por Status')
            fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
            st.plotly_chart(fig_bar, use_container_width=True)
            
        st.subheader("Evolução do Patrimônio (Simulação)")
        # Mock Data for evolution
        dates = pd.date_range(start="2024-01-01", periods=12, freq="M")
        equity = [500000 * (1.01)**i for i in range(12)] # +1% ao mes
        df_equity = pd.DataFrame({"Data": dates, "Patrimônio": equity})
        
        fig_line = px.line(df_equity, x="Data", y="Patrimônio", title="Crescimento Patrimonial (1% a.m.)", markers=True)
        fig_line.update_traces(line_color='#00ff7f')
        fig_line.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig_line, use_container_width=True)
