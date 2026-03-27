# main.py
"""批量批改主程序"""

import os

from config import STUDENT_ROOT_DIR
from utils import ensure_py_file
from runner import run_student_code
from checker import check_all_outputs, false_results
from reporter import write_report

def process_student_folder(folder_path):
    folder_name = os.path.basename(folder_path)
    print(f"\n处理: {folder_name}")

    py_file = ensure_py_file(folder_path)
    if not py_file:
        return folder_name, false_results(), "未找到 Python 文件"

    stdout, stderr, error = run_student_code(py_file, timeout=10)  # 可调大超时

    # 保存输出用于调试
    debug_dir = "debug_outputs"
    os.makedirs(debug_dir, exist_ok=True)
    with open(os.path.join(debug_dir, f"{folder_name}_stdout.txt"), "w", encoding='utf-8', errors='replace') as f:
        f.write(stdout)
    if stderr:
        with open(os.path.join(debug_dir, f"{folder_name}_stderr.txt"), "w", encoding='utf-8', errors='replace') as f:
            f.write(stderr)

    if error:
        return folder_name, false_results(), error

    print(f"--- stdout 前200字符 ---\n{stdout[:200]}\n--- 结束 ---")

    results = check_all_outputs(stdout)
    return folder_name, results, None

def main(root_dir="."):
    """
    遍历 root_dir 下的所有学生文件夹（以 _assignsubmission_file_ 结尾），逐一处理。
    """
    # 收集学生文件夹
    student_dirs = []
    for item in os.listdir(root_dir):
        full_path = os.path.join(root_dir, item)
        if os.path.isdir(full_path) and item.endswith("_assignsubmission_file_"):
            student_dirs.append(full_path)

    if not student_dirs:
        print("未找到任何学生文件夹（以 _assignsubmission_file_ 结尾的目录）")
        return

    # 处理每个学生
    results = []
    for stu_dir in student_dirs:
        res = process_student_folder(stu_dir)
        results.append(res)

    # 生成报告
    write_report(results)


if __name__ == "__main__":
    # 可在 config.py 中通过 STUDENT_ROOT_DIR 配置默认目录
    main(root_dir=STUDENT_ROOT_DIR)