# AI 对话应用

基于 FastAPI + DeepSeek API 的网页版 AI 助手，对话记录持久化到 SQLite。

## 功能

- 浏览器聊天界面，支持 Markdown 渲染
- 多轮对话：每次请求自动带上最近 20 条上下文
- 对话持久化：刷新页面、重启服务都不丢失
- 一键清空历史
- 统一的错误处理：模型异常时返回结构化提示，而不是白屏

## 技术栈

- 后端：FastAPI + SQLite
- 前端：原生 HTML / JavaScript + marked
- 模型：DeepSeek API

## 目录结构

- `app.py`：Web 服务与路由
- `db.py`：数据库操作
- `index.html`：前端页面
- `tests/`：pytest 测试
- `practice/`：Python 学习练习（基础语法到数据库）

## API 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/` | 返回聊天页面 |
| POST | `/chat` | 发送消息，返回 AI 回复 |
| GET | `/history` | 获取最近 20 条对话 |
| DELETE | `/history` | 清空所有对话 |
| GET | `/health` | 健康检查 |

## 本地运行

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 创建 `secret.py`，填入你的 key

```python
API_KEY = "你的 DeepSeek API Key"
```

> 注意：`secret.py` 已被 `.gitignore` 排除，不会出现在仓库中，必须自己创建。

3. 启动服务

```bash
uvicorn app:app --reload
```

4. 浏览器打开 http://127.0.0.1:8000

## 测试

```bash
pytest -v
```

覆盖 `db.py` 的增删查，使用临时数据库，不会影响本地数据。

## 工程实践

- **异常处理**：上游失败返回 502/503，前端根据 `res.ok` 给出提示
- **数据一致性**：只有模型成功返回后才写入数据库，失败不留脏数据
- **日志**：请求中间件记录方法/路径/状态码/耗时；模型调用单独打点
- **性能**：开启 WAL 与 `busy_timeout`，读写并发不阻塞

## 部署（Ubuntu 服务器）

### 1. 准备

- Ubuntu 22.04 服务器（2 核 2G）
- 安全组放行 8000 端口

### 2. 安装基础环境

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git
```

### 3. 拉取代码

```bash
git clone https://github.com/QiuQ446/ai-chat-app.git
cd ai-chat-app
```

### 4. 创建虚拟环境并安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 5. 配置密钥

创建 `secret.py`：

```python
API_KEY = "你的 DeepSeek API Key"
```

### 6. 后台启动

```bash
nohup uvicorn app:app --host 0.0.0.0 --port 8000 > app.log 2>&1 &
```

### 7. 验证

浏览器访问 `http://服务器公网IP:8000/health`，返回 `{"status":"ok"}` 即部署成功。