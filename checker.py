# checker.py
import ast
import re
from config import EXPECTED_SORTED, INPUT_STRING

STEP5_KEY_TO_FIELD = {
    "总分从高到低": "step5_1",
    "总分从低到高": "step5_2",
    "三门课成绩从高到低": "step5_3",
}
EXPECTED_ROWS = []
for _row in INPUT_STRING.split(";")[1:]:
    _name, _math, _english, _physics = _row.split(",")
    EXPECTED_ROWS.append((_name, int(_math), int(_english), int(_physics)))

# ---------- 工具函数 ----------
def extract_all_structures(text):
    """提取所有 Python 字面量结构（列表、字典），保持出现顺序。"""
    structures = []
    n = len(text)
    openers = {"[": "]", "{": "}"}
    i = 0
    while i < n:
        ch = text[i]
        if ch not in openers:
            i += 1
            continue
        start = i
        stack = [openers[ch]]
        quote = None
        escape = False
        i += 1
        while i < n and stack:
            c = text[i]
            if quote:
                if escape:
                    escape = False
                elif c == "\\":
                    escape = True
                elif c == quote:
                    quote = None
            else:
                if c in ("'", '"'):
                    quote = c
                elif c in openers:
                    stack.append(openers[c])
                elif stack and c == stack[-1]:
                    stack.pop()
            i += 1
        if not stack:
            candidate = text[start:i]
            try:
                obj = ast.literal_eval(candidate)
                if isinstance(obj, (list, dict)):
                    structures.append(obj)
            except Exception:
                pass
    return structures


def _expected_rows():
    return EXPECTED_ROWS


def _to_int(value):
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        return int(value.strip())
    raise ValueError("not int-like")


def false_results():
    return {f"step{i}": False for i in range(2, 5)} | {f"step5_{j}": False for j in range(1, 4)}

def extract_name_sequences(text):
    lines = text.splitlines()
    sequences = {}
    keywords = list(STEP5_KEY_TO_FIELD.keys())
    expected_name_set = set(EXPECTED_SORTED['总分从高到低'])

    def split_names(raw):
        tokens = re.split(r'[,\s，、\[\]\'"]+', raw.strip())
        tokens = [t for t in tokens if t]
        if len(tokens) == 8 and set(tokens) == expected_name_set:
            return tokens
        return None

    for i, line in enumerate(lines):
        for key in keywords:
            if key in line:   # 包含即可，不要求完全相等
                for j in range(i + 1, min(i + 4, len(lines))):
                    names = split_names(lines[j])
                    if names:
                        sequences[key] = names
                        break
                if key in sequences:
                    break

    # 从所有文本行中兜底提取可能的姓名序列
    candidate_sequences = []
    for line in lines:
        names = split_names(line)
        if names:
            candidate_sequences.append(names)

    # 如果仍有未找到的，尝试从列表结构中获取
    structures = extract_all_structures(text)
    candidate_lists = []
    for lst in structures:
        if isinstance(lst, list) and len(lst) == 8 and all(isinstance(x, str) for x in lst):
            if set(lst) == expected_name_set:
                candidate_lists.append(lst)
    candidate_sequences.extend(candidate_lists)

    # 先按“精确等于预期”补全
    for key in keywords:
        if key in sequences:
            continue
        expected = EXPECTED_SORTED.get(key, [])
        for cand in candidate_sequences:
            if cand == expected:
                sequences[key] = cand
                break

    # 仍缺失时，按出现顺序兜底映射
    remaining_keys = [k for k in keywords if k not in sequences]
    if remaining_keys:
        dedup = []
        seen = set()
        for seq in candidate_sequences:
            t = tuple(seq)
            if t not in seen:
                dedup.append(seq)
                seen.add(t)
        for i, key in enumerate(remaining_keys):
            if i < len(dedup):
                sequences[key] = dedup[i]
    return sequences

# ---------- 步骤2~4 的检查函数 ----------
def check_step2(struct):
    if not isinstance(struct, list):
        return False
    if len(struct) != 9:
        return False
    header = struct[0]
    if not isinstance(header, str):
        return False
    # 检查是否包含所有必要字段（允许乱码）
    required_fields = ['学生姓名', '高数成绩', '英语成绩', '大物成绩']
    if not all(field in header for field in required_fields):
        return False
    rows = []
    for item in struct[1:]:
        if not isinstance(item, str) or "," not in item:
            return False
        parts = [p.strip() for p in item.split(",")]
        if len(parts) != 4:
            return False
        try:
            rows.append((parts[0], int(parts[1]), int(parts[2]), int(parts[3])))
        except Exception:
            return False
    return rows == _expected_rows()

def check_step3(struct):
    if not isinstance(struct, list):
        return False
    if len(struct) != 9:
        return False
    header = struct[0]
    if not isinstance(header, list) or len(header) != 4:
        return False
    # 检查表头中是否包含所需字段（允许顺序不同）
    required_fields = ['学生姓名', '高数成绩', '英语成绩', '大物成绩']
    # 检查每个字段是否至少被一个表头项包含
    found = [False] * len(required_fields)
    for i, field in enumerate(required_fields):
        for h in header:
            if field in h:
                found[i] = True
                break
    if not all(found):
        return False
    rows = []
    for item in struct[1:]:
        if not isinstance(item, (list, tuple)) or len(item) != 4:
            return False
        try:
            rows.append((str(item[0]).strip(), _to_int(item[1]), _to_int(item[2]), _to_int(item[3])))
        except Exception:
            return False
    return rows == _expected_rows()


def check_step4(struct):
    """检查步骤4：字典列表，每个字典包含学生姓名和整数成绩"""
    if not isinstance(struct, list):
        return False
    if len(struct) != 8:
        return False
    for item in struct:
        if not isinstance(item, dict):
            return False
        required = {'学生姓名', '高数成绩', '英语成绩', '大物成绩'}
        if not required.issubset(set(item.keys())):
            return False
    rows = []
    for item in struct:
        try:
            rows.append((
                str(item['学生姓名']).strip(),
                _to_int(item['高数成绩']),
                _to_int(item['英语成绩']),
                _to_int(item['大物成绩']),
            ))
        except Exception:
            return False
    return rows == _expected_rows()

# ---------- 主检查函数 ----------
def check_all_outputs(output):
    """
    返回字典：
    {
        'step2': bool,
        'step3': bool,
        'step4': bool,
        'step5_1': bool,   # 总分从高到低
        'step5_2': bool,   # 总分从低到高
        'step5_3': bool    # 三门课成绩从高到低
    }
    """
    if not output:
        return false_results()

    # 提取所有结构
    structures = extract_all_structures(output)

    step2_ok = any(check_step2(s) for s in structures)
    step3_ok = any(check_step3(s) for s in structures)
    step4_ok = any(check_step4(s) for s in structures)

    # 提取排序结果
    name_sequences = extract_name_sequences(output)

    # 计算排序结果正确性
    step5_results = {}
    for key, field in STEP5_KEY_TO_FIELD.items():
        expected = EXPECTED_SORTED.get(key, [])
        actual = name_sequences.get(key, [])
        step5_results[field] = (actual == expected)

    return {
        'step2': step2_ok,
        'step3': step3_ok,
        'step4': step4_ok,
        'step5_1': step5_results.get('step5_1', False),
        'step5_2': step5_results.get('step5_2', False),
        'step5_3': step5_results.get('step5_3', False)
    }