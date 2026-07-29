import os
import pandas as pd
from sqlalchemy import create_engine

# 1. الاتصال بقاعدة البيانات
server = "DESKTOP-RC2CF6J\\DEV2022"
database = "HealthcareAnalytics"
connection_string = f"mssql+pyodbc://@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
engine = create_engine(connection_string)

# 2. جلب الـ KPIs لكل قسم
query = """
SELECT 
    dept.department_name,
    COUNT(*) AS total_cases,
    SUM(b.billing_amount) AS total_revenue,
    AVG(CAST(a.length_of_stay AS FLOAT)) AS avg_length_of_stay,
    AVG(a.satisfaction_score) AS avg_satisfaction,
    COUNT(DISTINCT a.doctor_id) AS unique_doctors,
    CAST(COUNT(*) AS FLOAT) / COUNT(DISTINCT a.room_number) AS avg_cases_per_room
FROM admissions a
JOIN departments dept ON a.department_id = dept.department_id
JOIN billing b ON a.admission_id = b.admission_id
GROUP BY dept.department_name
"""

kpi_by_department = pd.read_sql(query, engine)
print(kpi_by_department.to_string())

# 3. تحديد مسار الفولدر بشكل ثابت ومطلق (مش نسبي)
script_dir = os.path.dirname(os.path.abspath(__file__))
reports_dir = os.path.join(script_dir, "..", "reports")
reports_dir = os.path.normpath(reports_dir)

os.makedirs(reports_dir, exist_ok=True)
print("Reports will be saved to:", reports_dir)

# 4. توليد ملف Markdown لكل قسم
for _, row in kpi_by_department.iterrows():
    dept_name = row["department_name"]

    note = ""
    if dept_name == "Internal Medicine":
        note = "\n**ملاحظة:** هذا القسم يجمع حالتين طبيتين (Obesity و Diabetes)، لذلك أرقامه أعلى من باقي الأقسام وليست قابلة للمقارنة المباشرة.\n"

    report_content = f"""# تقرير قسم {dept_name}

- إجمالي عدد الحالات: {row['total_cases']:,}
- إجمالي الإيرادات: ${row['total_revenue']:,.2f}
- متوسط مدة الإقامة: {row['avg_length_of_stay']:.1f} يوم
- متوسط الحالات لكل غرفة: {row['avg_cases_per_room']:.1f}
- متوسط رضا المرضى: {row['avg_satisfaction']:.2f} من 5 (ملاحظة: مقياس اصطناعي)
- عدد الأطباء الفريدين بالاسم: {row['unique_doctors']:,}
{note}
"""

    filename = os.path.join(reports_dir, f"kpi_summary_{dept_name.replace(' ', '_').lower()}.md")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report_content)

    print(f"Created: {filename}")