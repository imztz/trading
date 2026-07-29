# 股票数据分析平台 - 本地开发常用命令

.PHONY: install install-dev dev test check format lint migrate clean docker-build docker-up docker-down

# 安装生产依赖
install:
	venv/bin/pip install -r requirements.txt

# 安装开发依赖并配置 pre-commit
install-dev:
	venv/bin/pip install -r requirements.txt
	venv/bin/pip install pre-commit==3.6.0
	venv/bin/pre-commit install
	venv/bin/pre-commit install --hook-type pre-push
	@echo "开发环境配置完成，已安装 pre-commit 钩子"

# 启动本地开发环境（后端热重载）
dev:
	bash scripts/dev_start.sh

# 运行测试
 test:
	venv/bin/pytest backend/tests -v

# 运行测试并生成覆盖率报告
test-cov:
	venv/bin/pytest backend/tests --cov=backend --cov-report=html --cov-report=term

# 完整代码检查（CI 用）
check:
	bash scripts/check.sh

# 自动格式化代码
format:
	venv/bin/black backend/
	venv/bin/isort backend/

# 静态检查
lint:
	venv/bin/flake8 backend/ --max-line-length=100 --extend-ignore=E203,W503
	venv/bin/mypy backend/ --config-file=pyproject.toml

# 数据库迁移
migrate:
	alembic upgrade head

# 生成迁移文件（改完模型后执行）
migration:
	@read -p "请输入迁移描述: " desc; \
	alembic revision --autogenerate -m "$$desc"

# 清理缓存文件
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true

# Docker 相关
docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f web
