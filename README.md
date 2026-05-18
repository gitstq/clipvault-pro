<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/dependencies-0-orange.svg" alt="Dependencies">
</p>

<p align="center">
  <a href="#-english">English</a> | <a href="#-简体中文">简体中文</a> | <a href="#-繁體中文">繁體中文</a>
</p>

---

# 📋 ClipVault-Pro

> **Lightweight Terminal Clipboard History Intelligent Manager**

A zero-dependency clipboard history manager with intelligent classification, semantic search, sensitive data detection, and beautiful TUI interface. Perfect for developers who live in the terminal! 🚀

---

## 🎉 Introduction

**ClipVault-Pro** is a powerful yet lightweight clipboard history management tool designed specifically for terminal enthusiasts and developers. It automatically monitors your clipboard, intelligently categorizes content, detects sensitive information, and provides a beautiful TUI interface for easy navigation.

### 💡 Why ClipVault-Pro?

- **🔄 Never lose copied content again** - Every copy is automatically saved
- **🔍 Find anything instantly** - Powerful search with keyword, regex, and fuzzy matching
- **🔒 Stay secure** - Automatic detection of API keys, passwords, and sensitive data
- **📊 Understand your workflow** - Usage statistics and productivity insights
- **⚡ Zero core dependencies** - Lightweight and fast

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 📋 **Clipboard Monitoring** | Background monitoring with automatic history recording |
| 🏷️ **Intelligent Classification** | Auto-detect 20+ content types (URL, code, JSON, email, etc.) |
| 🔍 **Advanced Search** | Keyword, regex, and fuzzy search capabilities |
| 🔒 **Sensitive Data Detection** | Detect API keys, passwords, tokens, private keys |
| ⭐ **Favorites & Tags** | Organize important clips with favorites and custom tags |
| 📊 **Usage Statistics** | Track usage patterns and productivity score |
| 🖥️ **Beautiful TUI** | Rich terminal interface with keyboard navigation |
| 💾 **Multi-format Export** | Export to JSON, CSV, or Markdown |
| 🚀 **Zero Dependencies** | Core functionality works without external packages |

---

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- Works on Linux, macOS, and Windows

### Installation

```bash
# Install from PyPI (recommended)
pip install clipvault

# Or install from source
git clone https://github.com/gitstq/clipvault-pro.git
cd clipvault-pro
pip install -e .
```

### Basic Usage

```bash
# Launch interactive TUI
clipvault

# List recent history
clipvault list

# Search clipboard history
clipvault search "keyword"

# Start clipboard monitoring
clipvault monitor

# View statistics
clipvault stats

# Export history
clipvault export json
```

---

## 📖 Detailed Usage Guide

### 📋 Clipboard Monitoring

Start background monitoring to automatically record clipboard history:

```bash
# Start monitoring
clipvault monitor

# The monitor will:
# - Automatically save every copy
# - Classify content type
# - Detect sensitive data
# - Show real-time notifications
```

### 🔍 Search Capabilities

```bash
# Keyword search
clipvault search "python"

# Regex search
clipvault search "https://.*\.com" --mode regex

# Fuzzy search
clipvault search "pythn code" --mode fuzzy

# Filter by type
clipvault search "error" --type code
```

### 🏷️ Content Classification

ClipVault-Pro automatically classifies your clipboard content:

| Type | Icon | Examples |
|------|------|----------|
| URL | 🔗 | https://github.com |
| Email | 📧 | user@example.com |
| Code | 💻 | def hello(): pass |
| JSON | 📋 | {"key": "value"} |
| Command | ⚡ | npm install package |
| IP | 🌐 | 192.168.1.1 |
| Path | 📁 | /home/user/file.txt |

### 🔒 Sensitive Data Detection

Automatically detects and alerts on:

- 🔑 API Keys (OpenAI, Google, GitHub, etc.)
- 🔐 Passwords and secrets
- 🎫 JWT tokens
- 🔒 Private keys (RSA, PGP)
- 💳 Credit card numbers
- ☁️ AWS credentials
- 🗄️ Database URLs

