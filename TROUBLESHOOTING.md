# 常见问题排查

## 1. `OPENAI_API_KEY is empty`

请确认已经执行：

```bash
cp .env.example .env
```

并在 `.env` 中填入真实 API Key。

## 2. API 访问超时

可能是网络问题或 API 网关限制。可以：

1. 重试脚本。
2. 检查 `OPENAI_BASE_URL` 是否正确。
3. 使用 `output_examples/` 中的示例结果继续课堂练习。

## 3. Python 版本错误

建议使用 Python 3.10 或更高版本。

```bash
python --version
```

## 4. Windows 虚拟环境激活失败

使用 PowerShell：

```powershell
venv\Scripts\activate
```

如果被执行策略阻止，可以临时执行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## 5. 没有找到评测结果

请先运行：

```bash
python scripts/02_run_evaluation.py
```

再运行：

```bash
python scripts/03_analyze_report.py
```

## 6. 课堂兜底路径

如果任何环境问题无法现场解决，请直接打开：

```text
output_examples/eval_report.example.md
failure_cases/case_03_hallucination.md
```

继续完成报告解读和根因分析练习。
