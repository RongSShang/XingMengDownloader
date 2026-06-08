# 星萌空间下载器

基于 PyQt6 的桌面下载工具，通过模拟百度 CDN 请求从星萌空间直接拉取文件，内置下载管理器支持暂停/恢复和速度显示。

## ⚡ 功能

- **嵌入式浏览器** — 内置 Chromium 内核，直接浏览 `file.rongshangs.top` 文件列表
- **UA 伪装** — 模拟 `pan.baidu.com` 请求头，绕过限制从百度 CDN 拉取流量
- **下载队列管理** — 支持暂停、恢复、取消，实时显示下载速度和进度
- **一键打包** — PyInstaller 单文件打包，开箱即用

## 🖥️ 界面

```
┌──────────────────────────────────┬──────────────┐
│                                  │  温馨提示    │
│   嵌入式浏览器（星萌空间）       │  下载队列    │
│                                  │  ┌──────┐   │
│                                  │  │ 文件1 │   │
│                                  │  │ ██░░░ │   │
│                                  │  │ 文件2 │   │
│                                  │  └──────┘   │
│                                  │  保存目录    │
└──────────────────────────────────┴──────────────┘
```

## 📋 技术栈

| 项目 | 说明 |
|------|------|
| 语言 | Python 3 |
| GUI | PyQt6 + Qt WebEngine |
| 打包 | PyInstaller（单文件 EXE） |
| 网络 | QWebEngineView，UA 伪装为 `pan.baidu.com` |

## 🚀 构建

```bash
# 安装依赖
pip install pyqt6 pyqt6-webengine pyinstaller pillow

# 一键打包
python build.py
```

输出：`dist/RongShangDownloader.exe`

## 📦 使用

1. 运行 `RongShangDownloader.exe`
2. 在左侧浏览器中找到要下载的文件，点击下载
3. 右侧下载队列显示进度、速度，可暂停/取消
4. 下载完成后点击「打开位置」定位文件

## ⚠️ 注意

- 仅支持逐一下载，不支持多选批量下载
- 默认保存至 `~/Downloads`，可在界面中更改
- UA 伪装依赖目标服务器对 `pan.baidu.com` 的信任策略

## 📝 许可

MIT License

## 🔗 链接

- 文件站：[file.rongshangs.top](http://file.rongshangs.top)
- 开发者博客：[rongshangs.top](http://rongshangs.top)
