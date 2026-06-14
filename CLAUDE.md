# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

闲鱼 AI 自动回复机器人 — 基于 goofish.com 网页版 WebSocket 私信协议逆向，接入 DeepSeek API 实现 7×24 智能客服。基础协议层 fork 自 [cv-cat/XianYuApis](https://github.com/cv-cat/XianYuApis)。

## Commands

```bash
# 首次登录（二维码保存到桌面，闲鱼 APP 扫码）
python qr_login_desktop.py

# 启动自动回复（需先完成登录，Cookie 缓存在 .cookies.txt）
python goofish_live.py

# 安装依赖
pip install -r requirements.txt
```

两个脚本都必须从项目根目录运行（内部使用相对路径引用 `static/` 和 `utils/`）。

## Architecture

```
用户私信 → WebSocket (goofish.dingtalk.com)
         → XianyuLive.handle_message()        # 解密/解析 protobuf 消息
         → ai_agent.generate_reply()          # 过滤 → 限频 → DeepSeek API
         → XianyuLive.send_msg()              # base64 编码 → WebSocket 发送
```

**协议层：**
- `goofish_apis.py` — 所有闲鱼 HTTP API 封装（扫码登录、Token 刷新、媒体上传、商品发布）。`XianyuApis` 类持有 `requests.Session` 管理 Cookie 生命周期。
- `goofish_live.py` — WebSocket 长连接管理。`XianyuLive` 类负责注册/心跳/ACK/消息收发。消息体用 Protobuf 编码，通过 `utils/goofish_utils.py` 中的 `decrypt()` 解密（调用 `static/goofish_js_version_2.js` 中的逆向 JS）。
- `static/goofish_js_version_2.js` — 签名算法核心（`generate_sign`, `generate_mid`, `generate_device_id`, `decrypt`），通过 `PyExecJS` + Node.js 调用。
- 依赖 **Node.js** 运行时执行签名 JS。

**AI 层：**
- `ai_agent.py` — 对接 DeepSeek API（OpenAI 兼容接口，`base_url="https://api.deepseek.com"`）。维护每个用户最近 6 轮对话历史。内置系统消息过滤（关键词匹配）和频率限制（每用户每小时上限 + 最小间隔）。
- `config.py` — 从 `.env` 加载配置，拼装 System Prompt。
- `.env` — `DEEPSEEK_API_KEY`、卖家信息（`SELLER_NAME`、`SELLER_SERVICES`、`SELLER_EXPERIENCE`）、回复风格、限频参数。

**辅助：**
- `qr_login_desktop.py` — 独立脚本，零项目依赖，生成二维码 PNG 到桌面并轮询扫码状态，完成后将 Cookie 写入 `.cookies.txt`。
- `message/types.py` — 消息类型定义（TextContent / ImageContent / AudioContent），用 `pydantic.TypeAdapter` 做歧视联合。

## Key technical details

- WebSocket 地址：`wss://wss-goofish.dingtalk.com/`，消息格式为 JSON，`lwp` 字段表示路由路径
- 私信内容嵌套在 `body.syncPushPackage.data[0].data` 中，可能是明文 JSON 或需要 `decrypt()` 解密
- 解密后的消息结构使用 Protobuf 数字键：`["1"]["10"]["reminderTitle"]` 为发送者昵称，`["1"]["10"]["reminderContent"]` 为消息文本，`["1"]["2"]` 为会话 cid
- `send_msg()` 回复时报文体 base64 编码后放入 `body[0].content.custom.data`
- Cookie 有效期有限，过期后需重新扫码。Token 每 10 分钟通过 `user_alive()` 线程自动刷新
- websockets 库使用 v16+ API（`additional_headers` 参数名，非旧版的 `extra_headers`）
