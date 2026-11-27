---
permalink: vault/03-research/设备/stop-watch-talk-复测
title: StopWatch-talk-复测
type: note
---

# 手表语音通路 /talk 复测 2026-11-27 16:20

## 1. 健康检查
exit=0 {"ok": true, "model": "base", "model_bytes": 147882941, "uptime_s": 495791, "busy": false}

令牌文件读取: 有
## 2. 端到端实测（合成音 2 秒）
第1次: exit=0 HTTP=200 返回WAV=199758B 时长=6.240000s 延迟={'X-Latency-Asr': '6660', 'X-Latency-Llm': '3163', 'X-Latency-Tts': '3413', 'X-Latency-Total': '13251'}
第2次: exit=0 HTTP=200 返回WAV=225102B 时长=7.032000s 延迟={'X-Latency-Asr': '828', 'X-Latency-Llm': '2074', 'X-Latency-Tts': '1989', 'X-Latency-Total': '4892'}

## 3. 结论
服务端语音通路仍健康可用；手表端按住说话→回传的后端依赖已复核。真机麦克风/喇叭仍须用户上手确认。