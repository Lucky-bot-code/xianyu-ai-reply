# 闲鱼 AI 自动回复机器人

> 7×24 小时不下线的闲鱼智能客服，接入国产大模型 DeepSeek，帮你自动回复每一位潜在买家。

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/node.js-18%2B-green)](https://nodejs.org/)
[![License](https://img.shields.io/badge/license-MIT-orange)](LICENSE)

## 它能做什么

- 自动监听闲鱼私信，AI 秒级回复
- 接入 DeepSeek 大模型，智能理解买家意图
- 支持自定义卖家身份、服务描述、回复风格
- 自动过滤系统通知消息（拍下、付款提醒等）
- 每用户独立对话上下文，连续对话不混乱
- 回复频率限制，防止骚扰循环

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

复制 `.env.example` 为 `.env`，填入你的 DeepSeek API Key 和卖家信息：

```
DEEPSEEK_API_KEY=sk-你的key
SELLER_NAME=你的闲鱼昵称
SELLER_SERVICES=你提供的服务描述
```

### 3. 扫码登录闲鱼

```bash
python qr_login_desktop.py
```

桌面会生成二维码图片，用闲鱼 APP 扫一扫登录。

### 4. 启动自动回复

```bash
python goofish_live.py
```

看到 `init` 即说明连接成功，正在监听私信。

## 前置要求

- **Python 3.9+** + **Node.js 18+**
- **Windows / macOS / Linux** 均可
- 电脑需要持续开机运行（或部署到云服务器）

## 使用成本

- **DeepSeek API**：新用户赠送免费额度，正常回复量够用数月。之后按量计费，一条回复约 0.5 分钱
- **项目本身**：完全开源免费

## 详细教程

参见 [docs/使用教程.md](docs/使用教程.md)（零基础图文教程）

## 项目结构

```
├── goofish_live.py        # 主入口：WebSocket 监听 + AI 回复
├── ai_agent.py            # DeepSeek API 回复引擎
├── config.py              # 配置加载 + System Prompt
├── qr_login_desktop.py    # 扫码登录工具（二维码到桌面）
├── goofish_apis.py        # 闲鱼 HTTP API 封装
├── message/               # 消息类型定义
├── utils/                 # 签名/解密工具
├── static/                # JS 签名核心
└── docs/                  # 售卖文案与使用教程
```

## 免责声明

本项目基于 [cv-cat/XianYuApis](https://github.com/cv-cat/XianYuApis) 二次开发，仅供学习交流使用。请勿用于发布不良信息或违法违规用途。使用本项目产生的任何后果由使用者自行承担。

## License

MIT License
