# GemiChain 🔌

**GemLatch 一键安装工具 — 非官方项目。** 与 DicSeek 或 Google 无关。

[English](README.md) | 简体中文 | [فارسی](README.fa.md)

[▶ 观看 60 秒发布视频](docs/GemiChain-launch.mp4) · [📖 连接指南 PDF（英文）](docs/GemiChain-guide.pdf)

把 Gemini 网页版变成你本地文件夹里的编程助手 —— **三次点击 + 一次登录**完成全部配置。

[GemLatch](https://github.com/DicSeek/gemlatch) 通过 Gemini 开发者模式（Developer Mode，Custom Apps / MCP）让 Gemini 在你的电脑上读写代码。功能很强，但手动配置（下载、校验、隧道、密钥、拼接 URL）劝退了大多数人。GemiChain 把这些全部自动化：

1. **选择文件夹** —— Gemini 可以工作的目录。
2. **点击「Connect Gemini」** —— 自动从官方 Release 下载 GemLatch 并校验 SHA256、按需安装 Tailscale、写入安全默认配置（无 shell、无 delegate、屏蔽密钥文件）、在 `127.0.0.1` 启动网关、开启 Tailscale Funnel 获得稳定的 HTTPS 地址。
3. **登录 Tailscale**、首次批准 Funnel，然后把剪贴板里的 URL **粘贴**到 [Gemini 开发者模式](https://gemini.google.com/devmode)，类型选 *Streamable HTTP*。

完成。在 Gemini 对话里 @你的应用，即可让它查看或修改项目；写入操作仍会弹出 Gemini 原生的允许/拒绝确认卡。

> 为什么不是真正的一键？三步是你的授权，必须由你完成：Tailscale 登录、Funnel 批准、把 URL 粘贴进 Gemini。其余全部自动。

## 安全

- 网关仅监听 **127.0.0.1**；唯一入口是你自己的 Tailscale Funnel + GemLatch 生成的 256 位密钥。
- 完整 MCP URL 等同密码：只进入**剪贴板**，界面打码显示，永不记录、永不落盘。
- 默认配置：**shell 关闭、delegate 关闭**，写入限定在所选文件夹，`.env`/密钥文件禁止访问，开启敏感信息脱敏。
- GemLatch 二进制**只从官方 Release 下载并校验 SHA256**，不打包、不修改；校验失败拒绝运行。
- 无遥测、无账号。

## 要求

- Windows 10/11（macOS/Linux 计划中）
- 可使用 Gemini 开发者模式的个人 Google 账号（界面语言 English (US)；地区资格以 Google 为准）
- 免费 Tailscale 账号（应用会帮你安装 Tailscale）

## 状态

🚧 **v0.1 开发中。** 见 [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) 与 [docs/ROADMAP.md](docs/ROADMAP.md)。计划中的付费版：托管中继 + 固定子域名（443 端口），无需 Tailscale 账号、无需登录；免费开源路径永久免费。设计见 [docs/RELAY.md](docs/RELAY.md)。

## 许可证

GPL-3.0-only，与 GemLatch 相同。见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。
