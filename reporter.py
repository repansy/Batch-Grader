# reporter.py
import csv
from config import OUTPUT_CSV

def write_report(students_data, output_file=OUTPUT_CSV):
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow([
            "学号姓名_编号_assignsubmission_file_",
            "步骤2（字符串列表）",
            "步骤3（嵌套列表）",
            "步骤4（字典列表）",
            "总分从高到低",
            "总分从低到高",
            "三门课成绩从高到低",
            "错误信息"
        ])
        for folder_name, results, error in students_data:
            writer.writerow([
                folder_name,
                "✅" if results['step2'] else "❌",
                "✅" if results['step3'] else "❌",
                "✅" if results['step4'] else "❌",
                "✅" if results['step5_1'] else "❌",
                "✅" if results['step5_2'] else "❌",
                "✅" if results['step5_3'] else "❌",
                error or ""
            ])