```bash
# Scan entry for sensitive data
clipvault detect 5
```

### ⭐ Favorites & Tags

```bash
# Toggle favorite
clipvault favorite 5

# Add tags
clipvault tag 5 work important

# Remove tags
clipvault tag 5 --remove work
```

### 📊 Statistics

```bash
# Quick stats
clipvault stats

# Full report
clipvault stats --report
```

### 💾 Export

```bash
# Export to JSON
clipvault export json

# Export to CSV
clipvault export csv

# Export favorites only
clipvault export json --favorites

# Export without content
clipvault export json --no-content
```

---

## 💡 Design Philosophy

### Why Zero Dependencies?

ClipVault-Pro is designed to be lightweight and portable. The core functionality uses only Python standard library:

- `sqlite3` for data storage
- `argparse` for CLI
- `threading` for background monitoring
- `re` for pattern matching

Optional dependencies enhance the experience:
- `pyperclip` - Cross-platform clipboard access
- `rich` - Beautiful TUI interface

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      ClipVault-Pro                           │
├─────────────────────────────────────────────────────────────┤
│  CLI Interface  │  TUI Dashboard  │  Background Monitor     │
├─────────────────────────────────────────────────────────────┤
│  Classifier  │  Search Engine  │  Sensitive Detector        │
├─────────────────────────────────────────────────────────────┤
│              SQLite Database (clipboard.db)                  │
└─────────────────────────────────────────────────────────────┘
```

### Future Roadmap

- [ ] Cloud sync support
- [ ] Encryption for sensitive entries
- [ ] Plugin system for custom classifiers
- [ ] Web dashboard
- [ ] Mobile companion app

---

## 📦 Installation & Deployment

### Development Setup

```bash
# Clone repository
git clone https://github.com/gitstq/clipvault-pro.git
cd clipvault-pro

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=clipvault
```

### Configuration

Configuration is stored at `~/.config/clipvault/config.json`:

```json
{
  "monitor": {
    "enabled": true,
    "interval": 0.5,
    "max_history": 1000
  },
  "detection": {
    "sensitive_patterns": true,
    "alert_on_sensitive": true
  },
  "tui": {
    "theme": "dark",
    "page_size": 20
  }
}
```

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'feat: Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by the ClipVault Team
</p>

---

<a name="-简体中文"></a>
# 📋 ClipVault-Pro

> **轻量级终端剪贴板历史智能管理引擎**

一款零依赖的剪贴板历史管理工具，具备智能分类、语义搜索、敏感数据检测和美观的TUI界面。专为终端开发者和效率达人打造！🚀

---

## 🎉 项目介绍

**ClipVault-Pro** 是一款功能强大且轻量级的剪贴板历史管理工具，专为终端爱好者和开发者设计。它能自动监控剪贴板、智能分类内容、检测敏感信息，并提供美观的TUI界面便于导航。

### 💡 为什么选择 ClipVault-Pro？

- **🔄 再也不会丢失复制内容** - 每次复制自动保存
- **🔍 即时查找任何内容** - 支持关键词、正则、模糊搜索
- **🔒 保持安全** - 自动检测API密钥、密码等敏感数据
- **📊 了解你的工作流** - 使用统计和生产力洞察
- **⚡ 零核心依赖** - 轻量快速

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📋 **剪贴板监控** | 后台自动监控并记录历史 |
| 🏷️ **智能分类** | 自动识别20+种内容类型（URL、代码、JSON、邮箱等） |
| 🔍 **高级搜索** | 关键词、正则、模糊搜索 |
| 🔒 **敏感数据检测** | 检测API密钥、密码、令牌、私钥等 |
| ⭐ **收藏与标签** | 用收藏和自定义标签管理重要内容 |
| 📊 **使用统计** | 追踪使用模式和生产力评分 |
| 🖥️ **美观TUI** | 支持键盘导航的富文本终端界面 |
| 💾 **多格式导出** | 导出为JSON、CSV或Markdown |
| 🚀 **零依赖** | 核心功能无需外部依赖包 |

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 支持 Linux、macOS 和 Windows

### 安装方式

```bash
# 从 PyPI 安装（推荐）
pip install clipvault

