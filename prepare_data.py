"""Genera data/estados.csv y data/cubo.csv a partir de la base del proyecto (así la app no lee el Excel completo).
Uso: python prepare_data.py   (desde esta carpeta)"""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
XLS = ROOT / "04_datos" / "Walmart_base_proyecto_2022-2025.xlsx"
base = pd.read_excel(XLS, sheet_name="Base_Estado"); ventas = pd.read_excel(XLS, sheet_name="Ventas_2022_2025")
pob = pd.read_csv(ROOT / "04_datos" / "poblacion_estados_2020.csv")
grp = pd.read_csv(ROOT / "04_datos" / "resultados" / "base_48_estados_con_grupo.csv")[["state_abbr", "grupo"]]
reg = ventas.groupby("state_abbr").region.first()
TIPOS = ["Supercenter", "Neighborhood Market", "Store", "Pharmacy", "Pickup Point", "Gas Station"]
est = base[["state_abbr", "state_name", "n_tiendas"] + TIPOS].merge(pob[["state_abbr", "poblacion_2020"]], on="state_abbr").merge(grp, on="state_abbr", how="left")
est["grupo"] = est.grupo.fillna("Sin ventas"); est["region"] = est.state_abbr.map(reg).fillna("Sin ventas")
est.to_csv(Path(__file__).parent / "data" / "estados.csv", index=False)
cubo = (ventas.groupby(["state_abbr", "anio", "product_category", "customer_segment"])
        .agg(ventas=("sales_amount", "sum"), ganancia=("profit", "sum"), registros=("sales_amount", "size")).reset_index())
cubo.to_csv(Path(__file__).parent / "data" / "cubo.csv", index=False)
print("estados", est.shape, "| cubo", cubo.shape)
