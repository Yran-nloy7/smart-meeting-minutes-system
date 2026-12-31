# 智能会议纪要与待办提取系统

个人办公助手：本机待办清单，加上会议采集和实时转写。后续再接入纪要生成和导出。

当前阶段：本机后端、FunASR 和 Vue 页面已接通。页面按个人软件来用，包含今日、待办、会议和本机设置。说话人分离默认关闭。

## 环境

- Python 3.12
- 默认识别引擎：FunASR（本机 WebSocket，端口 10095）
- 说话人分离：默认关闭，接口已预留

先启动 FunASR，再启动后端。两个进程都要保持运行。

## 启动 FunASR

```bash
bash scripts/start_funasr.sh
```

首次运行会安装 FunASR 依赖并下载模型，时间取决于网络。看到服务监听 `127.0.0.1:10095` 后再启动后端。

本机是 Apple Silicon 时，启动脚本会关闭 PyTorch MKLDNN，避免 2pass 离线纠错报 `could not create a primitive`。

## 启动后端

```bash
bash scripts/start_backend.sh
```

健康检查：`http://127.0.0.1:8000/api/health`

FunASR 已启动时，`funasr_reachable` 应为 `true`。如果还没装 FunASR，可把 `backend/.env` 里的 `ASR_ENGINE` 改成 `mock`，先联调会议接口和实时通道。

## 启动前端

```bash
bash scripts/start_frontend.sh
```

页面地址：`http://127.0.0.1:5173`

先启动 FunASR 和后端，再打开页面。

## 主要接口

- `POST /api/meetings` 创建会议
- `POST /api/meetings/{id}/start` 开始
- `POST /api/meetings/{id}/stop` 结束
- `GET /api/meetings/{id}/transcripts` 查看转写
- `GET/POST/PATCH/DELETE /api/todos` 本机待办
- `GET/POST/DELETE /api/hotwords` 热词
- `WS /ws/meetings/{id}` 实时音频：二进制 PCM16 / 16kHz，结束时发送 `{"type":"stop"}`

## 测试

```bash
cd backend
source .venv/bin/activate
pytest
```