# 或从源码安装
git clone https://github.com/gitstq/clipvault-pro.git
cd clipvault-pro
pip install -e .
```

### 基本用法

```bash
# 启动交互式TUI界面
clipvault

# 列出最近历史
clipvault list

# 搜索剪贴板历史
clipvault search "关键词"

# 启动剪贴板监控
clipvault monitor

# 查看统计信息
clipvault stats

# 导出历史记录
clipvault export json
```

---

## 📖 详细使用指南

### 📋 剪贴板监控

启动后台监控以自动记录剪贴板历史：

```bash
# 启动监控
clipvault monitor

# 监控器会：
# - 自动保存每次复制
# - 分类内容类型
# - 检测敏感数据
# - 显示实时通知
```

### 🔍 搜索功能

```bash
# 关键词搜索
clipvault search "python"

# 正则搜索
clipvault search "https://.*\.com" --mode regex

# 模糊搜索
clipvault search "pythn code" --mode fuzzy

# 按类型过滤
clipvault search "error" --type code
```

### 🏷️ 内容分类

ClipVault-Pro 自动分类剪贴板内容：

| 类型 | 图标 | 示例 |
|------|------|------|
| URL | 🔗 | https://github.com |
| 邮箱 | 📧 | user@example.com |
| 代码 | 💻 | def hello(): pass |
| JSON | 📋 | {"key": "value"} |
| 命令 | ⚡ | npm install package |
| IP地址 | 🌐 | 192.168.1.1 |
| 路径 | 📁 | /home/user/file.txt |

### 🔒 敏感数据检测

自动检测并警告：

- 🔑 API密钥（OpenAI、Google、GitHub等）
- 🔐 密码和密钥
- 🎫 JWT令牌
- 🔒 私钥（RSA、PGP）
- 💳 信用卡号
- ☁️ AWS凭证
- 🗄️ 数据库URL

```bash
# 扫描条目敏感数据
clipvault detect 5
```

### ⭐ 收藏与标签

```bash
# 切换收藏状态
clipvault favorite 5

# 添加标签
clipvault tag 5 work important

# 移除标签
clipvault tag 5 --remove work
```

### 📊 统计分析

```bash
# 快速统计
clipvault stats

# 完整报告
clipvault stats --report
```

### 💾 数据导出

```bash
# 导出为JSON
clipvault export json

# 导出为CSV
clipvault export csv

# 仅导出收藏
clipvault export json --favorites

# 导出不包含内容
clipvault export json --no-content
```

---

## 💡 设计理念

### 为什么零依赖？

ClipVault-Pro 设计轻量且便携。核心功能仅使用Python标准库：

- `sqlite3` 数据存储
- `argparse` 命令行解析
- `threading` 后台监控
- `re` 正则匹配

可选依赖增强体验：
- `pyperclip` - 跨平台剪贴板访问
- `rich` - 美观TUI界面

### 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                      ClipVault-Pro                           │
├─────────────────────────────────────────────────────────────┤
│  CLI命令行接口  │  TUI仪表盘  │  后台监控器                   │
├─────────────────────────────────────────────────────────────┤
│  分类器  │  搜索引擎  │  敏感数据检测器                       │
├─────────────────────────────────────────────────────────────┤
│              SQLite 数据库 (clipboard.db)                    │
└─────────────────────────────────────────────────────────────┘
```

### 后续规划

- [ ] 云同步支持
- [ ] 敏感条目加密
- [ ] 自定义分类器插件系统
- [ ] Web仪表盘
- [ ] 移动端配套应用

---

## 📦 安装与部署

### 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/gitstq/clipvault-pro.git
cd clipvault-pro

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或: venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v

