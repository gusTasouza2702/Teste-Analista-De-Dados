import pandas as pd
import numpy as np

def corrigir_data(data):
    if pd.isna(data):
        return np.nan

    data = str(data).strip().replace("-", "/")
    partes = data.split("/")

    try:
        if len(partes) == 3 and len(partes[0]) == 4:
            data = f"{partes[2]}/{partes[1]}/{partes[0]}"

        return pd.to_datetime(data, dayfirst=True, errors="coerce")

    except:
        return np.nan


arquivo = "pedidos_teste.xlsx"
df = pd.read_excel(arquivo)
df = df.drop_duplicates()


df["cliente"] = (
    df["cliente"]
    .astype(str)
    .str.replace(r'(?i)\b(srta\.?|sr\.?|dr\.?)\b', '', regex=True)
    .str.replace(r'\.', '', regex=True)
    .str.replace(r'\s+', ' ', regex=True)
    .str.strip()
    .replace("", np.nan)
    .fillna("Não informado")
)


df["status"] = df["status"].astype(str).str.strip().str.upper()
df["data"] = df["data"].apply(corrigir_data)


if "cidade" in df.columns:
    df["cidade"] = df["cidade"].replace("", np.nan).fillna("Não informado")

if "desconto" in df.columns:
    df["desconto"] = pd.to_numeric(df["desconto"], errors="coerce").fillna(0)


for col in ["quantidade", "valor_unitario", "valor_total"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")


if "valor_total" in df.columns:
    df.loc[df["valor_total"] <= 0, "valor_total"] = np.nan

if all(col in df.columns for col in ["valor_total", "valor_unitario"]):
    df["quantidade"] = np.where(
        df["valor_unitario"] > 0,
        df["valor_total"] / df["valor_unitario"],
        np.nan
    )


if all(col in df.columns for col in ["quantidade", "valor_unitario", "desconto"]):
    df["valor_total"] = (
        df["quantidade"].fillna(0) *
        df["valor_unitario"].fillna(0)
    ) - df["desconto"].fillna(0)

df["data"] = pd.to_datetime(df["data"], errors="coerce")

novo_arquivo = "pedidos_teste - Tratado.xlsx"
df.to_excel(novo_arquivo, index=False)

print("Dados tratados com sucesso")