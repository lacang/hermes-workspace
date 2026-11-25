#!/usr/bin/env python3
# T3 诊断最小改动：在隔离副本的 app_portal.cpp 加 /diag 端点 + 独立 POST + 版本标识
import os

P_PATH = open("/opt/data/cache/scratch/t3diag_latest_path.txt").read().strip()
p = os.path.join(P_PATH, "src/app_portal.cpp")
s = open(p, encoding="utf-8").read()
orig_len = len(s)

def rep(old, new, tag):
    global s
    cnt = s.count(old)
    assert cnt == 1, "%s: expect 1 match, got %d" % (tag, cnt)
    s = s.replace(old, new, 1)
    print("[OK] " + tag)

# 1) 诊断全局变量
rep("static bool     g_natOk  = false;\n",
    "static bool     g_natOk  = false;\n"
    "// T3诊断：运行期状态直读（AP侧HTTP端点 + 独立POST），绕开 logbuf 攒批门控\n"
    "static int      g_naptRet    = -1;  // -1=未调用(STA未连短路) 0=失败 1=成功\n"
    "static unsigned g_naptErr    = 0;   // esp_netif_napt_enable 的 esp_err_t\n"
    "static int      g_wifiStatus = -1;  // WiFi.status() 原始值\n"
    "static uint32_t g_staWaitMs  = 0;   // STA 连接等待耗时\n"
    "static char     g_staIp[24]  = \"\";  // STA 拿到的 IP\n", "全局诊断变量")

# 2) naptSet 记录返回值
rep("  if (!ifap) { LOG_E(\"PORTAL\", \"napt no ap netif\"); return false; }\n"
    "  esp_err_t e = on ? esp_netif_napt_enable(ifap) : esp_netif_napt_disable(ifap);\n"
    "  if (e != ESP_OK) LOG_E(\"PORTAL\", \"napt %d err=0x%x\", (int)on, (unsigned)e);\n"
    "  return e == ESP_OK;",
    "  if (!ifap) { LOG_E(\"PORTAL\", \"napt no ap netif\"); if (on) { g_naptRet = 0; g_naptErr = 0xffffffff; } return false; }\n"
    "  esp_err_t e = on ? esp_netif_napt_enable(ifap) : esp_netif_napt_disable(ifap);\n"
    "  if (e != ESP_OK) LOG_E(\"PORTAL\", \"napt %d err=0x%x\", (int)on, (unsigned)e);\n"
    "  if (on) { g_naptRet = (e == ESP_OK) ? 1 : 0; g_naptErr = (unsigned)e; }\n"
    "  return e == ESP_OK;", "naptSet 记录")

# 3) /diag 端点（放 portalStart 之前）
rep("// ---------------- 启停 ----------------\nstatic void portalStart()",
    "// T3诊断：AP 侧直读运行期状态，不依赖 STA 上行、不受 logbuf 门控\n"
    "static void portalDiag()\n"
    "{\n"
    "  char b[320];\n"
    "  snprintf(b, sizeof(b),\n"
    "    \"{\\\"ap\\\":%d,\\\"sta\\\":%d,\\\"nat\\\":%d,\\\"wifi\\\":%d,\\\"naptRet\\\":%d,\\\"naptErr\\\":%u,\\\"staWaitMs\\\":%u,\\\"staIp\\\":\\\"%s\\\",\\\"heap\\\":%u,\\\"up\\\":%u,\\\"fw\\\":\\\"1.1.2z\\\"}\",\n"
    "    (int)g_apOK, (int)g_staOk, (int)g_natOk, g_wifiStatus, g_naptRet, g_naptErr,\n"
    "    g_staWaitMs, g_staIp, (unsigned)ESP.getFreeHeap(), (unsigned)millis());\n"
    "  web.send(200, \"application/json; charset=utf-8\", b);\n"
    "}\n\n"
    "// ---------------- 启停 ----------------\nstatic void portalStart()", "/diag 端点")

# 4) 记录 STA 原始状态
rep("  g_staOk = (WiFi.status() == WL_CONNECTED);\n\n  g_apOK = WiFi.softAP(ssid, pass);",
    "  g_staOk = (WiFi.status() == WL_CONNECTED);\n"
    "  g_wifiStatus = (int)WiFi.status();\n"
    "  g_staWaitMs = millis() - t0;\n"
    "  snprintf(g_staIp, sizeof(g_staIp), \"%.23s\", WiFi.localIP().toString().c_str());\n"
    "  g_naptRet = -1; g_naptErr = 0;\n\n"
    "  g_apOK = WiFi.softAP(ssid, pass);", "STA 状态记录")

# 5) 注册端点
rep("  web.collectAllHeaders();             // 必须显式收集，否则 header(\"User-Agent\") 恒为空\n  web.onNotFound(portalServe);",
    "  web.collectAllHeaders();             // 必须显式收集，否则 header(\"User-Agent\") 恒为空\n"
    "  web.on(\"/diag\", portalDiag);         // T3诊断：AP侧直读，覆盖强制门户重定向\n"
    "  web.onNotFound(portalServe);", "注册 /diag")

# 6) 独立 POST 双保险（仅 STA 已连时）
rep("  g_state = PORTAL_RUN;\n  g_lastDraw = 0;\n  g_dirty = true;\n}",
    "  g_state = PORTAL_RUN;\n  g_lastDraw = 0;\n  g_dirty = true;\n\n"
    "  // T3诊断：STA 已连时独立 POST 一份，服务器落成 T3DIAG.log（绕开攒批门控）\n"
    "  if (g_staOk) {\n"
    "    char d[256];\n"
    "    int dn = snprintf(d, sizeof(d),\n"
    "      \"T3DIAG ap=%d sta=%d nat=%d wifi=%d naptRet=%d naptErr=0x%x wait=%ums staIp=%s fw=1.1.2z\",\n"
    "      (int)g_apOK, (int)g_staOk, (int)g_natOk, g_wifiStatus, g_naptRet, g_naptErr, g_staWaitMs, g_staIp);\n"
    "    netupLogPost(\"T3DIAG\", d, (size_t)dn);\n"
    "  }\n}", "独立POST双保险")

open(p, "w", encoding="utf-8").write(s)
print("app_portal.cpp: %d -> %d bytes" % (orig_len, len(s)))

# 7) 版本号 1.1.2v -> 1.1.2z（全 src）
cnt = 0
for fn in os.listdir(os.path.join(P_PATH, "src")):
    if fn.endswith((".cpp", ".h", ".inc")):
        fp = os.path.join(P_PATH, "src", fn)
        t = open(fp, encoding="utf-8").read()
        n = t.count("1.1.2v")
        if n:
            open(fp, "w", encoding="utf-8").write(t.replace("1.1.2v", "1.1.2z"))
            cnt += n
            print("[VER] %s: %d" % (fn, n))
print("版本号替换总数:", cnt)
print("目录:", P_PATH)
