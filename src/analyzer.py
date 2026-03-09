import polars as pl
import os

def analyze_idor(file_path):
    print(f"🚀 Iniciando análisis forense optimizado en: {file_path}")
    
    # Usamos LazyFrame para procesar 1.1GB eficientemente
    query = (
        pl.scan_csv(file_path)
        # Filtro por el endpoint vulnerable de facturas
        .filter(pl.col("http_uri").str.contains("/invoices/search"))
        # Agrupamos por IP atacante
        .group_by("source_ip")
        .agg([
            pl.count("http_uri").alias("total_peticiones"),
            pl.col("http_uri").n_unique().alias("facturas_distintas"),
            # Usamos 'http_staus' por el typo detectado en los logs
            pl.col("http_staus").filter(pl.col("http_staus") == 200).count().alias("exitos_200")
        ])
        # Criterio de detección: más de 50 facturas distintas consultadas
        .filter(pl.col("facturas_distintas") > 50) 
        # Ordenamos por severidad (quién consultó más facturas)
        .sort("facturas_distintas", descending=True)
        # LIMITAMOS A LOS TOP 10 para no saturar los tokens de la IA
        .head(10)
    )
    
    # Ejecución del plan de consulta
    results = query.collect()
    
    # Guardamos el JSON que consumirá el Agente de IA
    os.makedirs("data", exist_ok=True)
    results.write_json("data/sospechosos_idor.json")
    
    return results

if __name__ == "__main__":
    PATH = "data/three_months.csv"
    if os.path.exists(PATH):
        findings = analyze_idor(PATH)
        print("\n🔍 HALLAZGOS DE ALTA PRIORIDAD (Top 10):")
        print(findings)
        print("\n✅ Evidencia lista en data/sospechosos_idor.json")
    else:
        print(f"❌ Error: No se encontró el archivo en {PATH}")