# 带覆盖率运行
pytest tests/ --cov=clipvault
```

### 配置说明

配置文件位于 `~/.config/clipvault/config.json`：

```json
{
  "monitor": {
    "enabled": true,
    "interval": 0.5,
    "max_history": 1000
  },
  "detection": {
    "sensitive_patterns": true,
    "alert_on_sensitive": true
  },
  "tui": {
    "theme": "dark",
    "page_size": 20
  }
}
```

---

## 🤝 贡献指南

欢迎贡献！开始方式：

1. **Fork** 本仓库
2. **创建** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 更改 (`git commit -m 'feat: 添加新功能'`)
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **提交** Pull Request

### 提交规范

遵循 [约定式提交](https://www.conventionalcommits.org/zh-hans/)：

- `feat:` 新功能
- `fix:` 问题修复
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 维护任务

---

## 📄 开源协议

本项目基于 **MIT 协议** 开源 - 详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  由 ClipVault 团队用 ❤️ 打造
</p>

---

<a name="-繁體中文"></a>
# 📋 ClipVault-Pro

> **輕量級終端剪貼簿歷史智慧管理引擎**

一款零依賴的剪貼簿歷史管理工具，具備智慧分類、語意搜尋、敏感資料偵測和美觀的TUI介面。專為終端開發者和效率達人打造！🚀

---

## 🎉 專案介紹

**ClipVault-Pro** 是一款功能強大且輕量級的剪貼簿歷史管理工具，專為終端愛好者和開發者設計。它能自動監控剪貼簿、智慧分類內容、偵測敏感資訊，並提供美觀的TUI介面便於導航。

### 💡 為什麼選擇 ClipVault-Pro？

- **🔄 再也不會遺失複製內容** - 每次複製自動儲存
- **🔍 即時查找任何內容** - 支援關鍵字、正規表示式、模糊搜尋
- **🔒 保持安全** - 自動偵測API金鑰、密碼等敏感資料
- **📊 了解你的工作流** - 使用統計和生產力洞察
- **⚡ 零核心依賴** - 輕量快速

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📋 **剪貼簿監控** | 背景自動監控並記錄歷史 |
| 🏷️ **智慧分類** | 自動識別20+種內容類型（URL、程式碼、JSON、郵箱等） |
| 🔍 **進階搜尋** | 關鍵字、正規表示式、模糊搜尋 |
| 🔒 **敏感資料偵測** | 偵測API金鑰、密碼、令牌、私鑰等 |
| ⭐ **收藏與標籤** | 用收藏和自訂標籤管理重要內容 |
| 📊 **使用統計** | 追蹤使用模式和生產力評分 |
| 🖥️ **美觀TUI** | 支援鍵盤導航的富文字終端介面 |
| 💾 **多格式匯出** | 匯出為JSON、CSV或Markdown |
| 🚀 **零依賴** | 核心功能無需外部依賴套件 |

---

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- 支援 Linux、macOS 和 Windows

### 安裝方式

```bash
# 從 PyPI 安裝（推薦）
pip install clipvault

# 或從原始碼安裝
git clone https://github.com/gitstq/clipvault-pro.git
cd clipvault-pro
pip install -e .
```

### 基本用法

```bash
# 啟動互動式TUI介面
clipvault

# 列出最近歷史
clipvault list

# 搜尋剪貼簿歷史
clipvault search "關鍵字"

# 啟動剪貼簿監控
clipvault monitor

# 查看統計資訊
clipvault stats

# 匯出歷史記錄
clipvault export json
```

---

## 📖 詳細使用指南

### 📋 剪貼簿監控

啟動背景監控以自動記錄剪貼簿歷史：

```bash
# 啟動監控
clipvault monitor

# 監控器會：
# - 自動儲存每次複製
# - 分類內容類型
# - 偵測敏感資料
# - 顯示即時通知
```

### 🔍 搜尋功能

```bash
# 關鍵字搜尋
clipvault search "python"

# 正規表示式搜尋
clipvault search "https://.*\.com" --mode regex

# 模糊搜尋
clipvault search "pythn code" --mode fuzzy

