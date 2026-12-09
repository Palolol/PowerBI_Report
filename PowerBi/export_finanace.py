import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import pymssql

QUERY = """
SELECT A.FinanceKey, B.FullDateAlternateKey AS ReportDate,
       B.CalendarYear, B.EnglishMonthName, B.MonthNumberOfYear,
       O.OrganizationName,
       D.DepartmentGroupName, S.ScenarioName, AC.AccountDescription,
       AC.AccountType, A.Amount,
       A.Date
FROM dbo.FactFinance A
INNER JOIN dbo.DimDate B ON A.DateKey = B.DateKey
INNER JOIN dbo.DimOrganization O ON A.OrganizationKey = O.OrganizationKey
INNER JOIN dbo.DimDepartmentGroup D ON A.DepartmentGroupKey = D.DepartmentGroupKey
INNER JOIN dbo.DimScenario S ON A.ScenarioKey = S.ScenarioKey
                            AND S.ScenarioName = 'Actual'
INNER JOIN dbo.DimAccount AC ON A.AccountKey = AC.AccountKey
                            AND AC.AccountType = 'Revenue'
                            AND A.Amount > 0
"""

conn = pymssql.connect(server="db", user="sa",
                       password="Dev_Passw0rd!2026",
                       database="AdventureWorksDW2025")

df = pd.read_sql(QUERY, conn)
print(len(df), "rows")

with pd.ExcelWriter("FinanceRevenue.xlsx", engine="xlsxwriter") as xl:
    df.to_excel(xl, sheet_name="FinanceRevenue", index=False)
    ws = xl.sheets["FinanceRevenue"]
    ws.add_table(0, 0, len(df), len(df.columns) - 1,
                 {"name": "FinanceRevenue",
                  "columns": [{"header": str(c)} for c in df.columns]})

df.to_csv("FinanceRevenue.csv", index=False)
print("done")