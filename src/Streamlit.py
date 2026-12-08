# streamlit.py - VERSIONE UNIVERSALE PER QUALSIASI CSV
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io

# ========== CONFIGURAZIONE ==========
st.set_page_config(
    page_title="Dashboard CSV Universale",
    page_icon="📊",
    layout="wide"
)

# ========== TITOLO ==========
st.title("📈 Dashboard CSV Universale")
st.markdown("### Carica qualsiasi file CSV e analizzalo automaticamente")

# ========== SIDEBAR ==========
with st.sidebar:
    st.markdown("### 📁 Dashboard CSV")
    st.header("⚙️ Configurazione")
    
    # Upload file
    uploaded_file = st.file_uploader(
        "Carica il tuo file CSV",
        type=['csv', 'txt'],
        help="Supporta qualsiasi formato CSV"
    )
    
    if uploaded_file is not None:
        st.success(f"✅ File caricato: {uploaded_file.name}")
        file_details = {"FileName": uploaded_file.name, 
                       "FileType": uploaded_file.type,
                       "FileSize": f"{uploaded_file.size / 1024:.1f} KB"}
        st.write(file_details)
    
    st.divider()
    
    # Opzioni di visualizzazione
    st.subheader("👁️ Visualizzazione")
    mostra_dati = st.checkbox("Mostra dati grezzi", value=True)
    righe_da_mostrare = st.slider("Righe da visualizzare", 5, 100, 20)
    
    st.divider()
    
    # Informazioni
    st.subheader("ℹ️ Informazioni")
    st.info("""
    **Formati supportati:**
    - CSV con qualsiasi struttura
    - Separatori: , ; | tab
    - Encoding: UTF-8, Latin-1
    """)

# ========== FUNZIONE PER CARICARE CSV FLESSIBILE ==========
@st.cache_data
def load_csv(uploaded_file):
    """Carica CSV con rilevamento automatico del formato"""
    if uploaded_file is None:
        # Se nessun file, crea dati di esempio
        return crea_dati_esempio()
    
    try:
        # Prova vari encoding e separatori
        for encoding in ['utf-8', 'latin-1', 'cp1252']:
            try:
                uploaded_file.seek(0)  # Resetta puntatore
                content = uploaded_file.read().decode(encoding)
                break
            except:
                continue
        
        # Prova diversi separatori
        separators = [',', ';', '\t', '|']
        
        for sep in separators:
            try:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, sep=sep, encoding=encoding)
                if len(df.columns) > 1:  # Se ha trovato almeno 2 colonne
                    st.sidebar.success(f"✅ Separatore rilevato: '{sep}'")
                    return df
            except:
                continue
        
        # Se tutto fallisce, prova read_csv generico
        uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file)
        return df
        
    except Exception as e:
        st.sidebar.error(f"❌ Errore nel caricamento: {e}")
        return crea_dati_esempio()

def crea_dati_esempio():
    """Crea dati di esempio se non viene caricato un file"""
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=30, freq='D')
    df = pd.DataFrame({
        'Data': dates,
        'Prodotto': np.random.choice(['A', 'B', 'C', 'D'], 30),
        'Regione': np.random.choice(['Nord', 'Centro', 'Sud'], 30),
        'Vendite': np.random.randint(10, 100, 30),
        'Ricavo': np.random.uniform(100, 1000, 30).round(2)
    })
    return df

# ========== CARICA DATI ==========
df = load_csv(uploaded_file)

# Converti eventuali colonne data
date_columns = [col for col in df.columns if 'data' in col.lower() or 'date' in col.lower()]
for col in date_columns:
    try:
        df[col] = pd.to_datetime(df[col])
        st.sidebar.info(f"Colonna '{col}' convertita in data")
    except:
        pass

# ========== ANALISI DEL DATASET ==========
st.subheader("🔍 Analisi Dataset Caricato")

# Info colonne
col_info1, col_info2, col_info3 = st.columns(3)

with col_info1:
    st.metric("Colonne", len(df.columns))
    
