#!/bin/bash
# 本地开发环境一键启动脚本
# 用法: bash scripts/dev_start.sh  或  make dev

set -e

echo "================================"
echo "启动本地开发环境..."
echo "================================"

# 加载开发环境变量
if [ -f .env.dev ]; then
    echo "加载 .env.dev 到 .env"
    cp .env.dev .env
    # 将 .env 导出为当前 shell 环境变量，供 backend 目录下的 alembic 使用
    set -a
    source .env
    set +a
else
    echo "⚠️  .env.dev 不存在，请复制 .env.example 创建"
    exit 1
fi

# 检查 PostgreSQL
if pg_isready -q; then
    echo "✅ PostgreSQL 已启动"
else
    echo "⚠️  PostgreSQL 未启动，尝试启动..."
    if command -v brew &> /dev/null; then
        brew services start postgresql@14 || true
    elif command -v systemctl &> /dev/null; then
        sudo systemctl start postgresql || true
    fi
    sleep 2
    pg_isready -q || echo "⚠️  请手动启动 PostgreSQL"
fi

# 检查 Redis
if redis-cli ping >/dev/null 2>&1; then
    echo "✅ Redis 已启动"
else
    echo "⚠️  Redis 未启动，尝试启动..."
    if command -v brew &> /dev/null; then
        brew services start redis || true
    elif command -v systemctl &> /dev/null; then
        sudo systemctl start redis-server || true
    fi
    sleep 1
    redis-cli ping >/dev/null 2>&1 || echo "⚠️  请手动启动 Redis"
fi

# 数据库迁移
echo ""
echo "执行数据库迁移..."
(cd backend && ../venv/bin/alembic upgrade head)

# 初始化基础数据（如果脚本存在）
if [ -f scripts/init_db.py ]; then
    echo ""
    echo "初始化基础数据..."
    PYTHONPATH=backend venv/bin/python scripts/init_db.py
fi

echo ""
echo "================================"
echo "启动后端服务 (热重载模式)..."
echo "API 地址: http://localhost:8000"
echo "文档地址: http://localhost:8000/docs"
echo "================================"

PYTHONPATH=backend venv/bin/uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
