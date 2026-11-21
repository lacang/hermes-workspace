---
title: StopWatch 语音通路（按住说话 → 转写 → Hermes 作答 → 语音回传）
updated: 2026-11-21
status: 已上线
permalink: vault/06-operations/stop-watch-语音通路
---

# StopWatch 语音通路

固件只用这五条，别加别的：

| 项 | 值 |
|---|---|
| URL | `POST http://120.53.91.20/talk` |
| 请求头 | `X-Device-Token: NrN2wHaRFOOBsOfWDnMaO1YJRDoD3FFj`、`Content-Type: audio/wav` |
| 请求体 | 裸 WAV：16 kHz / 16 bit / 单声道，≤ 12 MB（设备端按 Content-Length 发送） |
| 返回体 | `audio/wav`（同样 16k/16bit/单声道，可直接喂 I2S 播放），`Content-Type: audio/wav` |
| 健康检查 | `GET http://120.53.91.20/talk/health`，返回 `{"ok":true,...}` |

返回头里带分词延迟（整数毫秒）与文本（UTF-8 base64，塞不进 header 的中文走这个）：

```
X-Latency-Asr / X-Latency-Llm / X-Latency-Tts / X-Latency-Total
X-Asr-Text-B64      识别出的原话
X-Reply-Text-B64    回答文本（想上屏就解这个）
```

响应体就是音频；错误一律 JSON `{"error":"中文原因"}`：403 令牌错、400 不是 WAV 或超长、422 没听清、429 上一句还没处理完、502 模型或合成失败。

## 固件侧约定

- 按住录音 → 松开立刻 POST，不额外点一次。
- 建议读超时 30 s（服务端最坏 20 s LLM + 3 s ASR/TTS），连接超时 5 s。
- 失败重试只重试一次；403 不要重试（令牌错，重试也没用）。
- 录音缓冲：16 kHz × 2 字节 = 32 KB/s，10 秒 320 KB；StopWatch 有 PSRAM，30 秒内不用流式上传。

curl 自测：

```bash
curl -sS -D - -o reply.wav -X POST http://120.53.91.20/talk \
  -H "X-Device-Token: NrN2wHaRFOOBsOfWDnMaO1YJRDoD3FFj" \
  -H "Content-Type: audio/wav" --data-binary @q.wav
```

## 实测延迟（2026-11-21 22:36，公网路径，6.55 秒中文问句，三次）

| 次 | ASR | LLM | TTS | 合计 |
|---|---|---|---|---|
| 1 | 1163 ms | 1899 ms | 3284 ms | 6517 ms |
| 2 | 1084 ms | 1578 ms | 4976 ms | 7639 ms |
| 3 | 1149 ms | 1341 ms | 3196 ms | 5687 ms |
| 平均 | **1132 ms** | **1606 ms** | **3819 ms** | **6614 ms** |

返回音频 10.1–13.0 秒、324–416 KB，ffprobe 可解码，与回答字数吻合。

## 服务端组成

- 容器内 `/opt/data/scripts/voice_relay.py`，监听 `0.0.0.0:8097`，venv `/opt/data/tools/voice-venv`。
- 转写：faster-whisper **base int8**（148 MB，cpu_threads=4），模型在 `/opt/data/models/faster-whisper-base`；`VOICE_ASR_MODEL=small` 可换 486 MB 的 small（普通话同句更准一点，但 6.5 秒音频要 3.5–4.3 s，端到端会破 10 s）；tiny 78 MB 兜底，中文明显掉字。模型来自 ModelScope 镜像（HF 直连被限速到 100 KB/s）。
- 作答：`http://127.0.0.1:8642/v1/chat/completions`，`model=hermes-agent`，Bearer 取 `/opt/data/.env` 的 `API_SERVER_KEY`，超时 20 s。请求里 `tools: []` 且 system prompt 明确禁止调工具——Hermes 默认会自作主张查工作台，一次能拖到 43 s。
- 回传：edge-tts `zh-CN-XiaoxiaoNeural` → mp3 → ffmpeg 转 16k/mono/s16 WAV。
- 端口：云安全组只放行 80/22/3000/8081-8083，**8097 从公网打不进来**（ufw 开了也没用）。公网入口是 nginx `http://120.53.91.20/talk` → 容器 `172.17.0.2:8097/voice`；宿主机 8097 仍在 listen，只给内网排查。
- `/voice` 这个路径已被宿主机 `/opt/voicebox/app.py`（127.0.0.1:8099，老的对讲后端）占用，所以新通路用 `/talk`。
- 看护：`/opt/data/scripts/voice_relay_guard.sh`，cron `语音通路看护`（id `1db033e837bc`，每 5 分钟，no_agent），8097 不通就拉起，正常静默。

手动重启：

```bash
kill $(ps -eo pid,args | grep '[v]oice_relay.py' | awk '{print $1}')
bash /opt/data/scripts/voice_relay_guard.sh
```

令牌文件 `/opt/data/.voice_token`（600）。删掉会重新生成，固件里的值随之失效。

## 已知限制

- **不是流式**：整段上传、整段识别、整段合成，说完到听见要 6.6 秒左右，2–3 秒这条线用 edge-tts 达不到（TTS 单项就 3–5 秒，微软 wss 首包 1.1–1.7 秒、整句 1.8–3.4 秒）。想压到 3 秒内只有两条路：本地 TTS（piper/sherpa 中文，≈0.3 s）和直连 `model=deepseek-flash`（≈1.4 s），合起来能到 2.8 秒，但要改本轮定下的 edge-tts + hermes-agent 组合。
- **单并发**：全局锁，第二句同时进来返回 429，不排队。单人用够。
- **内存**：服务常驻 226 MB RSS（base int8）；换 small 约 560 MB。宿主机 7.6 GB 总量，同时跑 funasr/其他服务时留意。
- 识别对专有名词（面霜、敏感肌）会出错字，模型换成 small 也只能改善一点；要准就得上 funasr Paraformer（已装，另一条链路）。
- 回答里如果出现换行/列表，TTS 会照念标点，system prompt 已压制，但不能保证 100%。