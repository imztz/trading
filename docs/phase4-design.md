# Phase 4: 用户系统与完善设计文档

## 一、概述

### 1.1 目标
完善用户认证系统，优化前端体验，提升性能，增加测试覆盖，准备生产部署。

### 1.2 核心功能
- 🔐 **JWT 用户认证**：登录、注册、Token刷新
- 🎨 **前端完善**：登录/注册页面、路由守卫、状态管理
- ⚡ **性能优化**：Redis缓存、数据库查询优化
- 🧪 **测试覆盖**：单元测试、集成测试
- 🚀 **部署准备**：Docker配置、部署脚本

### 1.3 技术选型
- **认证**: JWT (python-jose)
- **密码**: bcrypt
- **前端状态**: Pinia
- **缓存**: Redis
- **测试**: pytest + pytest-asyncio
- **部署**: Docker + Docker Compose

---

## 二、JWT 用户认证

### 2.1 认证流程

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   用户登录   │────▶│  验证密码   │────▶│  生成JWT    │
│  (邮箱/密码) │     │  (bcrypt)   │     │  (access/   │
└─────────────┘     └─────────────┘     │   refresh)  │
                                          └──────┬──────┘
                                                 │
┌─────────────┐     ┌─────────────┐     ┌──────▼──────┐
│  访问受保护  │◀────│  验证Token  │◀────│  返回Token  │
│   资源      │     │  (JWT解码)  │     │             │
└─────────────┘     └─────────────┘     └─────────────┘
```

### 2.2 Token 设计

**Access Token**:
- 有效期: 15分钟
- 包含: user_id, email, is_admin
- 用于: API 请求认证

**Refresh Token**:
- 有效期: 7天
- 包含: user_id, token_id
- 用于: 刷新 Access Token
- 存储: 数据库 (支持撤销)

### 2.3 安全中间件

```python
async def get_current_user(token: str = Depends(oauth2_scheme)):
    """验证 JWT Token 并返回当前用户"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = await get_user_by_id(user_id)
    if user is None:
        raise credentials_exception
    return user
```

---

## 三、前端完善

### 3.1 页面清单

| 页面 | 功能 | 状态 |
|------|------|------|
| Login.vue | 登录表单 | 已有基础 |
| Register.vue | 注册表单 | 已有基础 |
| StockList.vue | 股票列表 | 已有基础 |
| StockAnalysis.vue | 股票分析 | 已有基础 |
| Subscriptions.vue | 订阅管理 | 已有基础 |
| Profile.vue | 个人中心 | 待完善 |

### 3.2 路由守卫

```javascript
// 需要登录的路由
const routes = [
  {
    path: '/stocks',
    component: StockList,
    meta: { requiresAuth: true }
  }
]

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else {
    next()
  }
})
```

### 3.3 Pinia Store

```typescript
// stores/user.js
export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token'),
    userInfo: null,
    isLoggedIn: false,
  }),

  actions: {
    async login(credentials) {
      const res = await api.post('/auth/login', credentials)
      this.token = res.data.access_token
      this.userInfo = res.data.user
      this.isLoggedIn = true
      localStorage.setItem('token', this.token)
    },

    logout() {
      this.token = null
      this.userInfo = null
      this.isLoggedIn = false
      localStorage.removeItem('token')
    }
  }
})
```

---

## 四、性能优化

### 4.1 Redis 缓存策略

| 数据类型 | 缓存键 | TTL | 说明 |
|----------|--------|-----|------|
| 股票列表 | `stocks:list:{page}` | 5分钟 | 热门股票列表 |
| 股票详情 | `stock:{code}` | 1分钟 | 单只股票信息 |
| K线数据 | `kline:{code}:{period}` | 1分钟 | 实时行情数据 |
| 技术指标 | `indicators:{code}` | 5分钟 | 计算结果缓存 |
| AI分析 | `ai:{code}:{date}` | 1小时 | AI分析结果 |
| 新闻 | `news:{code}` | 30分钟 | 股票新闻 |
| 用户Token | `token:{user_id}` | 7天 | JWT刷新令牌 |

### 4.2 数据库优化

**索引优化**:
```sql
-- 股票代码索引
CREATE INDEX idx_stocks_code ON stocks(code);

-- 日K数据复合索引
CREATE INDEX idx_daily_code_date ON stock_daily_data(stock_code, trade_date);

-- 用户邮箱索引
CREATE INDEX idx_users_email ON users(email);

-- 订阅用户索引
CREATE INDEX idx_subscriptions_user ON subscriptions(user_id);
```

**查询优化**:
- 使用 select_related 减少查询次数
- 分页查询限制返回条数
- 异步查询避免阻塞

### 4.3 API 响应缓存

```python
from fastapi import Request, Response
from fastapi_cache import FastAPICache
from fastapi_cache.decorator import cache

@app.get("/api/v1/stocks")
@cache(expire=300)  # 缓存5分钟
async def get_stocks():
    return await stock_service.get_all()
```

---

## 五、测试覆盖

### 5.1 测试结构

```
backend/tests/
├── conftest.py           # 测试配置和fixture
├── test_auth.py          # 认证测试
├── test_stocks.py        # 股票API测试
├── test_analysis.py      # 分析服务测试
├── test_email.py         # 邮件服务测试
├── test_notifications.py # 推送服务测试
└── integration/          # 集成测试
    └── test_full_flow.py
```

### 5.2 测试用例

**认证测试**:
- 用户注册（成功/失败）
- 用户登录（成功/失败/密码错误）
- Token生成和验证
- Token刷新
- 权限验证

**股票API测试**:
- 股票列表查询
- 股票详情查询
- K线数据查询
- 搜索结果验证

**分析服务测试**:
- 指标计算正确性
- AI分析生成
- 趋势分析

**邮件服务测试**:
- SMTP连接
- 邮件发送（mock）
- 重试机制
- 模板渲染

### 5.3 测试覆盖率目标

| 模块 | 目标覆盖率 |
|------|-----------|
| services/ | > 80% |
| api/ | > 70% |
| core/ | > 60% |
| 整体 | > 70% |

---

## 六、部署准备

### 6.1 Docker 配置

**Dockerfile**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY backend/ ./backend/

# 运行
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml**:
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/stock_db
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=stock_db

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

### 6.2 部署脚本

**deploy.sh**:
```bash
#!/bin/bash

# 构建镜像
docker-compose build

# 运行迁移
docker-compose run web alembic upgrade head

# 启动服务
docker-compose up -d

echo "部署完成！"
```

### 6.3 环境变量

**生产环境配置**:
```bash
# 数据库
DATABASE_URL=postgresql://user:pass@db:5432/stock_db
REDIS_URL=redis://redis:6379/0

# 安全
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=15

# 邮件
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your@qq.com
SMTP_PASSWORD=your_auth_code

# 日志
LOG_LEVEL=INFO
```

---

## 七、任务清单

### 7.1 JWT 认证 (4小时)
- [ ] 密码哈希工具 (bcrypt)
- [ ] JWT Token 生成和验证
- [ ] 登录/注册 API
- [ ] Token 刷新 API
- [ ] 认证中间件

### 7.2 前端完善 (4小时)
- [ ] Pinia Store 配置
- [ ] 登录/注册页面完善
- [ ] 路由守卫实现
- [ ] 个人中心页面
- [ ] API 错误处理

### 7.3 性能优化 (3小时)
- [ ] Redis 缓存工具
- [ ] 股票数据缓存
- [ ] 指标计算缓存
- [ ] API 响应缓存装饰器

### 7.4 测试覆盖 (4小时)
- [ ] 测试配置 (conftest.py)
- [ ] 认证测试
- [ ] 股票API测试
- [ ] 邮件服务测试
- [ ] 集成测试

### 7.5 部署准备 (2小时)
- [ ] Dockerfile
- [ ] docker-compose.yml
- [ ] 部署脚本
- [ ] 生产环境配置
- [ ] README 完善

**总计**: 17小时 (2-3天)

---

## 八、下一步

完成 Phase 4 后，项目将具备：
- ✅ 完整的用户认证系统
- ✅ 可用的前端界面
- ✅ 合理的性能优化
- ✅ 基本的测试覆盖
- ✅ 生产部署能力

**预计总代码量**: 8000+ 行
**预计总文件数**: 70+ 个

---

*设计日期: 2026-07-27*
*版本: v1.0*
