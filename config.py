# config.py
"""批量批改系统配置文件"""

def generate_expected_sorted(input_str):
    """
    根据输入字符串生成三个排序结果的姓名列表。
    排序规则：
        1. 总分从高到低（同分保持原录入顺序）
        2. 总分从低到高（同分保持原录入顺序）
        3. 三门课成绩从高到低：先比较高数，高数相同比较英语，英语相同比较大物，全部相同则保持原录入顺序
    """
    rows = input_str.split(';')
    students = []
    for row in rows[1:]:
        parts = row.split(',')
        students.append({
            '姓名': parts[0],
            '高数': int(parts[1]),
            '英语': int(parts[2]),
            '大物': int(parts[3]),
            '总分': int(parts[1]) + int(parts[2]) + int(parts[3])
        })
    # 总分从高到低（稳定排序）
    sorted_total_desc = sorted(students, key=lambda s: s['总分'], reverse=True)
    names_desc = [s['姓名'] for s in sorted_total_desc]
    # 总分从低到高（稳定排序）
    sorted_total_asc = sorted(students, key=lambda s: s['总分'])
    names_asc = [s['姓名'] for s in sorted_total_asc]

    # 三门课成绩排序：先比较高数，再英语，再大物（全部降序）
    def three_courses_key(s):
        return (s['高数'], s['英语'], s['大物'])
    sorted_three_desc = sorted(students, key=three_courses_key, reverse=True)
    names_three_desc = [s['姓名'] for s in sorted_three_desc]

    return {
        '总分从高到低': names_desc,
        '总分从低到高': names_asc,
        '三门课成绩从高到低': names_three_desc
    }

# 作业输入字符串
INPUT_STRING = "学生姓名,高数成绩,英语成绩,大物成绩;SanZhang,70,80,61;SiLi,86,77,81;WuWang,88,90,77;MingLi,60,77,81;MiWang,71,70,60;HaiLi,88,78,89;HeWang,70,90,80;LiWang,67,71,70"

# 预期排序结果（姓名列表）
EXPECTED_SORTED = generate_expected_sorted(INPUT_STRING)

# 运行超时时间（秒）
TIMEOUT = 5

# 支持的压缩文件扩展名
SUPPORTED_ARCHIVES = {'.zip', '.rar'}

# 输出 CSV 文件名
OUTPUT_CSV = "grading_report.csv"

# 学生作业根目录（可按需修改）
STUDENT_ROOT_DIR = "./人工智能编程语言-2025-2026-2-第1次作业-2120393"
