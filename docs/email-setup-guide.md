# 邮箱配置指南

本文档说明如何配置 QQ邮箱 或 163邮箱 用于发送股票晨报。

---

## 一、QQ邮箱配置

### 1.1 开启 SMTP 服务

1. 登录 QQ邮箱网页版：https://mail.qq.com
2. 点击顶部 **设置** → **账户**
3. 找到 **POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务**
4. 开启 **IMAP/SMTP服务**

![QQ邮箱设置位置](https://mail.qq.com/cgi-bin/frame_html?sid=)

### 1.2 获取授权码

1. 开启服务后，点击 **生成授权码**
2. 按提示发送短信验证
3. 获得 **16位授权码**（例如：`abcdxyz123456789`）

⚠️ **重要提示**:
- 授权码 **不是** QQ密码
- 授权码只显示一次，请妥善保存
- 如果丢失，需要重新生成

### 1.3 配置环境变量

编辑 `.env` 文件：

```bash
# 邮件配置 - QQ邮箱
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_qq_number@qq.com
SMTP_PASSWORD=your_16_digit_authorization_code
EMAIL_FROM_NAME=股票晨报
```

示例：
```bash
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=123456789@qq.com
SMTP_PASSWORD=abcdefghijklmnop
EMAIL_FROM_NAME=股票晨报
```

### 1.4 测试配置

```bash
cd /Users/zhaotianze/pythonProjects/cc_test
source venv/bin/activate
python scripts/test_email.py --test-connection
python scripts/test_email.py --simple --email your_qq@qq.com
```

---

## 二、163邮箱配置

### 2.1 开启 SMTP 服务

1. 登录 163邮箱网页版：https://mail.163.com
2. 点击顶部 **设置** → **POP3/SMTP/IMAP**
3. 开启 **SMTP服务**

### 2.2 获取授权码

1. 点击 **客户端授权密码**
2. 按提示验证身份
3. 获得 **授权码**（通常是16位）

### 2.3 配置环境变量

编辑 `.env` 文件：

```bash
# 邮件配置 - 163邮箱
SMTP_HOST=smtp.163.com
SMTP_PORT=587
SMTP_USER=your_email@163.com
SMTP_PASSWORD=your_authorization_code
EMAIL_FROM_NAME=股票晨报
```

### 2.4 测试配置

```bash
python scripts/test_email.py --test-connection
python scripts/test_email.py --simple --email your_email@163.com
```

---

## 三、常见问题

### 3.1 连接失败

**错误信息**:
```
SMTP 连接测试失败
```

**解决方案**:
1. 检查网络连接
2. 确认 SMTP 服务器地址正确
3. 确认端口正确（QQ/163都是587）
4. 检查防火墙设置

### 3.2 认证失败

**错误信息**:
```
Authentication failed
```

**解决方案**:
1. 确认使用的是**授权码**而非登录密码
2. 重新生成授权码
3. 检查邮箱账号是否正确

### 3.3 邮件进入垃圾箱

**问题**: 发送成功但收件人找不到邮件

**解决方案**:
1. 检查垃圾箱
2. 将发件人添加到白名单
3. 修改邮件主题，避免敏感词
4. 确保 `EMAIL_FROM_NAME` 设置合理

### 3.4 发送频率限制

**错误信息**:
```
Rate limit exceeded
```

**说明**:
- QQ邮箱：每天最多发送约 100 封
- 163邮箱：每天最多发送约 50 封

**解决方案**:
1. 减少发送频率
2. 使用多个邮箱轮换
3. 考虑使用专业邮件服务（SendGrid/AWS SES）

---

## 四、高级配置

### 4.1 使用多个邮箱

如需使用多个邮箱轮换发送，可以在代码中配置：

```python
from backend.app.core.notifications.email_sender import EmailSender, EmailConfig

# 创建多个发送器
senders = [
    EmailSender(EmailConfig(
        smtp_host="smtp.qq.com",
        smtp_port=587,
        username="qq1@qq.com",
        password="auth_code_1",
    )),
    EmailSender(EmailConfig(
        smtp_host="smtp.qq.com",
        smtp_port=587,
        username="qq2@qq.com",
        password="auth_code_2",
    )),
]

# 轮换使用
sender = senders[random.randint(0, len(senders) - 1)]
```

### 4.2 使用 SSL 端口

如需使用 SSL 加密（端口465）：

```python
EmailConfig(
    smtp_host="smtp.qq.com",
    smtp_port=465,  # SSL端口
    username="your@qq.com",
    password="your_auth_code",
    use_tls=False,  # SSL模式下设为False
)
```

⚠️ 注意：QQ/163 的 465 端口使用 SSL，不是 TLS

### 4.3 企业邮箱配置

如果使用企业邮箱，配置类似：

```bash
# 腾讯企业邮
SMTP_HOST=smtp.exmail.qq.com
SMTP_PORT=587

# 阿里企业邮
SMTP_HOST=smtp.mxhichina.com
SMTP_PORT=587

# 网易企业邮
SMTP_HOST=smtp.qiye.163.com
SMTP_PORT=587
```

---

## 五、安全配置

### 5.1 保护授权码

1. **不要**将授权码提交到 Git
2. 使用 `.env` 文件并在 `.gitignore` 中忽略
3. 定期更换授权码
4. 生产环境使用环境变量而非配置文件

### 5.2 最小权限原则

1. 为应用创建专用邮箱账号
2. 不要暴露个人邮箱
3. 定期检查发送日志

---

## 六、测试命令速查

```bash
# 激活虚拟环境
source venv/bin/activate

# 测试 SMTP 连接
python scripts/test_email.py --test-connection

# 发送简单测试邮件
python scripts/test_email.py --simple --email your@qq.com

# 生成并发送完整晨报
python scripts/test_email.py --full-report --email your@qq.com --user-id 1

# 初始化数据库
python scripts/test_email.py --init-db
```

---

## 七、联系支持

如遇到无法解决的问题：

1. 检查 QQ邮箱帮助中心：https://service.mail.qq.com/
2. 检查 163邮箱帮助中心：https://help.mail.163.com/
3. 查看应用日志：`tail -f logs/app.log`

---

*最后更新: 2026-07-27*