with col_info2:
    st.metric("Righe", len(df))
    
with col_info3:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    st.metric("Colonne Numeriche", len(numeric_cols))

# Mostra info dettagliate
with st.expander("📋 Dettagli Colonne"):
    col_details = pd.DataFrame({
        'Colonna': df.columns,
        'Tipo': df.dtypes.astype(str),
        'Valori Unici': df.nunique().values,
        'Valori Nulli': df.isnull().sum().values,
        'Esempio': df.iloc[0].values if len(df) > 0 else ['N/A'] * len(df.columns)
    })
    st.dataframe(col_details, width='stretch')

# ========== VISUALIZZA DATI GRECCI ==========
if mostra_dati and len(df) > 0:
    st.subheader("📄 Anteprima Dati")
    st.dataframe(df.head(righe_da_mostrare), width='stretch')

# ========== ANALISI COLONNE NUMERICHE ==========
if len(numeric_cols) > 0:
    st.subheader("📊 Analisi Colonne Numeriche")
    
    # Seleziona colonna da analizzare
    col_analisi = st.selectbox(
        "Seleziona colonna per analisi",
        numeric_cols,
        index=0 if len(numeric_cols) > 0 else None
    )
    
    if col_analisi:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Statistiche base
            st.metric("Media", f"{df[col_analisi].mean():.2f}")
            st.metric("Mediana", f"{df[col_analisi].median():.2f}")
            
        with col2:
            st.metric("Min", f"{df[col_analisi].min():.2f}")
            st.metric("Max", f"{df[col_analisi].max():.2f}")
            
        with col3:
            st.metric("Deviazione Std", f"{df[col_analisi].std():.2f}")
            st.metric("Somma", f"{df[col_analisi].sum():,.2f}")
        
        # Istogramma
        st.subheader(f"📈 Distribuzione di '{col_analisi}'")
        st.bar_chart(df[col_analisi].value_counts().sort_index())

# ========== ANALISI COLONNE CATEGORICHE ==========
categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

if len(categorical_cols) > 0:
    st.subheader("🏷️ Analisi Colonne Categoriali")
    
    cat_col = st.selectbox(
        "Seleziona colonna categorica",
        categorical_cols,
        index=0 if len(categorical_cols) > 0 else None
    )
    
    if cat_col:
        # Conteggi per categoria
        conteggi = df[cat_col].value_counts()
        
        col_cat1, col_cat2 = st.columns(2)
        
        with col_cat1:
            st.write(f"**Valori unici in '{cat_col}':**")
            st.dataframe(
                pd.DataFrame({
                    'Categoria': conteggi.index,
                    'Conteggio': conteggi.values,
                    'Percentuale': (conteggi.values / len(df) * 100).round(1)
                }),
                width='stretch'
            )
        
        with col_cat2:
            # Pie chart se non troppe categorie
            if len(conteggi) <= 10:
                st.bar_chart(conteggi)
            else:
                st.write(f"*Troppe categorie ({len(conteggi)}) per visualizzazione*")

# ========== ANALISI TEMPORALE (se c'è colonna data) ==========
if len(date_columns) > 0:
    st.subheader("📅 Analisi Temporale")
    
    date_col = st.selectbox("Seleziona colonna data", date_columns)
    
    if date_col and len(numeric_cols) > 0:
        numeric_col = st.selectbox("Seleziona metrica da analizzare", numeric_cols)
        
        if numeric_col:
            # Raggruppa per data
            df_temp = df.copy()
            df_temp[date_col] = pd.to_datetime(df_temp[date_col])
            df_temp['Data_Group'] = df_temp[date_col].dt.date
            
            df_grouped = df_temp.groupby('Data_Group')[numeric_col].sum().reset_index()
            
            col_temp1, col_temp2 = st.columns(2)
            
            with col_temp1:
                st.line_chart(df_grouped.set_index('Data_Group'))
                st.caption(f"Andamento {numeric_col} nel tempo")
            
            with col_temp2:
                # Top 5 giorni
                top_days = df_grouped.nlargest(5, numeric_col)
                st.write(f"**Top 5 giorni per {numeric_col}:**")
                st.dataframe(top_days, width='stretch')

