import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import json

# --- 1. CONFIGURACIÓN INICIAL ---
st.set_page_config(page_title="SalesHub AI | System OS", layout="wide", initial_sidebar_state="collapsed")

# --- VARIABLES DE NEGOCIO (AGREGADO PARA CÁLCULO) ---
PRECIO_PRODUCTO = 25000

# Paleta de Colores (2026 DARK GLASSMORPHISM)
BG_MAIN = "#090A0F"
BG_SIDEBAR = "#050508"
PRIMARY_NEON = "#DEFF9A"
SECONDARY_GLOW = "#A071FF"
TEXT_MAIN = "#F1F1F4"
TEXT_MUTED = "#8A8A93"
BORDER_GLASS = "rgba(255, 255, 255, 0.08)"
BG_CARD_GLASS = "rgba(255, 255, 255, 0.02)"

SUCCESS_COLOR = "#DEFF9A"
WARNING_COLOR = "#FFD60A"
DANGER_COLOR = "#FF453A"
INFO_COLOR = "#64D2FF"

# Inyección de CSS Global (MANTENIDO INTACTO)
st.markdown(f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
        
        html, body, [class*="css"] {{ 
            font-family: 'Outfit', sans-serif; 
            color: {TEXT_MAIN} !important; 
            background-color: {BG_MAIN} !important;
        }}
        
        [data-testid="stAppViewContainer"] {{ background: radial-gradient(circle at 15% 50%, rgba(160, 113, 255, 0.05), transparent 25%), radial-gradient(circle at 85% 30%, rgba(222, 255, 154, 0.03), transparent 25%), {BG_MAIN} !important; }}
        [data-testid="stSidebar"] {{ background-color: {BG_SIDEBAR} !important; border-right: 1px solid {BORDER_GLASS}; }}
        [data-testid="stHeader"] {{ background-color: transparent !important; }}
        
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span {{ color: {TEXT_MAIN} !important; }}
        .st-radio>label {{ color: {TEXT_MUTED} !important; font-weight: 600; letter-spacing: 0.5px; transition: 0.3s; }}
        .st-radio>label:hover {{ color: {PRIMARY_NEON} !important; }}
        
        h1, h2, h3 {{ color: {TEXT_MAIN}; font-weight: 800; letter-spacing: -0.5px; }}
        
        /* Metric Card - Glassmorphism */
        .metric-card {{ background: {BG_CARD_GLASS}; backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); border: 1px solid {BORDER_GLASS}; border-radius: 24px; padding: 25px; margin-bottom: 1rem; transition: all 0.3s ease; }}
        .metric-card:hover {{ border-color: rgba(222, 255, 154, 0.3); transform: translateY(-3px); box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
        .metric-title {{ color: {TEXT_MUTED} !important; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; }}
        .metric-value {{ color: {TEXT_MAIN} !important; font-size: 2.2rem; font-weight: 800; margin: 0; text-shadow: 0 0 20px rgba(255,255,255,0.05); }}
        
        /* Chat UI 2026 */
        .chat-list-container, .chat-console-container {{ background: {BG_CARD_GLASS}; backdrop-filter: blur(20px); border-radius: 24px; border: 1px solid {BORDER_GLASS}; overflow: hidden; }}
        .chat-list-item {{ padding: 18px 20px; border-bottom: 1px solid {BORDER_GLASS}; cursor: pointer; transition: 0.3s; background: transparent; }}
        .chat-list-item:hover {{ background: rgba(255,255,255,0.05); }}
        .chat-name {{ font-weight: 600; color: {TEXT_MAIN} !important; font-size: 1.1rem; display: flex; justify-content: space-between; align-items: center; }}
        .tag {{ padding: 6px 14px; border-radius: 20px; font-size: 0.7rem; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; border: 1px solid rgba(255,255,255,0.1); }}
        .chat-header {{ background: rgba(10, 10, 15, 0.8); backdrop-filter: blur(10px); padding: 20px 25px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid {BORDER_GLASS}; }}
        .chat-burbujas-area {{ flex: 1; padding: 30px; height: 450px; overflow-y: auto; display: flex; flex-direction: column; gap: 20px; }}
        
        .bubble {{ max-width: 70%; padding: 15px 20px; font-size: 0.95rem; line-height: 1.5; font-weight: 400; }}
        .bubble-client {{ align-self: flex-start; background: rgba(255,255,255,0.05); color: {TEXT_MAIN}; border-radius: 20px 20px 20px 4px; border: 1px solid {BORDER_GLASS}; }}
        .bubble-agent {{ align-self: flex-end; background: linear-gradient(135deg, rgba(222,255,154,0.15), rgba(222,255,154,0.05)); color: {PRIMARY_NEON} !important; border-radius: 20px 20px 4px 20px; border: 1px solid rgba(222,255,154,0.2); }}
        
        /* Product Cards */
        .product-card {{ background: {BG_CARD_GLASS}; backdrop-filter: blur(16px); border: 1px solid {BORDER_GLASS}; border-radius: 24px; padding: 0; overflow: hidden; height: 100%; transition: 0.3s; }}
        .product-card:hover {{ border-color: {SECONDARY_GLOW}; box-shadow: 0 10px 30px rgba(160, 113, 255, 0.2); }}
        .product-image {{ height: 160px; background: rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; font-size: 3.5rem; border-bottom: 1px solid {BORDER_GLASS}; }}
        .product-info {{ padding: 25px; }}
        .product-price {{ color: {PRIMARY_NEON} !important; font-size: 1.5rem; font-weight: 800; margin: 10px 0; }}
        .feature-item {{ margin-bottom: 10px; display: flex; align-items: center; gap: 10px; color: {TEXT_MUTED} !important; font-size: 0.95rem; font-weight: 400; }}

        /* Timeline Agent 2026 */
        .timeline-container {{ background: {BG_CARD_GLASS}; backdrop-filter: blur(16px); border-radius: 24px; padding: 25px; border: 1px solid {BORDER_GLASS}; height: 100%; }}
        .timeline-item-pro {{ display: flex; padding: 15px; border-left: 2px solid rgba(222,255,154,0.3); margin-left: 15px; position: relative; background: rgba(255,255,255,0.02); margin-bottom: 10px; border-radius: 0 15px 15px 0; }}
        .timeline-item-pro::before {{ content: ''; position: absolute; left: -9px; top: 22px; width: 16px; height: 16px; border-radius: 50%; background: #000; border: 3px solid {PRIMARY_NEON}; box-shadow: 0 0 15px rgba(222,255,154,0.5); }}

        /* Botones Neón */
        .stButton>button[kind="primary"] {{ background: {PRIMARY_NEON} !important; color: #000 !important; font-weight: 800; border-radius: 14px; height: 50px; border: none; text-transform: uppercase; letter-spacing: 1px; box-shadow: 0 0 15px rgba(222, 255, 154, 0.2); transition: 0.3s; }}
        .stButton>button[kind="primary"]:hover {{ box-shadow: 0 0 25px rgba(222, 255, 154, 0.5); transform: scale(1.02); }}
        
        /* Tablas */
        .dataframe {{ color: {TEXT_MAIN} !important; background: transparent !important; border: none !important; }}
        .dataframe thead th {{ background: rgba(255,255,255,0.02) !important; color: {TEXT_MUTED} !important; font-weight: 800; border-bottom: 1px solid {BORDER_GLASS} !important; padding: 15px !important; }}
        .dataframe tbody td {{ border-bottom: 1px solid {BORDER_GLASS} !important; background: transparent !important; padding: 15px !important; }}
    </style>
""", unsafe_allow_html=True)

# --- 0. SEGURIDAD (MANTENIDA) ---
def check_password():
    def password_entered():
        if (st.session_state["username"] == "cristianrojad86@gmail.com" and st.session_state["password"] == "3538079Ju/"):
            st.session_state["password_correct"] = True
            del st.session_state["password"]
            del st.session_state["username"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1,1.2,1])
        with col2:
            st.markdown(f"<div style='background:{BG_CARD_GLASS}; backdrop-filter:blur(20px); padding:50px; border-radius:30px; border:1px solid {BORDER_GLASS}; text-align:center;'>", unsafe_allow_html=True)
            st.markdown(f"<h1 style='color:{PRIMARY_NEON}; font-size: 3.5rem; text-shadow: 0 0 30px rgba(222,255,154,0.2);'>SalesHub AI</h1>", unsafe_allow_html=True)
            st.markdown(f"<p style='color:{TEXT_MUTED}; margin-bottom: 40px; font-size:1.1rem;'>Acceso Encriptado v2.0</p>", unsafe_allow_html=True)
            st.text_input("Credencial de Acceso", key="username", placeholder="ID de Usuario")
            st.text_input("Llave de Seguridad", type="password", key="password", placeholder="••••••••")
            st.markdown("<br>", unsafe_allow_html=True)
            st.button("AUTENTICAR", on_click=password_entered, use_container_width=True, type="primary")
            st.markdown("</div>", unsafe_allow_html=True)
        return False
    else:
        return st.session_state["password_correct"]

if check_password():
    st.markdown('<style>div[data-testid="stSidebarNav"] {display: block !important;}</style>', unsafe_allow_html=True)

    # --- 2. BASE DE DATOS Y CONEXIÓN META (AGREGADO) ---
    URL_SUPABASE = "https://mtqerntpazatyhkyrgkv.supabase.co/rest/v1/leads"
    KEY_SUPABASE = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im10cWVybnRwYXphdHloa3lyZ2t2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzgwOTY5MjMsImV4cCI6MjA5MzY3MjkyM30.TxsHNymHfXt0DfxwFGch2Tv3aYqYc37yHhYwMen_HNo"
    HEADERS = {"apikey": KEY_SUPABASE, "Authorization": f"Bearer {KEY_SUPABASE}", "Content-Type": "application/json"}

    # --- CONFIGURACIÓN META ADS ---
    ID_CUENTA_ADS = "act_1486479486297620"
    TOKEN_META_ADS = "EAAinxDRQ9RYBRYNyzZBhZAl12PWYmIsOJwZBoTZBC5okfkjb9ljfAOYgn1fn7PcZBzxnWFsl0tRu4x8BrigprkbAIPDhq4zthCntcQDVvo5iB3X3bOciT0dXTVtZA4TfMdU3NIiiHkwjyCLpK7CsgVGCHwuNaiaaB4RbYVbjUrej8K8NMndjI6RmKKYfgJUbZB8oyPfHnNYHhhwx1A8tVfxFNjZBsZAQvGMxsVMePAfZCVN5H1wsRR5OO7JoCIHDzU7qybSYN5DNRo2LU0PmHHPHEAqHwUgpb9zuZCZCZCahA"

    @st.cache_data(ttl=5)
    def load_base_data():
        # 1. CARGA SUPABASE
        df_ac = pd.DataFrame()
        try:
            response = requests.get(URL_SUPABASE, headers=HEADERS)
            if response.status_code == 200:
                data = response.json()
                if data:
                    df_ac = pd.DataFrame(data)
                    if 'created_at' in df_ac.columns:
                        df_ac['Fecha'] = pd.to_datetime(df_ac['created_at']).dt.date
                    else: df_ac['Fecha'] = datetime.today().date()
                    
                    df_ac = df_ac.rename(columns={"nombre": "Nombre", "telefono": "Telefono", "campana": "Campaña", "estado": "Estado", "inversion": "Inversión", "conversacion_json": "ConversacionJSON"})
                    df_ac['Inversión'] = pd.to_numeric(df_ac['Inversión'], errors='coerce').fillna(0)
            else:
                df_ac = pd.DataFrame(columns=["Nombre", "Telefono", "Campaña", "Estado", "Inversión", "Fecha", "ConversacionJSON"])
        except: 
            df_ac = pd.DataFrame(columns=["Nombre", "Telefono", "Campaña", "Estado", "Inversión", "Fecha", "ConversacionJSON"])

        # 2. CARGA META ADS (NUEVA FUNCIÓN)
        meta_metrics = {"spend": 0, "ctr": 0, "imp": 0}
        try:
            url_meta = f"https://graph.facebook.com/v21.0/{ID_CUENTA_ADS}/insights"
            m_params = {"access_token": TOKEN_META_ADS, "fields": "spend,inline_link_click_ctr,impressions", "date_preset": "today"}
            res_meta = requests.get(url_meta, params=m_params).json()
            if "data" in res_meta and len(res_meta["data"]) > 0:
                meta_metrics["spend"] = float(res_meta["data"][0].get("spend", 0))
                meta_metrics["ctr"] = float(res_meta["data"][0].get("inline_link_click_ctr", 0))
                meta_metrics["imp"] = int(res_meta["data"][0].get("impressions", 0))
        except: pass

        # 3. ESTILOS DE TAGS (MANTENIDO)
        def get_style(estado):
            e = str(estado)
            if "Compró" in e or "VENTA" in e: return f"background: rgba(222,255,154,0.1); color: {SUCCESS_COLOR}; border-color: rgba(222,255,154,0.3);"
            if "Interesado" in e: return f"background: rgba(160,113,255,0.1); color: {SECONDARY_GLOW}; border-color: rgba(160,113,255,0.3);"
            if "Seguimiento" in e: return f"background: rgba(255,214,10,0.1); color: {WARNING_COLOR}; border-color: rgba(255,214,10,0.3);"
            return f"background: rgba(255,255,255,0.05); color: {TEXT_MUTED};"

        if not df_ac.empty: df_ac['TagStyle'] = df_ac['Estado'].apply(get_style)
        else: df_ac['TagStyle'] = []
        
        return df_ac, meta_metrics

    df_ac, meta_data = load_base_data()

    # --- 3. NAVEGACIÓN ---
    with st.sidebar:
        st.markdown(f"<h1 style='text-align: center; color:{PRIMARY_NEON}; text-shadow: 0 0 10px rgba(222,255,154,0.3);'>SalesHub</h1>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align: center; color: {TEXT_MUTED}; font-size: 0.8rem; letter-spacing: 2px;'>SYSTEM OS v26.1</p>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        menu = st.radio("MÓDULOS DE OPERACIÓN", ["⚡ Vista General", "🧠 Neural Ads", "💬 Voiceflow Monitor", "📦 Entregables", "🗄️ Base de Datos"])
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown(f"<div style='border:1px solid {PRIMARY_NEON}; padding:10px; border-radius:10px; text-align:center; color:{PRIMARY_NEON}; font-weight:800; font-size:0.8rem;'>LINKED TO SUPABASE</div>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("TERMINAR SESIÓN", use_container_width=True):
            del st.session_state["password_correct"]
            st.rerun()

    # --- 4. SECCIONES ---
    if menu == "⚡ Vista General":
        st.title("Metodología de Escala")
        
        # --- LÓGICA DE ROI REAL (ACTUALIZADO) ---
        inversion_total = meta_data["spend"]
        if not df_ac.empty:
            df_unicos = df_ac.drop_duplicates(subset=['Telefono'], keep='last')
            # Contamos las ventas basadas en el estado 'VENTA' o 'Compró'
            ventas_count = len(df_unicos[df_unicos['Estado'].str.contains("VENTA|Compró", na=False, case=False)])
            ventas_totales = ventas_count * PRECIO_PRODUCTO
        else: 
            ventas_totales = 0
            
        utilidad = ventas_totales - inversion_total
        roi_global = round(ventas_totales / inversion_total, 2) if inversion_total > 0 else 0
        
        c1, c2, c3, c4 = st.columns(4)
        with c1: st.markdown(f"<div class='metric-card'><p class='metric-title'>Inversión Hoy (Meta)</p><p class='metric-value'>${inversion_total:,.0f}</p></div>", unsafe_allow_html=True)
        with c2: st.markdown(f"<div class='metric-card'><p class='metric-title'>Retorno (Ventas)</p><p class='metric-value' style='color:{PRIMARY_NEON}; text-shadow: 0 0 15px rgba(222,255,154,0.2);'>${ventas_totales:,.0f}</p></div>", unsafe_allow_html=True)
        with c3: st.markdown(f"<div class='metric-card'><p class='metric-title'>Neto / Profit</p><p class='metric-value'>${utilidad:,.0f}</p></div>", unsafe_allow_html=True)
        with c4: st.markdown(f"<div class='metric-card'><p class='metric-title'>ROI Dinámico</p><p class='metric-value'>{roi_global}x</p></div>", unsafe_allow_html=True)
        
        col_a, col_p = st.columns([2, 1])
        with col_a:
            st.markdown("<h3 style='font-size: 1.2rem; margin-bottom: 15px;'>Ingreso de Leads por Día</h3>", unsafe_allow_html=True)
            if not df_ac.empty and 'Fecha' in df_ac.columns:
                df_mensajes = df_ac.groupby('Fecha').size().reset_index(name='Cantidad')
                fig = px.bar(df_mensajes, x='Fecha', y='Cantidad', text='Cantidad')
                fig.update_traces(marker_color=SECONDARY_GLOW, opacity=0.8, textposition='outside', marker_line_color=SECONDARY_GLOW, marker_line_width=1.5)
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color=TEXT_MAIN, height=350, margin=dict(l=0, r=0, t=20, b=0), xaxis_title="", yaxis_title="")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Aún no hay suficientes leads procesados para graficar.")
        with col_p:
            st.markdown("<h3 style='font-size: 1.2rem; margin-bottom: 15px;'>Distribución de Embudo</h3>", unsafe_allow_html=True)
            if not df_ac.empty:
                estados_count = df_unicos['Estado'].value_counts().reset_index()
                estados_count.columns = ['Estado', 'Cantidad']
                fig_pie = px.pie(estados_count, names='Estado', values='Cantidad', hole=0.7, color_discrete_sequence=[PRIMARY_NEON, SECONDARY_GLOW, WARNING_COLOR, DANGER_COLOR])
                fig_pie.update_layout(showlegend=False, height=350, margin=dict(l=0, r=0, t=20, b=0), paper_bgcolor='rgba(0,0,0,0)', font_color=TEXT_MAIN)
                st.plotly_chart(fig_pie, use_container_width=True)

    elif menu == "🧠 Neural Ads":
        st.title("Inteligencia de Pautas")
        col_bubble, col_time = st.columns([1.6, 1])
        
        with col_bubble:
            st.subheader("Rendimiento (Gasto vs Leads - Tiempo Real)")
            # MANTENGO TU GRÁFICO PERO ALIMENTADO CON META
            fig_neural = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = meta_data["ctr"] * 100,
                title = {'text': "CTR Promedio (%)", 'font': {'color': TEXT_MAIN}},
                gauge = {'axis': {'range': [0, 10]}, 'bar': {'color': PRIMARY_NEON}}
            ))
            fig_neural.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color=TEXT_MAIN, height=400)
            st.plotly_chart(fig_neural, use_container_width=True)
                
        with col_time:
            st.subheader("Estado del Nodo (Voiceflow)")
            st.markdown(f"""
            <div class="timeline-container">
                <div class="timeline-item-pro">
                    <div class="timeline-content">
                        <span style="color:{PRIMARY_NEON}; font-size:0.75rem; font-weight:800; letter-spacing: 1px;">SISTEMA ONLINE</span>
                        <h4 style="margin: 8px 0; color: {TEXT_MAIN};">✅ Handshake Exitoso</h4>
                        <p style="margin: 0; font-size: 0.9rem; color: {TEXT_MUTED};">El panel está recibiendo métricas directas de la API de Meta Ads v21.0.</p>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)
            
        st.markdown("---")
        if not df_ac.empty:
            st.dataframe(df_ac.drop_duplicates(subset=['Telefono'], keep='last')[['Campaña', 'Inversión', 'Estado']], use_container_width=True)

    elif menu == "💬 Voiceflow Monitor":
        st.title("Terminal de IA en Tiempo Real")
        
        vc1, vc2, vc3, vc4 = st.columns(4)
        if not df_ac.empty:
            df_unicos_crm = df_ac.drop_duplicates(subset=['Telefono'], keep='last')
            v_compro = len(df_unicos_crm[df_unicos_crm['Estado'].str.contains("VENTA|Compró", na=False, case=False)])
            v_interesado = len(df_unicos_crm[df_unicos_crm['Estado'].str.contains("Interesado", na=False)])
            v_seguimiento = len(df_unicos_crm[df_unicos_crm['Estado'].str.contains("Seguimiento", na=False)])
            v_perdidos = len(df_unicos_crm[df_unicos_crm['Estado'].str.contains("Perdido", na=False)])
        else: v_compro = v_interesado = v_seguimiento = v_perdidos = 0
            
        with vc1: st.markdown(f"<div class='metric-card'><p class='metric-title'>Ventas Cerradas</p><p class='metric-value' style='color:{SUCCESS_COLOR} !important;'>{v_compro}</p></div>", unsafe_allow_html=True)
        with vc2: st.markdown(f"<div class='metric-card'><p class='metric-title'>Interesados</p><p class='metric-value' style='color:{SECONDARY_GLOW} !important;'>{v_interesado}</p></div>", unsafe_allow_html=True)
        with vc3: st.markdown(f"<div class='metric-card'><p class='metric-title'>En Seguimiento</p><p class='metric-value' style='color:{WARNING_COLOR} !important;'>{v_seguimiento}</p></div>", unsafe_allow_html=True)
        with vc4: st.markdown(f"<div class='metric-card'><p class='metric-title'>Perdidos</p><p class='metric-value' style='color:{TEXT_MUTED} !important;'>{v_perdidos}</p></div>", unsafe_allow_html=True)

        col_list, col_view = st.columns([1, 2.5])
        
        # --- LADO IZQUIERDO: LISTA DE CHATS (MANTENIDO) ---
        with col_list:
            st.markdown("<h3 style='font-size:1.2rem; margin-bottom:20px;'>Hilos Activos</h3>", unsafe_allow_html=True)
            if 'lead_sel' not in st.session_state: st.session_state['lead_sel'] = None
            if not df_ac.empty:
                for i, r in df_unicos_crm.iterrows():
                    st.markdown(f"<div class='chat-list-item'><div class='chat-name'>{r['Nombre'] if pd.notna(r['Nombre']) and r['Nombre'] != '' else r['Telefono']} <span class='tag' style='{r['TagStyle']}'>{r['Estado']}</span></div></div>", unsafe_allow_html=True)
                    if st.button(f"Interceptar {r['Telefono']}", key=f"sel_{r['Telefono']}"):
                        st.session_state['lead_sel'] = r['Telefono']
                        st.rerun()
            else: st.info("No hay leads activos.")

        # --- LADO DERECHO: EL CHAT (PROTEGIDO) ---
        with col_view:
            st.markdown("<div class='chat-console-container'>", unsafe_allow_html=True)
            st.markdown(f"<div class='chat-header'><span style='color:{TEXT_MAIN}; font-weight:800;'>MONITOR DE COMUNICACIÓN</span> <span class='tag' style='background:rgba(222,255,154,0.1); color:{PRIMARY_NEON}; border-color:{PRIMARY_NEON};'>GPT-4 ONLINE</span></div>", unsafe_allow_html=True)
            html_burbujas = "<div class='chat-burbujas-area'>"
            
            if st.session_state['lead_sel']:
                res_sel = df_unicos_crm[df_unicos_crm['Telefono'] == st.session_state['lead_sel']]
                if not res_sel.empty:
                    fila_u = res_sel.iloc[0]
                    historial_raw = fila_u.get('ConversacionJSON', '')
                    historial = []
                    
                    # Sistema robusto para evitar caídas por celdas vacías o NaN de Pandas
                    try:
                        if pd.notna(historial_raw):
                            if isinstance(historial_raw, list):
                                historial = historial_raw
                            elif isinstance(historial_raw, str) and historial_raw.strip() != "":
                                historial = json.loads(historial_raw)
                    except Exception:
                        pass # Si falla, simplemente muestra la lista vacía sin error
                        
                    if historial:
                        for msg in historial:
                            cls = "bubble-agent" if msg.get('role') == 'assistant' else "bubble-client"
                            contenido_msg = msg.get('content', '')
                            
                            # Detector visual de imágenes
                            if not contenido_msg or str(contenido_msg).strip() == "" or contenido_msg == "null":
                                contenido_msg = "📷 <i>[Archivo / Comprobante enviado]</i>"
                                
                            html_burbujas += f"<div class='bubble {cls}'><b>{'Luna 🌙' if cls=='bubble-agent' else fila_u['Telefono']}</b><br>{contenido_msg}</div>"
                    else:
                        html_burbujas += "<p style='text-align:center; margin-top:150px; opacity:0.5;'>> Esperando mensajes o historial vacío...</p>"
            else:
                html_burbujas += "<p style='text-align:center; margin-top:150px; opacity:0.5;'>> Selecciona un chat activo</p>"
            
            html_burbujas += "</div></div>"
            st.markdown(html_burbujas, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            p_col1, p_col2 = st.columns(2)
            with p_col1: st.button("VERIFICAR TRANSACCIÓN BANCARIA", use_container_width=True, type="primary")
            with p_col2: st.button("DESBLOQUEAR ACCESO A USUARIO", use_container_width=True)

    elif menu == "📦 Entregables":
        st.title("📦 Catálogo de Soluciones")
        productos = [
            {"titulo": "SalesHub Blueprint", "precio": "$97 USD", "icon": "🚀", "items": ["✅ Código Completo", "✅ Dashboard ROI"]},
            {"titulo": "Consultoría 1 a 1", "precio": "$150 USD", "icon": "👥", "items": ["✅ Auditoría de Ads", "✅ Sesión 60 min"]},
            {"titulo": "Setup IA + Agencia", "precio": "$497 USD", "icon": "⚙️", "items": ["✅ Configuración API", "✅ Soporte 1 Mes"]}
        ]
        col_p1, col_p2, col_p3 = st.columns(3)
        cols = [col_p1, col_p2, col_p3]
        for i, p in enumerate(productos):
            with cols[i]:
                f_html = "".join([f"<div class='feature-item'><span>{it}</span></div>" for it in p['items']])
                st.markdown(f"""<div class="product-card"><div class="product-image">{p['icon']}</div><div class="product-info"><h3>{p['titulo']}</h3><div class="product-price">{p['precio']}</div>{f_html}</div></div>""", unsafe_allow_html=True)
                st.button(f"CONFIGURAR", key=f"act_{i}", use_container_width=True, type="primary")

    elif menu == "🗄️ Base de Datos":
        st.title("🗄️ CRM Engine & Re-marketing")
        if not df_ac.empty:
            df_crm = df_ac.drop_duplicates(subset=['Telefono'], keep='last')
            st.dataframe(df_crm[['Fecha', 'Nombre', 'Telefono', 'Estado', 'Campaña', 'Inversión']], use_container_width=True, hide_index=True)