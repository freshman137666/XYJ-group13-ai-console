# XYJ Group13 AI Console

这是一个独立于 `XYJ-group13-server` 和 `XYJ-group13-mobile` 的 AI 智能后台项目，用于课程项目中的“数据中台 / AI 运营分析后台”演示。

## 项目简介

当前版本主要提供 3 个页面：

- 运营总览
- 风险预警中心
- AI 分析助手

项目特点：

- 独立 Python 服务实现
- 只读连接现有 MySQL
- 不修改原有前端和后端代码
- 支持 mock 分析与真实大模型分析

## 功能说明

### 1. 运营总览

展示平台当前核心运营指标，例如：

- 今日订单
- 待接单
- 活跃骑手
- 投诉率
- 近 7 日订单趋势
- 订单状态分布

### 2. 风险预警中心

展示平台当前的运营风险，包括：

- 订单积压
- 长时间未流转订单
- 异常订单
- 骑手运力不足
- 投诉上升

### 3. AI 分析助手

支持围绕平台运营问题做智能分析，例如：

- 最近 7 天订单趋势如何？
- 当前最需要关注的运营风险是什么？
- 骑手活跃情况是否健康？
- 投诉问题主要集中在哪些方面？

## 本地运行

### 1. 创建虚拟环境并安装依赖

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置环境变量

复制一份模板配置：

```powershell
copy .env.example .env
```

然后根据你自己的环境修改 `.env`。

### 3. 启动项目

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8090
```

启动后访问：

```text
http://127.0.0.1:8090
```

## 队友如何拉取并运行

### 1. 拉取代码

```powershell
git clone https://github.com/freshman137666/XYJ-group13-ai-console
cd XYJ-group13-ai-console
```

### 2. 安装依赖

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 配置 `.env`

复制模板：

```powershell
copy .env.example .env
```

至少需要保证下面这些数据库配置正确：

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`

### 4. 启动服务

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8090
```

### 5. 打开页面

```text
http://127.0.0.1:8090
```

## AI 配置说明

### 1. 使用 mock 模式

如果只想先演示页面，不接真实模型，可以使用：

```env
AI_PROVIDER=mock
```

此时系统会使用本地规则分析和 mock 摘要。

### 2. 使用真实模型

如果要接真实大模型，需要配置：

```env
AI_PROVIDER=openai
AI_MODEL=你的模型名
AI_BASE_URL=你的接口根地址
AI_API_KEY=你的密钥
AI_TEMPERATURE=0.2
```

注意：

- `AI_BASE_URL` 要写 **接口根路径**
- 例如会自动拼接成：

```text
{AI_BASE_URL}/chat/completions
```

## 数据库说明

本项目是只读访问现有业务数据库，主要使用以下业务表：

- `delivery_orders`
- `delivery_traces`
- `delivery_proofs`
- `users`
- `driver_qualifications`
- `earning_records`
- `withdrawal_records`
- `order_reviews`
- `dispute_appeals`
- `notifications`

建议：

- 给 AI 控制台单独配置一个只读数据库账号
- 不要让本项目拥有写权限

## 注意事项

- 本项目不会修改 `XYJ-group13-server` 和 `XYJ-group13-mobile`
- `.env`、`.venv`、日志文件、截图文件不要提交到仓库
- 如果修改了 Python 代码、模板或样式，通常需要重启一次 `uvicorn`

## 当前状态

当前版本已经具备：

- 独立运行能力
- MySQL 只读接入
- 风险预警展示
- AI 分析页
- 真实模型接口接入能力

适合课程项目演示和后续继续扩展。
