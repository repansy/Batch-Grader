# 批量批改系统

用于批量执行学生作业并自动生成评分结果（含 10 分制总分计算）。

## 核心能力
- 自动识别学生目录（目录名以 `_assignsubmission_file_` 结尾）
- 自动查找 `.py`，必要时从 `.zip/.rar` 中提取
- 运行学生代码并注入统一输入字符串
- 对步骤2~5进行结果检查
- 生成评分报告并支持总分换算

## 快速开始
1. 把学生文件夹放到同一个父目录下。
2. 在 `config.py` 中设置：
   - `INPUT_STRING`
   - `STUDENT_ROOT_DIR`
3. 执行批改：

```bash
python main.py
```

4. 如需按 10 分制写入最终成绩（基于 `grading_report.xlsx`）：

```bash
python calculate_total_score.py
```

## 总分计算规则（10分）
- 6 个输出项（步骤2、步骤3、步骤4、总分从高到低、总分从低到高、三门课成绩从高到低）每项 1 分，共 6 分
- `错误信息` 为空：+2 分
- `人工修正后的报告` 为空：+2 分

脚本 `calculate_total_score.py` 默认：
- 输入：`grading_report.xlsx`
- 输出：`grading_report_scored.xlsx`

可自定义输入输出：

```bash
python calculate_total_score.py -i grading_report.xlsx -o grading_report_scored.xlsx
```

## 项目结构
- `main.py`：主流程（遍历、运行、汇总、写报告）
- `runner.py`：执行学生代码，处理超时与输出解码
- `checker.py`：评分核心（步骤2~5判定）
- `utils.py`：查找/解压学生提交文件
- `reporter.py`：CSV 报告输出
- `calculate_total_score.py`：按规则计算 10 分制总分
- `config.py`：集中配置项

## 输出文件
- `grading_report.csv`：主评分结果（CSV）
- `grading_report.xlsx`：人工整理或导出的评分表（如使用）
- `grading_report_scored.xlsx`：写入最终得分后的表
- `debug_outputs/*_stdout.txt`：每位学生标准输出
- `debug_outputs/*_stderr.txt`：有错误时的标准错误

## 维护说明

### 1. 系统流程（从入口到报告）
1. `main.py`
   - 遍历 `STUDENT_ROOT_DIR` 下所有 `_assignsubmission_file_` 目录。
   - 每个目录调用 `process_student_folder()`。
2. `utils.py`
   - `ensure_py_file()` 查找可运行 `.py`。
   - 若没有 `.py`，尝试解压 `.zip/.rar` 再查找。
3. `runner.py`
   - 调用 `subprocess.run()` 执行学生脚本。
   - 注入 `INPUT_STRING`，捕获 `stdout/stderr`，处理超时。
4. `checker.py`
   - 从 `stdout` 提取结构化结果并评分：
     - `step2`：字符串列表
     - `step3`：嵌套列表
     - `step4`：字典列表
     - `step5_1/2/3`：三个排序结果
5. `reporter.py`
   - 写入 `grading_report.csv`。

### 2. 关键设计点

#### 2.1 误判防护（checker）
- 使用括号平衡扫描提取 `[]/{}`，避免简单正则导致的截断。
- 步骤2~4按“数据内容”比对，而不是只检查外形。
- 排序结果提取有多级兜底：关键词后扫描、全文扫描、结构化列表兜底。

#### 2.2 统一失败结果
- `checker.false_results()` 统一构造失败字典。
- `main.py` 在“文件缺失/运行异常”时直接复用，减少重复代码。

#### 2.3 配置集中化
- 核心配置放在 `config.py`：
  - `INPUT_STRING`
  - `EXPECTED_SORTED`（由函数自动生成）
  - `STUDENT_ROOT_DIR`

### 3. 常见维护任务

#### 任务A：更换作业数据
1. 修改 `config.py` 的 `INPUT_STRING`。
2. 使用自动生成的 `EXPECTED_SORTED`。
3. 运行 `python main.py` 抽样核对结果。

#### 任务B：放宽/收紧评分规则
主要修改 `checker.py`：
- `check_step2/3/4()`：格式与内容判定规则
- `extract_name_sequences()`：排序名单提取容错规则

建议每次改动后至少抽样 5~10 份不同风格输出验证。

#### 任务C：新增评分步骤
1. `checker.py`：新增判定函数与返回字段
2. `main.py`：同步失败字典字段（如有新增）
3. `reporter.py`：新增报表列

### 4. 调试方法

#### 快速定位单个学生
1. 打开 `debug_outputs/<学生目录>_stdout.txt`。
2. 按以下顺序排查：
   - `extract_all_structures` 是否提取到结构
   - `check_step*` 是否命中
   - `extract_name_sequences` 是否提取到排序名单

#### 运行时错误优先排查
- `stderr` 不为空：优先看学生代码异常
- `error` 字段不为空：优先看超时、退出码、编码问题

### 5. 已知边界
- 学生输出若不是 Python 字面量（自定义文本），结构提取可能失败。
- 学生改动了题目数据时，步骤5可能为 `False`（通常是真实错误）。
- `.rar` 解压依赖 WinRAR 路径，路径变化需调整 `utils.py`。

### 6. 后续优化建议
- 给 `checker.py` 增加单元测试（正确/错误样例）。
- 支持命令行参数覆盖 `root_dir`、`timeout`。
- 增加 `debug_outputs` 开关，减少大批量时磁盘占用。