# ========== CORRELAZIONI ==========
if len(numeric_cols) >= 2:
    st.subheader("🔗 Correlazioni tra Colonne Numeriche")
    
    # Matrice di correlazione
    corr_matrix = df[numeric_cols].corr()
    
    col_corr1, col_corr2 = st.columns(2)
    
    with col_corr1:
        st.write("**Matrice di Correlazione:**")
        st.dataframe(corr_matrix.round(2), width='stretch')
    
    with col_corr2:
        # Trova correlazioni forti
        strong_corr = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr = corr_matrix.iloc[i, j]
                if abs(corr) > 0.7:
                    strong_corr.append({
                        'Colonna 1': corr_matrix.columns[i],
                        'Colonna 2': corr_matrix.columns[j],
                        'Correlazione': f"{corr:.3f}"
                    })
        
        if strong_corr:
            st.write("**Correlazioni Forti (|r| > 0.7):**")
            st.dataframe(pd.DataFrame(strong_corr), width='stretch')
        else:
            st.info("Nessuna correlazione forte trovata")

# ========== RICERCA PATTERN ==========
st.subheader("🔎 Ricerca Pattern")
search_term = st.text_input("Cerca nei dati:", "")

if search_term:
    # Cerca in tutte le colonne di testo
    mask = pd.Series(False, index=df.index)
    for col in df.columns:
        if df[col].dtype == 'object':
            mask = mask | df[col].astype(str).str.contains(search_term, case=False, na=False)
    
    if mask.any():
        st.success(f"Trovate {mask.sum()} occorrenze")
        st.dataframe(df[mask], width='stretch')
    else:
        st.warning("Nessuna occorrenza trovata")

# ========== ESPORTAZIONE ==========
st.subheader("💾 Esporta Dati")

col_export1, col_export2, col_export3 = st.columns(3)

with col_export1:
    # Esporta dati originali
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Scarica CSV Originale",
        data=csv,
        file_name="dati_originali.csv",
        mime="text/csv"
    )

with col_export2:
    # Esporta dati filtrati (se ci sono filtri)
    if 'df_filtrato' in locals():
        csv_filtrato = df_filtrato.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Scarica Dati Filtrati",
            data=csv_filtrato,
            file_name="dati_filtrati.csv",
            mime="text/csv"
        )
    else:
        st.info("Nessun filtro applicato")

with col_export3:
    # Esporta report analisi
    if st.button("📄 Genera Report"):
        report = f"""
        # Report Analisi Dataset
        ## Generato il: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        ### Statistiche Generali:
        - Righe totali: {len(df)}
        - Colonne totali: {len(df.columns)}
        - Colonne numeriche: {len(numeric_cols)}
        - Colonne categoriali: {len(categorical_cols)}
        
        ### Colonne Numeriche:
        {df[numeric_cols].describe().round(2).to_string() if len(numeric_cols) > 0 else 'Nessuna'}
        
        ### Prime 10 Righe:
        {df.head(10).to_string()}
        """
        
        st.download_button(
            label="📥 Scarica Report",
            data=report.encode('utf-8'),
            file_name="report_analisi.txt",
            mime="text/plain"
        )

# ========== FOOTER ==========
st.divider()
footer_cols = st.columns(3)
with footer_cols[0]:
    st.caption("Dashboard CSV Universale v1.0")
with footer_cols[1]:
    if st.button("🔄 Ricarica Dati", type="secondary"):
        st.rerun()
with footer_cols[2]:
    st.caption(f"Ultimo aggiornamento: {datetime.now().strftime('%H:%M:%S')}")

# ========== MESSAGGIO FINALE ==========
if uploaded_file is not None:
    st.success(f"✅ File '{uploaded_file.name}' analizzato con successo!")
    st.balloons()