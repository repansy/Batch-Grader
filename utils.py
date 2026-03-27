# utils.py
"""通用工具：解压、查找文件、临时目录等"""

import os
import zipfile
import tempfile
import shutil
import subprocess
from pathlib import Path
from config import SUPPORTED_ARCHIVES
# import rarfile

def extract_archive(archive_path, dest_dir):
    """
    解压 zip 或 rar 文件到 dest_dir。
    返回 True 表示成功，False 失败。
    """
    ext = os.path.splitext(archive_path)[1].lower()
    try:
        if ext == '.zip':
            with zipfile.ZipFile(archive_path, 'r') as zf:
                zf.extractall(dest_dir)
            return True
        elif ext == '.rar':
            return extract_with_winrar(archive_path, dest_dir)
        else:
            return False
    except Exception as e:
        print(f"解压失败 {archive_path}: {e}")
        return False

def extract_with_winrar(archive_path, dest_dir):
    """
    使用 WinRAR 解压 .rar 文件到 dest_dir。
    优先使用 rar.exe，若没有则使用 WinRAR.exe（加 -ibck 后台运行）。
    返回 True 成功，False 失败。
    """
    rar_exe, winrar_exe = "C:\\Program Files\\WinRAR\\UnRAR.exe", "C:\\Program Files\\WinRAR\\WinRAR.exe"
    rar_exists = os.path.exists(rar_exe)
    winrar_exists = os.path.exists(winrar_exe)
    if not rar_exists and not winrar_exists:
        print("未找到 WinRAR 或 rar.exe，无法解压 .rar")
        return False

    # 确保目标目录存在
    os.makedirs(dest_dir, exist_ok=True)

    if rar_exists:
        # 使用 rar.exe 命令行
        # 语法: rar.exe x <archive> <dest_dir>
        cmd = [rar_exe, "x", archive_path, dest_dir]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if result.returncode == 0:
                return True
            else:
                print(f"rar.exe 解压失败，返回码 {result.returncode}: {result.stderr}")
                return False
        except Exception as e:
            print(f"调用 rar.exe 异常: {e}")
            return False
    else:
        # 使用 WinRAR.exe 命令行（图形界面版本）
        # 常用参数: x 解压, -ibck 后台运行, -y 自动覆盖, -o+ 覆盖已有文件
        # 注意：WinRAR.exe 解压时需要指定目标目录，用 -o<dir> 格式
        # 但 WinRAR.exe 的参数格式与 rar.exe 略有不同，通常：
        # WinRAR.exe x -ibck -y <archive> <dest_dir>
        cmd = [winrar_exe, "x", "-ibck", "-y", archive_path, dest_dir]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if result.returncode == 0:
                # 检查目标目录是否有文件
                if any(os.listdir(dest_dir)):
                    return True
                else:
                    print(f"WinRAR.exe 返回成功，但 {dest_dir} 为空，可能解压失败")
                    return False
            else:
                print(f"WinRAR.exe 解压失败，返回码 {result.returncode}: {result.stderr}")
                return False
        except Exception as e:
            print(f"调用 WinRAR.exe 异常: {e}")
            return False
    

def find_py_file_in_folder(folder):
    """
    在文件夹内查找 .py 文件。
    返回第一个找到的 .py 文件路径，若没有则返回 None。
    如果文件夹内没有 .py 但存在压缩文件，则解压到临时目录并查找。
    """
    folder_path = Path(folder)
    py_files = list(folder_path.glob("*.py"))
    if py_files:
        return py_files[0]

    # 查找压缩文件
    archives = []
    for ext in SUPPORTED_ARCHIVES:
        archives.extend(folder_path.glob(f"*{ext}"))
    if not archives:
        return None

    # 解压到临时目录，查找 .py
    with tempfile.TemporaryDirectory() as tmpdir:
        for arch in archives:
            if extract_archive(str(arch), tmpdir):
                tmp_py_files = list(Path(tmpdir).glob("**/*.py"))
                if tmp_py_files:
                    # 注意：返回的是临时目录中的文件，调用者需复制出来或直接使用，但临时目录会在 with 块结束时删除
                    # 这里采用复制到永久位置的方式
                    py_file = tmp_py_files[0]
                    # 复制到原文件夹中，方便后续运行
                    target = folder_path / py_file.name
                    shutil.copy2(py_file, target)
                    return target
    return None


def ensure_py_file(student_folder):
    """
    确保学生文件夹内有一个可运行的 .py 文件。
    返回 .py 文件路径，若找不到则返回 None。
    """
    py_path = find_py_file_in_folder(student_folder)
    if py_path and py_path.exists():
        return py_path
    return None