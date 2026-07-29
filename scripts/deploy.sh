#!/bin/bash
# 股票数据分析平台 - 生产环境部署脚本
# 在目标电脑上执行

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=============================================="
echo "股票数据分析平台 - 生产环境部署脚本"
echo "=============================================="
echo ""

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker 未安装${NC}"
    exit 1
fi

if ! docker compose version &> /dev/null; then
    echo -e "${RED}错误: Docker Compose 插件未安装${NC}"
    exit 1
fi

echo -e "${GREEN}Docker 环境检查通过${NC}"
echo ""

# 检查 .env.prod
if [ ! -f ".env.prod" ]; then
    echo -e "${YELLOW}警告: .env.prod 文件不存在${NC}"
    echo "请复制 .env.example 为 .env.prod 并填写生产配置"
    echo ""
    echo "cp .env.example .env.prod"
    echo ""
    exit 1
fi

# 加载生产环境变量
cp .env.prod .env
echo -e "${GREEN}.env.prod 已加载${NC}"
echo ""

# 拉取最新代码（可选）
read -p "是否拉取最新代码? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "拉取最新代码..."
    git pull origin main
    echo ""
fi

# 停止旧服务
echo "停止旧服务..."
docker compose down

# 构建并启动
echo ""
echo "构建并启动 Docker 容器..."
docker compose up -d --build

# 等待数据库就绪
echo ""
echo "等待数据库就绪..."
sleep 5

# 执行数据库迁移
echo ""
echo "执行数据库迁移..."
docker compose exec web alembic upgrade head

# 健康检查
echo ""
echo "健康检查..."
sleep 3
if curl -f http://localhost:8000/health >/dev/null 2>&1; then
    echo -e "${GREEN}✅ 服务健康检查通过${NC}"
else
    echo -e "${RED}⚠️ 健康检查失败，请查看日志: docker compose logs -f web${NC}"
    exit 1
fi

echo ""
echo "=============================================="
echo -e "${GREEN}部署完成！${NC}"
echo "=============================================="
echo ""
echo "服务地址:"
echo "  - API: http://localhost:8000"
echo "  - 文档: http://localhost:8000/docs"
echo ""
echo "查看日志:"
echo "  docker compose logs -f web"
echo ""
echo "停止服务:"
echo "  docker compose down"
echo ""
