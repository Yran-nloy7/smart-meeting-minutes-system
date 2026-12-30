# 智能会议纪要与待办提取系统

个人使用的会议助手：本机采集音频，实时转写，后续再接入纪要、待办和导出。

当前阶段只完成后端骨架：会议接口、实时通道、FunASR 接入预留。页面稍后单独做。

## 环境

- Python 3.12
- 默认识别引擎：FunASR（本机 WebSocket，端口 10095）
- 说话人分离：默认关闭，接口已预留

## 启动后端

```bash
bash scripts/start_backend.sh
```

健康检查：`http://127.0.0.1:8000/api/health`

如果还没装 FunASR，可把 `backend/.env` 里的 `ASR_ENGINE` 改成 `mock`，先联调会议接口和实时通道。

## 启动 FunASR

```bash
bash scripts/start_funasr.sh
```

首次运行会下载模型，时间取决于网络。FunASR 起来后，把 `ASR_ENGINE` 改回 `funasr`。

## 主要接口

- `POST /api/meetings` 创建会议
- `POST /api/meetings/{id}/start` 开始
- `POST /api/meetings/{id}/stop` 结束
- `GET /api/meetings/{id}/transcripts` 查看转写
- `GET/POST/DELETE /api/hotwords` 热词
- `WS /ws/meetings/{id}` 实时音频：二进制 PCM16 / 16kHz，结束时发送 `{"type":"stop"}`

## 测试

```bash
cd backend
source .venv/bin/activate
pytest
```
