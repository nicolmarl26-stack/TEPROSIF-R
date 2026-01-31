import streamlit as st
import difflib
import pandas as pd
import altair as alt
from datetime import date

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="TEPROSIF-R Digital", layout="wide", page_icon="🗣️")

# ==========================================
# PARTE 1: ESTILOS CSS (DISEÑO LIMPIO)
# ==========================================
st.markdown("""
<style>
    /* Fondo general claro */
    .stApp { background-color: #ffffff; color: #000000; }
    
    /* SIDEBAR: Fondo Blanco y Letras Negras */
    section[data-testid="stSidebar"] {
        background-color: #f8f9fa;
        border-right: 1px solid #e0e0e0;
    }
    section[data-testid="stSidebar"] * {
        color: #000000 !important; 
    }
    
    /* TARJETAS DE PALABRAS */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: white !important;
        border-radius: 15px;
        padding: 20px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }

    /* ENCABEZADOS */
    .section-header {
        font-size: 1.4rem;
        font-weight: 800;
        color: #2c3e50;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    /* CONTADORES DE COLORES */
    .counter-box { padding: 10px; border-radius: 10px; text-align: center; border: 1px solid #eee; }
    .c-purple { background-color: #f3e5f5; color: #6a1b9a; }
    .c-blue { background-color: #e3f2fd; color: #1565c0; }
    .c-red { background-color: #ffebee; color: #c62828; }
    .counter-label { font-weight: 900; font-size: 0.9rem; display: block; margin-bottom: 5px; }

    /* ALERTAS DE IA (NUEVO DISEÑO ROBUSTO) */
    .ia-box {
        background-color: #fff8e1;
        border: 1px solid #ffecb3;
        border-left: 5px solid #ffca28;
        border-radius: 8px;
        padding: 15px;
        margin-top: 15px;
    }
    
    .ia-item {
        border-bottom: 1px solid #fae0b5;
        padding: 8px 0;
    }
    .ia-item:last-child { border-bottom: none; }

    /* ETIQUETAS */
    .ptag {
        display: inline-block;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
        color: white !important;
        margin-right: 8px;
    }
    .bg-e { background-color: #9c27b0; }
    .bg-a { background-color: #0288d1; }
    .bg-s { background-color: #d32f2f; }

    /* DESCRIPCIÓN */
    .desc {
        display: block;
        font-size: 0.9rem;
        color: #555;
        font-style: italic;
        margin-top: 4px;
        line-height: 1.4;
    }

    /* EDAD Y DATOS */
    .age-display {
        background-color: #e8f5e9;
        border: 1px solid #c8e6c9;
        color: #2e7d32;
        padding: 12px;
        border-radius: 8px;
        text-align: center;
        font-weight: bold;
        font-size: 1.1rem;
        margin-top: 28px;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# PARTE 2: DEFINICIONES COMPLETAS
# ==========================================

GRUPOS = {
    "labiales": ["b", "p", "f", "m", "v"],
    "dentales": ["d", "t", "s", "z"],
    "palatales": ["ĉ", "y", "ñ", "ll"],
    "velares": ["k", "g", "x", "j"],
    "liquidos": ["l", "r", "R"],
    "nasales": ["m", "n", "ñ", "ɲ"],
    "fricativos": ["f", "s", "x", "j", "h"],
    "oclusivos": ["p", "b", "t", "d", "k", "g"],
    "sonoros": ["b", "d", "g", "m", "n", "ñ", "l", "r", "R", "y", "a", "e", "i", "o", "u"],
    "afonos": ["p", "t", "k", "f", "s", "ĉ", "x", "j", "h"],
    "vocales": ["a", "e", "i", "o", "u"],
    "semiconsonantes": ["y", "w", "i", "u"],
    "trabantes": ["n", "l", "s", "r", "d", "z", "x", "j", "m"],
    "diptongos": ["ai", "au", "ei", "eu", "oi", "ou", "ia", "ie", "io", "iu", "ua", "ue", "ui", "uo"]
}

NOMBRES_PROCESOS = {
    "E.1": "Reducción grupo cons.", "E.2": "Reducción diptongo", "E.3": "Omisión coda",
    "E.4": "Coalescencia", "E.5": "Omisión elem. átonos", "E.6": "Omisión sílaba tónica",
    "E.7": "Adición", "E.8": "Inversión", "A.1": "Asim. Idéntica", "A.2": "Asim. Labial",
    "A.3": "Asim. Dental", "A.4": "Asim. Palatal", "A.5": "Asim. Velar", "A.6": "Asim. a Líquidos",
    "A.7": "Asim. Nasal", "A.9": "Asim. Silábica", "S.1": "Aspiración", "S.2": "Posteriorización",
    "S.3": "Frontalización", "S.4": "Labialización", "S.5": "Oclusivización", "S.6": "Fricativización",
    "S.8": "Sonorización", "S.9": "Afonización", "S.10": "Semiconsonantización", "S.11": "Sust. Líq. por Líq.",
    "S.12": "Sust. Líq. por No Líq.", "S.13": "Sust. No Líq. por Líq.", "S.14": "Nasalización",
    "S.15": "Oralización", "S.16": "Sust. Vocales"
}

DEFINICIONES = {
    "E.1": "Se elimina una consonante de un dífono (Ej: Tren -> Ten).", 
    "E.2": "Se omite una de las vocales del diptongo (Ej: Auto -> Ato).",
    "E.3": "Se elimina la consonante que está al final de la sílaba (coda).",
    "E.4": "Dos sonidos se fusionan en uno nuevo diferente (Ej: Alfombra -> Foma).",
    "E.5": "Se eliminan sílabas átonas o inicio de palabra (Ej: Edificio -> Fitisio).",
    "E.6": "Se elimina la sílaba tónica.",
    "E.7": "Se agregan sonidos extra (prótesis, epéntesis).",
    "E.8": "Se cambia el orden de los sonidos.",
    "A.1": "Sonido se vuelve IDÉNTICO a otro presente en la palabra.",
    "A.2": "Se vuelve similar a LABIAL (/p, b, m/).", 
    "A.3": "Se vuelve similar a DENTAL (/t, d, s/).",
    "A.4": "Se vuelve similar a PALATAL (/y, ch, ñ/).", 
    "A.5": "Se vuelve similar a VELAR (/k, g, j/).",
    "A.6": "No líquido se vuelve LÍQUIDO (/l, r/).", 
    "A.7": "Oral cambia a NASAL (/m, n/).",
    "A.9": "Repetición de sílaba completa.", 
    "S.1": "Aspiración (/h/).",
    "S.2": "Anterior → Posterior.", 
    "S.3": "Posterior → Anterior (t, d).",
    "S.4": "Labialización.", 
    "S.5": "Fricativo → Oclusivo.", 
    "S.6": "Oclusivo → Fricativo.",
    "S.8": "Sordo → Sonoro.", 
    "S.9": "Sonoro → Sordo.",
    "S.10": "Líquida → Semiconsonante (/y, w/).", 
    "S.11": "Líquida → Líquida (r <-> l).",
    "S.12": "Líquida → No Líquida (d, t).", 
    "S.13": "No Líquida → Líquida.",
    "S.14": "Nasalización (m, n).", 
    "S.15": "Oralización.", 
    "S.16": "Sustitución de vocales."
}

PALABRAS_TEST = [
    "1. Plancha", "2. Rueda", "3. Mariposa", "4. Bicicleta", "5. Helicóptero",
    "6. Bufanda", "7. Caperucita", "8. Alfombra", "9. Refrigerador", "10. Edificio",
    "11. Calcetín", "12. Dinosaurio", "13. Teléfono", "14. Remedio", "15. Peineta",
    "16. Auto", "17. Indio", "18. Pantalón", "19. Camión", "20. Cuaderno",
    "21. Micro", "22. Tren", "23. Plátano", "24. Jugo", "25. Enchufe",
    "26. Jabón", "27. Tambor", "28. Volantín", "29. Jirafa", "30. Gorro",
    "31. Árbol", "32. Dulce", "33. Guitarra", "34. Guante", "35. Reloj",
    "36. Jaula", "37. Puente"
]

# ==========================================
# PARTE 3: CÁLCULOS Y LÓGICA
# ==========================================

def calcular_edad_exacta(nacimiento, evaluacion):
    if not nacimiento or not evaluacion: return 0, 0
    years = evaluacion.year - nacimiento.year
    months = evaluacion.month - nacimiento.month
    if months < 0:
        years -= 1
        months += 12
    elif months == 0 and evaluacion.day < nacimiento.day:
        years -= 1
        months = 11
    return max(0, years), max(0, months)

def texto_a_fonemas(texto):
    if not texto: return ""
    t = texto.lower().strip()
    replacements = (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"))
    for a, b in replacements: t = t.replace(a, b)
    t = t.replace("ch", "ĉ").replace("ll", "y").replace("rr", "R").replace("qu", "k")
    t = t.replace("ce", "se").replace("ci", "si").replace("c", "k")
    t = t.replace("ge", "xe").replace("gi", "xi").replace("j", "x") 
    t = t.replace("v", "b").replace("z", "s").replace("ñ", "ɲ")
    if t.startswith("h") and len(t) > 1: t = t[1:]
    return t

def analizar_procesos(meta, prod):
    procesos_detectados = []
    
    # 1. Chequeos Globales
    if sorted(meta) == sorted(prod) and meta != prod: procesos_detectados.append("E.8")
    if len(prod) > len(meta): procesos_detectados.append("E.7")
    if meta and prod and meta[0] not in GRUPOS["vocales"] and prod[0] in GRUPOS["vocales"]:
        if len(prod) <= len(meta): procesos_detectados.append("E.5") 

    if len(prod) >= 4:
        if prod[0:2] == prod[2:4] and meta.count(prod[0:2]) < prod.count(prod[0:2]):
            procesos_detectados.append("A.9")

    # Diptongos
    for dip in GRUPOS["diptongos"]:
        if dip in meta:
            # Si el diptongo desaparece y la palabra es más corta, probable E.2
            if dip not in prod:
                procesos_detectados.append("E.2")

    # 2. Análisis Alineado
    matcher = difflib.SequenceMatcher(None, meta, prod)
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        
        if tag == 'delete':
            borrado = meta[i1:i2]
            for letra in borrado:
                if letra in GRUPOS["trabantes"]:
                    procesos_detectados.append("E.3")
                elif i1 == 0: # Si borra al inicio y no es trabante
                     if "E.5" not in procesos_detectados: procesos_detectados.append("E.5")

        elif tag == 'replace':
            segmento_meta = meta[i1:i2]
            segmento_prod = prod[j1:j2]

            # E.4 Coalescencia
            if len(segmento_meta) > 1 and len(segmento_prod) == 1:
                procesos_detectados.append("E.4")
                continue 

            for m, p in zip(segmento_meta, segmento_prod):
                if m == p: continue
                
                # --- ASIMILACIONES ---
                es_a1 = False
                if p in meta: es_a1 = True
                if prod.count(p) > 1: es_a1 = True
                
                if es_a1 and p not in GRUPOS["vocales"]: procesos_detectados.append("A.1")
                # A.1 vocalica si hubo cambio
                if es_a1 and p in GRUPOS["vocales"] and m != p: procesos_detectados.append("A.1")
                
                if p in GRUPOS["dentales"] and m not in GRUPOS["dentales"]:
                    if any(c in GRUPOS["dentales"] for c in prod): procesos_detectados.append("A.3")
                if p in GRUPOS["labiales"] and m not in GRUPOS["labiales"]:
                    if any(c in GRUPOS["labiales"] for c in meta): procesos_detectados.append("A.2")
                if p in GRUPOS["velares"] and m not in GRUPOS["velares"]:
                    if any(c in GRUPOS["velares"] for c in meta): procesos_detectados.append("A.5")
                if m not in GRUPOS["liquidos"] and p in GRUPOS["liquidos"]:
                    if any(c in GRUPOS["liquidos"] for c in meta): procesos_detectados.append("A.6")

                # --- SUSTITUCIONES ---
                if p == "h": procesos_detectados.append("S.1")

                if m in GRUPOS["liquidos"]:
                    if p in GRUPOS["semiconsonantes"] or p in ["i", "u"]: procesos_detectados.append("S.10")
                    elif p in GRUPOS["liquidos"]: procesos_detectados.append("S.11")
                    else: procesos_detectados.append("S.12")
                
                elif p in GRUPOS["liquidos"]:
                    procesos_detectados.append("S.13")
                
                if m not in GRUPOS["nasales"] and p in GRUPOS["nasales"]:
                    procesos_detectados.append("S.14")
                
                parejas = [('p','b'), ('t','d'), ('k','g')]
                if m in GRUPOS["sonoros"] and p in GRUPOS["afonos"]:
                     if any((p==sordo and m==sonoro) for sordo, sonoro in parejas): procesos_detectados.append("S.9")
                     elif m in GRUPOS["dentales"] and p in GRUPOS["dentales"]: procesos_detectados.append("S.9")

                if m in GRUPOS["afonos"] and p in GRUPOS["sonoros"]:
                     if any((m==sordo and p==sonoro) for sordo, sonoro in parejas): procesos_detectados.append("S.8")

                es_ant = m in GRUPOS["labiales"] or m in GRUPOS["dentales"]
                es_post = p in GRUPOS["palatales"] or p in GRUPOS["velares"]
                if es_ant and es_post: procesos_detectados.append("S.2")

                meta_post = m in GRUPOS["palatales"] or m in GRUPOS["velares"]
                prod_ant = p in GRUPOS["labiales"] or p in GRUPOS["dentales"]
                if meta_post and prod_ant: procesos_detectados.append("S.3")

    # E.1 Check final
    difonos = ["pl", "bl", "fl", "cl", "gl", "pr", "br", "fr", "cr", "gr", "tr", "dr"]
    for d in difonos:
        if d in meta and (d[0] in prod and d[1] not in prod):
            procesos_detectados.append("E.1")
            
    # E.3 Final Check
    if meta and prod:
        if meta[-1] in GRUPOS["trabantes"] and prod[-1] in GRUPOS["vocales"]:
            procesos_detectados.append("E.3")

    # Limpieza de duplicados manteniendo orden
    seen = set()
    unique = []
    for x in procesos_detectados:
        if x not in seen:
            unique.append(x)
            seen.add(x)
    return unique

# ==========================================
# PARTE 4: INTERFAZ GRÁFICA
# ==========================================

# --- PANEL SUPERIOR: DATOS DEL PACIENTE ---
st.markdown('<div class="section-header">👤 Datos del Paciente</div>', unsafe_allow_html=True)

with st.container():
    c1, c2, c3, c4 = st.columns(4)
    nombre = c1.text_input("Nombre Completo", placeholder="Ej: Juan Pérez")
    fecha_nac = c2.date_input("Fecha Nacimiento", value=date(2020,1,1))
    sexo = c3.selectbox("Sexo", ["Masculino", "Femenino"])
    fecha_eval = c4.date_input("Fecha Evaluación", value=date.today())
    
    # Cálculo inmediato
    anos, meses = calcular_edad_exacta(fecha_nac, fecha_eval)
    
    st.markdown(f"""
    <div class="age-display">
        🎂 Edad Cronológica: {anos} años, {meses} meses
    </div>
    """, unsafe_allow_html=True)

st.write("---")

# --- SELECTOR DE MODO ---
st.markdown('<div class="section-header">📋 Modo de Evaluación</div>', unsafe_allow_html=True)

col_mode1, col_mode2 = st.columns(2)
if col_mode1.button("🚀 Barrido Inicial (15 ítems)", use_container_width=True, type="primary"):
    st.session_state.modo_test = "Barrido"
if col_mode2.button("📝 Test Completo (37 ítems)", use_container_width=True):
    st.session_state.modo_test = "Completo"

if "modo_test" not in st.session_state: st.session_state.modo_test = "Completo"
lista_activa = PALABRAS_TEST[:15] if st.session_state.modo_test == "Barrido" else PALABRAS_TEST

st.info(f"Modo seleccionado: **{st.session_state.modo_test}**")

# --- BARRA LATERAL (PUNTUACIÓN) ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3063/3063822.png", width=80)
st.sidebar.title("📊 Resultados")
st.sidebar.markdown("---")
score_placeholder = st.sidebar.empty() # Placeholder para actualizar al final

# --- VARIABLES ---
total_puntos = 0
suma_e = 0
suma_a = 0
suma_s = 0
reporte_detalle = []

# --- BUCLE PRINCIPAL ---
st.write("---")
for i, palabra_raw in enumerate(lista_activa):
    parts = palabra_raw.split(". ")
    num = parts[0]
    palabra_meta = parts[1] if len(parts) > 1 else parts[0]
    
    with st.container(border=True):
        col_title, col_check = st.columns([3, 1])
        with col_title:
            st.markdown(f'<div style="font-size:1.4rem; font-weight:800; color:#2c3e50;">{num}. {palabra_meta.upper()}</div>', unsafe_allow_html=True)
        
        es_correcto = col_check.checkbox("✅ Correcto", key=f"ok_{i}")
        input_nino = st.text_input("Transcripción:", key=f"in_{i}", placeholder="Escribe aquí...", disabled=es_correcto)
        
        errores_str = ""
        if input_nino and not es_correcto:
            meta_f = texto_a_fonemas(palabra_meta)
            prod_f = texto_a_fonemas(input_nino)
            
            st.caption(f"🎯 Meta: /{meta_f}/  |  🗣️ Niño: /{prod_f}/")
            
            if meta_f != prod_f:
                sugerencias = analizar_procesos(meta_f, prod_f)
                if sugerencias:
                    errores_str = ", ".join(sugerencias)
                    
                    # Generación HTML limpia para evitar el error visual
                    html_content = '<div class="ia-box"><strong>💡 Sugerencias Automáticas:</strong><br><br>'
                    
                    for cod in sugerencias:
                        nom = NOMBRES_PROCESOS.get(cod, "Proceso")
                        defi = DEFINICIONES.get(cod, "Descripción no disponible.")
                        
                        clase_bg = "bg-s"
                        if "E." in cod: clase_bg = "bg-e"
                        if "A." in cod: clase_bg = "bg-a"
                        
                        # Construcción fila por fila SIN saltos de línea en el string
                        html_content += f'<div class="ia-item"><span class="ptag {clase_bg}">{cod}</span><strong>{nom}</strong><span class="desc">{defi}</span></div>'
                    
                    html_content += '</div>'
                    st.markdown(html_content, unsafe_allow_html=True)
        
        st.write("")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown('<div class="counter-box c-purple"><span class="counter-label">ESTRUCTURA (E)</span>', unsafe_allow_html=True)
            val_e = st.number_input("E", 0, 5, key=f"e_{i}", label_visibility="collapsed", disabled=es_correcto)
            st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="counter-box c-blue"><span class="counter-label">ASIMILACIÓN (A)</span>', unsafe_allow_html=True)
            val_a = st.number_input("A", 0, 5, key=f"a_{i}", label_visibility="collapsed", disabled=es_correcto)
            st.markdown('</div>', unsafe_allow_html=True)
        with c3:
            st.markdown('<div class="counter-box c-red"><span class="counter-label">SUSTITUCIÓN (S)</span>', unsafe_allow_html=True)
            val_s = st.number_input("S", 0, 5, key=f"s_{i}", label_visibility="collapsed", disabled=es_correcto)
            st.markdown('</div>', unsafe_allow_html=True)
            
        if not es_correcto:
            suma_e += val_e
            suma_a += val_a
            suma_s += val_s
            pts = val_e + val_a + val_s
            total_puntos += pts
            if pts > 0 or input_nino:
                reporte_detalle.append({"Palabra": palabra_meta, "Producción": input_nino, "Puntaje": f"E:{val_e} A:{val_a} S:{val_s}", "IA": errores_str})

# --- ACTUALIZACIÓN FINAL ---
score_placeholder.markdown(f"""
<div style="background-color: #fff; border: 2px solid #333; padding: 15px; border-radius: 10px; text-align: center;">
    <h3 style="color: #333; margin:0; font-size: 1rem;">TOTAL PSF</h3>
    <h1 style="color: #d32f2f; font-size: 3.5rem; margin:0;">{total_puntos}</h1>
</div>
""", unsafe_allow_html=True)

st.sidebar.write(f"🟣 Estructura: **{suma_e}**")
st.sidebar.write(f"🔵 Asimilación: **{suma_a}**")
st.sidebar.write(f"🔴 Sustitución: **{suma_s}**")

if total_puntos > 0:
    st.markdown("---")
    st.header("📊 Resumen Final")
    datos = pd.DataFrame({'Tipo': ['Estructura', 'Asimilación', 'Sustitución'], 'Cantidad': [suma_e, suma_a, suma_s], 'Color': ['#9c27b0', '#0288d1', '#d32f2f']})
    chart = alt.Chart(datos).mark_bar().encode(x='Tipo', y='Cantidad', color=alt.Color('Tipo', scale=alt.Scale(range=['#0288d1', '#9c27b0', '#d32f2f']), legend=None)).properties(height=300)
    st.altair_chart(chart, use_container_width=True)

    if nombre:
        txt = f"INFORME TEPROSIF-R\nPaciente: {nombre}\nEdad: {anos} años, {meses} meses\nFecha: {fecha_eval}\n\nRESULTADOS:\nTotal E: {suma_e}\nTotal A: {suma_a}\nTotal S: {suma_s}\nTOTAL PSF: {total_puntos}\n\nDETALLES:\n"
        for d in reporte_detalle: txt += f"- {d['Palabra']} -> {d['Producción']} ({d['Puntaje']})\n  IA: {d['IA']}\n"
        st.download_button("💾 Descargar Informe TXT", txt, f"teprosif_{nombre}.txt")