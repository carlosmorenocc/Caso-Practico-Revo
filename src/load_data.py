import pandas as pd

def load_resumen(path):
    """Carga y transforma la hoja 'Resumen' en formato tidy/wide usable."""
    raw = pd.read_excel(path, sheet_name="Resumen")

    # Tomar tabla de 2024-2025
    meta = raw.iloc[7:13].copy()

    months = meta.iloc[0, 3:].values
    years = meta.iloc[1, 3:].values
    metrics_rows = meta.iloc[2:, :]

    records = []
    for _, row in metrics_rows.iterrows():
        metric_label = row["Unnamed: 1"]
        if pd.isna(metric_label):
            continue
        for j, col in enumerate(raw.columns[3:3+len(months)]):
            value = row[col]
            records.append({
                "anio": int(years[j]),
                "mes_nombre": months[j],
                "metric": metric_label,
                "valor": float(value)
            })

    tidy = pd.DataFrame(records)

    resumen = tidy.pivot_table(
        index=["anio", "mes_nombre"],
        columns="metric",
        values="valor"
    ).reset_index()

    resumen = resumen.rename(columns={
        "Inversión [Mx$]": "inversion_mx",
        "Leads [#]": "leads",
        "Visitas [#]": "visitas",
        "Ventas [#]": "ventas"
    })

    return resumen


def load_visitas(path):
    """Carga la hoja Visitas, corrige encabezados y tipos."""
    df = pd.read_excel(path, sheet_name="Visitas")

    header = df.iloc[6]
    visitas = df.iloc[7:].copy()
    visitas.columns = header

    visitas = visitas.loc[:, visitas.columns.notna()].copy()

    visitas = visitas.rename(columns={
        "Mes\nVisita": "mes_visita",
        "Día Semana Visita": "dia_semana",
        "Medio\nVisita": "medio_visita",
        "Zona de\nResidencia": "zona_residencia",
        "Prototipo de\nInterés": "prototipo_interes",
        "Institución\nCrediticia": "institucion_crediticia",
        "Qué le agradó": "que_le_agrado",
        "Qué le desagradó": "que_le_desagrado"
    })

    visitas["Edad"] = pd.to_numeric(visitas["Edad"], errors="coerce")

    return visitas


def load_ventas(path):
    """Carga la hoja Ventas y prepara columnas numéricas y fechas."""
    df = pd.read_excel(path, sheet_name="Ventas")

    header = df.iloc[6]
    ventas = df.iloc[7:].copy()
    ventas.columns = header

    ventas = ventas.loc[:, ventas.columns.notna()].copy()

    ventas = ventas.rename(columns={
        "Superficie\n[m2]": "superficie_m2",
        "Forma de\nPago": "forma_pago",
        "Precio de\nLista": "precio_lista",
        "Precio de\nTransacción": "precio_transaccion",
        "Fecha de\nApartado": "fecha_apartado",
        "Fecha de\nFirma": "fecha_firma",
        "Nombre del\nCliente": "cliente"
    })

    for col in ["superficie_m2", "precio_lista", "Descuento", "precio_transaccion"]:
        ventas[col] = pd.to_numeric(ventas[col], errors="coerce")

    for col in ["fecha_apartado", "fecha_firma"]:
        ventas[col] = pd.to_datetime(ventas[col], errors="coerce")

    ventas["dias_cierre"] = (
        ventas["fecha_firma"] - ventas["fecha_apartado"]
    ).dt.days

    return ventas