# 按類型過濾
clipvault search "error" --type code
```

### 🏷️ 內容分類

ClipVault-Pro 自動分類剪貼簿內容：

| 類型 | 圖示 | 範例 |
|------|------|------|
| URL | 🔗 | https://github.com |
| 郵箱 | 📧 | user@example.com |
| 程式碼 | 💻 | def hello(): pass |
| JSON | 📋 | {"key": "value"} |
| 命令 | ⚡ | npm install package |
| IP位址 | 🌐 | 192.168.1.1 |
| 路徑 | 📁 | /home/user/file.txt |

### 🔒 敏感資料偵測

自動偵測並警告：

- 🔑 API金鑰（OpenAI、Google、GitHub等）
- 🔐 密碼和金鑰
- 🎫 JWT令牌
- 🔒 私鑰（RSA、PGP）
- 💳 信用卡號
- ☁️ AWS憑證
- 🗄️ 資料庫URL

```bash
# 掃描項目敏感資料
clipvault detect 5
```

### ⭐ 收藏與標籤

```bash
# 切換收藏狀態
clipvault favorite 5

# 新增標籤
clipvault tag 5 work important

# 移除標籤
clipvault tag 5 --remove work
```

### 📊 統計分析

```bash
# 快速統計
clipvault stats

# 完整報告
clipvault stats --report
```

### 💾 資料匯出

```bash
# 匯出為JSON
clipvault export json

# 匯出為CSV
clipvault export csv

# 僅匯出收藏
clipvault export json --favorites

# 匯出不包含內容
clipvault export json --no-content
```

---

## 💡 設計理念

### 為什麼零依賴？

ClipVault-Pro 設計輕量且便攜。核心功能僅使用Python標準庫：

- `sqlite3` 資料儲存
- `argparse` 命令列解析
- `threading` 背景監控
- `re` 正規表示式匹配

可選依賴增強體驗：
- `pyperclip` - 跨平台剪貼簿存取
- `rich` - 美觀TUI介面

### 架構設計

```
┌─────────────────────────────────────────────────────────────┐
│                      ClipVault-Pro                           │
├─────────────────────────────────────────────────────────────┤
│  CLI命令列介面  │  TUI儀表板  │  背景監控器                   │
├─────────────────────────────────────────────────────────────┤
│  分類器  │  搜尋引擎  │  敏感資料偵測器                       │
├─────────────────────────────────────────────────────────────┤
│              SQLite 資料庫 (clipboard.db)                    │
└─────────────────────────────────────────────────────────────┘
```

### 後續規劃

- [ ] 雲端同步支援
- [ ] 敏感項目加密
- [ ] 自訂分類器外掛系統
- [ ] Web儀表板
- [ ] 行動端配套應用

---

## 📦 安裝與部署

### 開發環境設定

```bash
# 複製儲存庫
git clone https://github.com/gitstq/clipvault-pro.git
cd clipvault-pro

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或: venv\Scripts\activate  # Windows

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest tests/ -v

# 帶覆蓋率執行
pytest tests/ --cov=clipvault
```

### 設定說明

設定檔位於 `~/.config/clipvault/config.json`：

```json
{
  "monitor": {
    "enabled": true,
    "interval": 0.5,
    "max_history": 1000
  },
  "detection": {
    "sensitive_patterns": true,
    "alert_on_sensitive": true
  },
  "tui": {
    "theme": "dark",
    "page_size": 20
  }
}
```

---

## 🤝 貢獻指南

歡迎貢獻！開始方式：

1. **Fork** 本儲存庫
2. **建立** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 變更 (`git commit -m 'feat: 新增新功能'`)
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **提交** Pull Request

### 提交規範

遵循 [約定式提交](https://www.conventionalcommits.org/zh-hant/)：

- `feat:` 新功能
- `fix:` 問題修復
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關
- `chore:` 維護任務

---

## 📄 開源授權

本專案基於 **MIT 授權條款** 開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  由 ClipVault 團隊用 ❤️ 打造
</p>
