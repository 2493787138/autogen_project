# autogen_project

多 Agent 对话助手，用通义千问做推理。用户提问后，由路由模型选人应答，必要时协作，最后由 Summary 给出面向用户的回复。

## 运行

```powershell
conda activate AutoGen_env
cd <项目根目录>
$env:PYTHONPATH = "src"
# 建议在 .env 中设置 WORKSPACE_DIR=<项目根目录>\workspace
python src\runner.py
```

会话内命令：`/reset` 清空上下文，`/exit` 退出。

依赖见 `requirements.txt`，本地用 conda 安装即可；`Dockerfile` / `docker-compose.yml` 仅用于容器部署，conda 跑主程序不需要 build 镜像。代码执行会另起 `python:3-slim` 沙箱容器（需本机 Docker Desktop 在运行）。

---

## 外层（对用户可见的三个角色）

路由由 **Selector**（`qwen-turbo`）根据各 Agent 的 `description` 选人，参与者如下。

### Secretary（秘书）

- **模型**：`qwen-turbo`
- **工具**
  - `hefeng_weather`：和风天气，查城市实时天气与预报
  - `query_tickets`：按起终点、日期查车次/航班（当前为模拟数据）
- **适合**：行程、天气、票务相关

### File（文件与代码）

对外是一个 Agent，内部由四个子角色协作（见下节）。读 workspace 文件、写代码、校验、在 Docker 里执行脚本。

- **模型**：内层与汇总均 `qwen-turbo`
- **工作目录**：`WORKSPACE_DIR`（默认 `/app/workspace`，本地请改成项目下 `workspace` 路径）

### Summary（总结）

- **模型**：`qwen-flash`
- **工具**：无
- **适合**：闲聊、汇总各方结论、在信息足够或无法继续时给出最终答复（消息中含 `Final` 时结束整轮对话）

---

## File 内层（用户不直接看到）

| 角色 | 工具 | 做什么 |
|------|------|--------|
| **FileReader** | `list_files`、`find_files`、`read_file` | 列目录、搜文件、读内容，整理上下文后交给 Coder |
| **FileCoder** | 无 | 根据上下文写 Python 代码（markdown 代码块），交给 Validator |
| **FileValidator** | `read_file`（可选，核对落盘内容） | 审查代码；通过则交给 Executor，有问题退回 Coder；验收完成后输出 `FILE_DONE` |
| **FileExecutor** | 无（不调 LLM） | 从 Coder 消息里提取代码块，在 Docker 容器（`python:3-slim`）中执行，结果交回 Validator |

`file_tools` 里的 `create_files`、`delete_files`、`write_file` 目前未挂到任何 Agent；写文件主要靠 Coder 生成的代码在沙箱里完成。

---

## 环境变量（`.env`）

| 变量 | 用途 |
|------|------|
| `QWEN_API_KEY` | 通义 API Key |
| `QWEN_API_KEYURL` | 通义兼容 OpenAI 的 base URL |
| `HEFENG_WEATHER_API_KEY` | 和风天气 Key |
| `HEFENG_WEATHER_API_HOST` | 和风 API Host |
| `WORKSPACE_DIR` | 文件与代码执行的工作目录（本地建议设为项目 `workspace` 绝对路径） |
| `TAVILY_API_KEY` | 已在 `.env` 中配置，当前代码未使用 |

复制 `.env` 后填入自己的 Key，勿提交到仓库。

---

## 目录说明

- `src/`：主代码
- `workspace/`：Agent 可读写的文件区
- `plan/`：设计文档
