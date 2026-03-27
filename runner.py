# runner.py
import subprocess
import sys
import os
from config import INPUT_STRING, TIMEOUT

def run_student_code(py_path, timeout=TIMEOUT):
    """
    运行学生 Python 文件，返回 (stdout, stderr, error_msg)
    """
    try:
        # 输入字符串用 GBK 编码（Windows 控制台默认）
        input_bytes = INPUT_STRING.encode('gbk')
        # 使用 subprocess.run，捕获二进制输出
        result = subprocess.run(
            [sys.executable, str(py_path)],
            input=input_bytes,
            capture_output=True,
            timeout=timeout
        )
        # 解码输出（尝试多种编码）
        stdout = _decode_output(result.stdout)
        stderr = _decode_output(result.stderr)

        # 记录退出码
        if result.returncode != 0:
            error_msg = f"进程退出码 {result.returncode}"
            if stderr:
                error_msg += f": {stderr[:200]}"
            return stdout, stderr, error_msg
        return stdout, stderr, None

    except subprocess.TimeoutExpired:
        return "", "", f"运行超时（>{timeout}秒）"
    except Exception as e:
        return "", "", str(e)

def _decode_output(data):
    """尝试多种编码解码字节，返回字符串"""
    if not data:
        return ""
    for encoding in ['gbk', 'utf-8', 'cp936']:
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    # 全部失败，用替换方式兜底
    return data.decode('utf-8', errors='replace')