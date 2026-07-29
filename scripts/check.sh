#!/bin/bash
# 本地完整代码检查脚本
# 用法: bash scripts/check.sh  或  make check

set -e

echo "================================"
echo "开始本地代码质量检查..."
echo "================================"

echo ""
echo "[1/5] 检查代码格式化 (black)..."
venv/bin/black --check backend/

echo ""
echo "[2/5] 检查导入排序 (isort)..."
venv/bin/isort --check-only backend/ --settings-path=pyproject.toml

echo ""
echo "[3/5] 检查代码风格 (flake8)..."
venv/bin/flake8 backend/ --max-line-length=100 --extend-ignore=E203,W503

echo ""
echo "[4/5] 静态类型检查 (mypy)..."
venv/bin/mypy backend/ --config-file=pyproject.toml

echo ""
echo "[5/5] 运行单元测试 (pytest)..."
venv/bin/pytest backend/tests -v

echo ""
echo "================================"
echo "✅ 所有检查通过！可以提交/部署。"
echo "================================"
