import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import pymssql

TABLES = [
    "DimDate", "DimCustomer", "DimGeography", "DimProduct",
    "DimProductSubcategory", "DimProductCategory", "DimPromotion",
    "DimReseller", "DimSalesTerritory", "DimCurrency", "DimEmployee",
    "FactInternetSales", "FactResellerSales", "Fact",
]

conn = pymssql.connect(server="db", user="sa",
                       password="Dev_Passw0rd!2026",
                       database="AdventureWorksDW2025")

with pd.ExcelWriter("AdventureWorksDW2025.xlsx", engine="xlsxwriter") as xl:
    for t in TABLES:
        df = pd.read_sql(f"SELECT * FROM dbo.[{t}]", conn)
        # drop binary columns (photos), they bloat the file
        df = df.drop(columns=[c for c in df.columns
                              if df[c].map(lambda v: isinstance(v, (bytes, bytearray))).any()])
        df.to_excel(xl, sheet_name=t[:31], index=False)
        ws = xl.sheets[t[:31]]
        ws.add_table(0, 0, len(df), len(df.columns) - 1,
                     {"name": t, "columns": [{"header": str(c)} for c in df.columns]})
        print(t, len(df), flush=True)
        del df

print("done")