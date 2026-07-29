#!/usr/bin/env python3
"""
配置验证工具
检查所有必要的配置项是否已正确设置

使用方法:
    python scripts/verify_config.py

检查内容:
    1. Python 环境
    2. 依赖包
    3. 数据库配置
    4. 邮件配置
    5. 安全密钥
    6. 目录权限
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))


def print_header(title):
    """打印标题"""
    print("\n" + "=" * 70)
    print(f"🔍 {title}")
    print("=" * 70)


def print_status(status, message, hint=""):
    """打印状态"""
    if status == "ok":
        print(f"  ✅ {message}")
    elif status == "warn":
        print(f"  ⚠️  {message}")
        if hint:
            print(f"     💡 {hint}")
    elif status == "error":
        print(f"  ❌ {message}")
        if hint:
            print(f"     💡 {hint}")
    elif status == "info":
        print(f"  ℹ️  {message}")


def check_python():
    """检查 Python 环境"""
    print_header("1. Python 环境检查")

    import platform

    version = platform.python_version()
    version_tuple = tuple(map(int, version.split(".")))

    if version_tuple >= (3, 9):
        print_status("ok", f"Python 版本: {version} (符合要求 >= 3.9)")
        return True
    else:
        print_status("error", f"Python 版本: {version} (需要 >= 3.9)")
        return False


def check_dependencies():
    """检查依赖包"""
    print_header("2. 依赖包检查")

    required = {
        "fastapi": "FastAPI",
        "uvicorn": "Uvicorn",
        "sqlalchemy": "SQLAlchemy",
        "asyncpg": "AsyncPG",
        "pydantic": "Pydantic",
        "pandas": "Pandas",
        "numpy": "NumPy",
        "talib": "TA-Lib",
        "akshare": "AKShare",
        "jose": "python-jose",
        "passlib": "passlib",
        "bcrypt": "bcrypt",
        "jinja2": "Jinja2",
        "apscheduler": "APScheduler",
        "aiosmtplib": "aiosmtplib",
    }

    all_ok = True
    for module, name in required.items():
        try:
            __import__(module)
            print_status("ok", f"{name:<20} 已安装")
        except ImportError:
            print_status("error", f"{name:<20} 未安装", f"pip install {module}")
            all_ok = False

    return all_ok


def check_env_file():
    """检查环境变量文件"""
    print_header("3. 环境变量文件检查")

    root = Path(__file__).parent.parent
    env_file = root / ".env"
    env_example = root / ".env.example"

    if env_file.exists():
        print_status("ok", f"找到 .env 文件: {env_file}")
    else:
        if env_example.exists():
            print_status("warn", "未找到 .env 文件", "运行: cp .env.example .env")
        else:
            print_status("error", "未找到 .env 和 .env.example 文件")
        return False

    return True


def check_database_config():
    """检查数据库配置"""
    print_header("4. 数据库配置检查")

    try:
        from app.config import settings

        if settings.DATABASE_URL:
            # 隐藏密码
            url = settings.DATABASE_URL
            if "@" in url:
                display_url = url.split("@")[0].split(":")[0] + ":***@" + url.split("@")[1]
            else:
                display_url = url[:30] + "..."
            print_status("ok", f"DATABASE_URL: {display_url}")
        else:
            print_status("error", "DATABASE_URL 未配置")
            return False

        if settings.REDIS_URL:
            print_status("ok", f"REDIS_URL: {settings.REDIS_URL}")
        else:
            print_status("warn", "REDIS_URL 未配置", "将使用默认值")

        return True
    except Exception as e:
        print_status("error", f"配置加载失败: {e}")
        return False


def check_email_config():
    """检查邮件配置"""
    print_header("5. 邮件配置检查")

    try:
        from app.config import settings

        checks = {
            "SMTP_HOST": settings.SMTP_HOST,
            "SMTP_PORT": settings.SMTP_PORT,
            "SMTP_USER": settings.SMTP_USER,
            "SMTP_PASSWORD": settings.SMTP_PASSWORD,
        }

        all_configured = True

        if checks["SMTP_HOST"]:
            print_status("ok", f"SMTP_HOST: {checks['SMTP_HOST']}")
        else:
            print_status("error", "SMTP_HOST 未配置")
            all_configured = False

        if checks["SMTP_PORT"]:
            print_status("ok", f"SMTP_PORT: {checks['SMTP_PORT']}")
        else:
            print_status("warn", "SMTP_PORT 未配置", "将使用默认 587")

        if checks["SMTP_USER"]:
            if "your" in checks["SMTP_USER"] or "example" in checks["SMTP_USER"]:
                print_status("warn", f"SMTP_USER: {checks['SMTP_USER']}", "请修改为真实邮箱地址")
                all_configured = False
            else:
                print_status("ok", f"SMTP_USER: {checks['SMTP_USER']}")
        else:
            print_status("error", "SMTP_USER 未配置", "请设置你的邮箱地址")
            all_configured = False

        if checks["SMTP_PASSWORD"]:
            if "your" in checks["SMTP_PASSWORD"] or len(checks["SMTP_PASSWORD"]) < 10:
                print_status("warn", "SMTP_PASSWORD 看起来是默认值或太短", "请设置为邮箱授权码")
                all_configured = False
            else:
                print_status("ok", "SMTP_PASSWORD: 已设置")
        else:
            print_status("error", "SMTP_PASSWORD 未配置", "请设置为邮箱授权码（不是登录密码）")
            all_configured = False

        return all_configured

    except Exception as e:
        print_status("error", f"配置加载失败: {e}")
        return False


def check_security_config():
    """检查安全配置"""
    print_header("6. 安全配置检查")

    try:
        from app.config import settings

        if settings.SECRET_KEY:
            if settings.SECRET_KEY == "your-secret-key-change-this-in-production":
                print_status("warn", "SECRET_KEY 使用默认值", "请修改为随机密钥: openssl rand -hex 32")
                return False
            elif len(settings.SECRET_KEY) < 32:
                print_status("warn", "SECRET_KEY 太短", "建议使用至少 32 字符的密钥")
                return False
            else:
                print_status("ok", "SECRET_KEY: 已设置（长度符合要求）")
                return True
        else:
            print_status("error", "SECRET_KEY 未配置")
            return False

    except Exception as e:
        print_status("error", f"配置加载失败: {e}")
        return False


def check_directories():
    """检查目录结构"""
    print_header("7. 目录结构检查")

    root = Path(__file__).parent.parent

    required_dirs = [
        ("backend/app", "后端代码"),
        ("frontend/src", "前端代码"),
        ("docs", "文档"),
        ("scripts", "脚本"),
    ]

    all_exist = True
    for dir_path, desc in required_dirs:
        full_path = root / dir_path
        if full_path.exists():
            print_status("ok", f"{desc:<15} {dir_path}/")
        else:
            print_status("error", f"{desc:<15} {dir_path}/ 不存在")
            all_exist = False

    return all_exist


def test_email_connection():
    """测试邮件连接"""
    print_header("8. 邮件连接测试")

    try:
        from app.config import settings
        from app.core.notifications.email_sender import EmailConfig, EmailSender

        if not all([settings.SMTP_HOST, settings.SMTP_USER, settings.SMTP_PASSWORD]):
            print_status("warn", "邮件配置不完整，跳过连接测试")
            return None

        print_status("info", "正在测试 SMTP 连接...")

        config = EmailConfig(
            smtp_host=settings.SMTP_HOST,
            smtp_port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
        )

        sender = EmailSender(config)

        import asyncio

        result = asyncio.run(sender.test_connection())

        if result:
            print_status("ok", "SMTP 连接测试成功！")
            return True
        else:
            print_status("error", "SMTP 连接测试失败", "请检查邮箱配置和网络连接")
            return False

    except Exception as e:
        print_status("error", f"测试失败: {e}")
        return False


def print_summary(results):
    """打印总结"""
    print("\n" + "=" * 70)
    print("📊 配置验证总结")
    print("=" * 70)

    total = len(results)
    passed = sum(1 for r in results.values() if r is True)
    failed = sum(1 for r in results.values() if r is False)
    skipped = sum(1 for r in results.values() if r is None)

    print(f"总检查项: {total}")
    print(f"通过: {passed} ✅")
    print(f"失败: {failed} ❌")
    if skipped > 0:
        print(f"跳过: {skipped} ⚠️")

    if passed == total:
        print("\n🎉 所有配置正确！系统已准备好运行。")
    elif passed >= total * 0.7:
        print("\n✅ 主要配置已完成，可以运行但建议修复警告项。")
    else:
        print("\n❌ 配置不完整，请根据上述提示修复后再运行。")

    print("\n" + "=" * 70)
    print("📖 下一步操作")
    print("=" * 70)

    if not results.get("env_file"):
        print("1. 创建 .env 文件:")
        print("   cp .env.example .env")
    elif not results.get("email"):
        print("1. 配置邮箱:")
        print("   编辑 .env 文件，设置 SMTP_USER 和 SMTP_PASSWORD")
    elif not results.get("security"):
        print("1. 配置安全密钥:")
        print("   编辑 .env 文件，设置 SECRET_KEY")
    else:
        print("1. 初始化数据库:")
        print("   python scripts/init_db.py")
        print("\n2. 启动服务:")
        print("   uvicorn backend.app.main:app --reload")
        print("\n3. 访问 API 文档:")
        print("   http://localhost:8000/docs")


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("🔧 股票数据分析平台 - 配置验证工具")
    print("=" * 70)
    print(f"项目路径: {Path(__file__).parent.parent}")
    print("=" * 70)

    results = {}

    # 运行所有检查
    results["python"] = check_python()
    results["dependencies"] = check_dependencies()
    results["env_file"] = check_env_file()
    results["database"] = check_database_config()
    results["email"] = check_email_config()
    results["security"] = check_security_config()
    results["directories"] = check_directories()

    # 邮件连接测试（可选）
    email_test = test_email_connection()
    if email_test is not None:
        results["email_connection"] = email_test

    # 打印总结
    print_summary(results)

    # 返回状态码
    failed_count = sum(1 for r in results.values() if r is False)
    return failed_count == 0


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n验证被中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n验证异常: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
