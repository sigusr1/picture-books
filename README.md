# 书架

一个可持续添加新内容的静态书架网站：绘本与朗读视频。仓库使用 GitHub Pages 托管，每本书、每条朗读有独立链接，PDF 可按书目配置。

- 书架首页：https://picture-books.coderhuo.tech/
- 《美丽的越王城》：https://picture-books.coderhuo.tech/books/yuewangcheng/

## 当前书目

| 绘本 | 页数 | 阅读 | PDF |
|---|---:|---|---|
| 美丽的越王城 | 9 | `books/yuewangcheng/` | — |

## 当前朗读

| 朗读 | 时长 | 页面 |
|---|---|---|
| 树叶是大自然的舞者 | 30 秒 | `reading/daziran-fangxie/` |

## 添加下一条朗读

1. 新建 `reading/<英文短名>/`，放入 `index.html`、视频 mp4、播放封面 `poster.jpg` 与书架封面 `cover.jpg`（纯竖帧）；可选整页淡背景 `bg-page.jpg`。
2. 在 `catalog.json` 的 `readings` 数组增加 slug、标题、副题、简介、时长与日期。
3. 运行 `python3 build_site.py`，重建书架首页与朗读目录页 `reading/index.html`。

## 添加下一本绘本

1. 新建 `books/<英文短名>/`，放入在线版 `index.html` 和书架封面 `cover.jpg`；图片使用书内相对路径，可另放自包含的 `offline.html` 与 PDF。
2. 在 `catalog.json` 的 `books` 数组增加书名、短名、简介、页数和封面；需要 PDF 时再配置文件名。
3. 在仓库根目录运行 `python3 build_site.py`，脚本会验证书目文件并重新生成书架首页。
4. 检查书架和新书页面后，再提交、推送更新。

每本书的插画和排版源文件也可保存在自己的目录中，互不影响。`**/assets/optimized/` 是在线版实际引用的图片，需要入库；`**/book.fragment.html` 仅用于会话预览，不入库。

## 构建

```bash
python3 build_site.py
```

《美丽的越王城》的单书构建、插画模型和实景参考见 `books/yuewangcheng/README.md`。
