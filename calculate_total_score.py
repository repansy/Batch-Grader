"""根据 grading_report.xlsx 计算 10 分制总分。

规则：
1) 步骤2~步骤5共6列，每列正确记 1 分（通常为 "✅"）。
2) 错误信息为空，+2 分。
3) 人工修正报告为空，+2 分。

默认输入：grading_report.xlsx
默认输出：grading_report_scored.xlsx
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


# 列索引（1-based）
COL_STEP_START = 2   # 步骤2
COL_STEP_END = 7     # 三门课成绩从高到低
COL_ERROR = 8        # 错误信息
COL_MANUAL = 9       # 人工修正后的报告
COL_TOTAL = 10       # 最终得分


TRUE_MARKERS = {"✅", "是", "Y", "YES", "TRUE", "1", "对"}
EMPTY_LIKE = {"", "NONE", "N/A", "NA", "NULL", "无", "无错误", "无修正", "未修正"}


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def is_correct_step(value: Any) -> bool:
    text = normalize_text(value)
    if not text:
        return False
    upper = text.upper()
    return text in TRUE_MARKERS or upper in TRUE_MARKERS


def is_empty_report(value: Any) -> bool:
    text = normalize_text(value)
    if not text:
        return True
    return text.upper() in EMPTY_LIKE or text in EMPTY_LIKE


def calc_row_score(row_values: list[Any]) -> int:
    step_score = sum(1 for i in range(COL_STEP_START - 1, COL_STEP_END) if is_correct_step(row_values[i]))
    no_error_bonus = 2 if is_empty_report(row_values[COL_ERROR - 1]) else 0
    no_manual_bonus = 2 if is_empty_report(row_values[COL_MANUAL - 1]) else 0
    return step_score + no_error_bonus + no_manual_bonus


def process(input_path: Path, output_path: Path) -> None:
    wb = load_workbook(input_path)
    ws = wb.active

    if ws.max_column < COL_TOTAL:
        raise ValueError("表格列数不足，至少需要 10 列（包含“最终得分”列）。")

    for row_idx in range(2, ws.max_row + 1):
        row_values = [ws.cell(row=row_idx, column=col).value for col in range(1, ws.max_column + 1)]
        score = calc_row_score(row_values)
        ws.cell(row=row_idx, column=COL_TOTAL, value=score)

    wb.save(output_path)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="根据 grading_report.xlsx 计算最终得分（10分制）")
    parser.add_argument(
        "-i",
        "--input",
        default="grading_report.xlsx",
        help="输入 Excel 文件路径，默认 grading_report.xlsx",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="grading_report_scored.xlsx",
        help="输出 Excel 文件路径，默认 grading_report_scored.xlsx",
    )
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    input_file = Path(args.input)
    output_file = Path(args.output)

    if not input_file.exists():
        raise FileNotFoundError(f"未找到输入文件: {input_file}")

    process(input_file, output_file)
    print(f"计算完成: {output_file}")
