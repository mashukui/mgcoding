# 马哥的python小屋

> 从零开始学 Python，通俗易懂的教程，陪你一起成长。

**在线学习：[mgcoding.com](https://mgcoding.com)**

马哥的python小屋是一个面向 Python 初学者的免费学习网站。目前有 **7 章 25 篇**系统教程，从第一行 `print("Hello World")` 一直讲到面向对象；每篇教程都配有可以照着运行的小例子和练习，网站还提供全文搜索、评论交流和 RSS 订阅。

---

## 适合谁

- 完全没有编程基础，想认真学会第一门编程语言的人
- 自学过一点 Python，但基础不牢、想系统补一遍的人
- 需要一份「能照着敲、能跑起来」的入门路线的人

---

## 界面预览

<p align="center">
  <img src="docs/screenshots/home-light.jpg" width="49%" alt="首页（日间模式）">
  <img src="docs/screenshots/home-dark.jpg" width="49%" alt="首页（夜间模式）">
</p>
<p align="center">
  <img src="docs/screenshots/tutorial.jpg" width="72%" alt="教程页">
  <img src="docs/screenshots/mobile.jpg" width="24%" alt="移动端">
</p>

---

## 教程目录

### 第一章 Python 基础

1. [Hello World](https://mgcoding.com/tutorial/hello-world/)
2. [变量与数据类型](https://mgcoding.com/tutorial/variables-and-types/)
3. [字符串](https://mgcoding.com/tutorial/strings/)
4. [数字与运算符](https://mgcoding.com/tutorial/numbers-operators/)
5. [输入与输出](https://mgcoding.com/tutorial/input-output/)

### 第二章 流程控制

1. [条件判断](https://mgcoding.com/tutorial/conditionals/)
2. [循环](https://mgcoding.com/tutorial/loops/)
3. [异常处理](https://mgcoding.com/tutorial/exceptions/)

### 第三章 函数

1. [定义函数](https://mgcoding.com/tutorial/defining-functions/)
2. [函数参数](https://mgcoding.com/tutorial/arguments-deep-dive/)
3. [lambda 与作用域](https://mgcoding.com/tutorial/lambda-and-scope/)
4. [装饰器](https://mgcoding.com/tutorial/decorators/)

### 第四章 数据结构

1. [列表](https://mgcoding.com/tutorial/lists/)
2. [元组与集合](https://mgcoding.com/tutorial/tuples-sets/)
3. [字典](https://mgcoding.com/tutorial/dictionaries/)
4. [推导式与生成器](https://mgcoding.com/tutorial/comprehensions/)

### 第五章 文件与IO

1. [文件读写](https://mgcoding.com/tutorial/file-read-write/)
2. [路径操作](https://mgcoding.com/tutorial/pathlib/)
3. [JSON 与 CSV 处理](https://mgcoding.com/tutorial/json-csv/)

### 第六章 模块与包

1. [import 机制](https://mgcoding.com/tutorial/import/)
2. [常用标准库](https://mgcoding.com/tutorial/standard-library/)
3. [pip 与虚拟环境](https://mgcoding.com/tutorial/pip-venv/)

### 第七章 面向对象

1. [类与对象](https://mgcoding.com/tutorial/classes-objects/)
2. [继承与多态](https://mgcoding.com/tutorial/inheritance/)
3. [魔法方法](https://mgcoding.com/tutorial/magic-methods/)

---

## 项目文章

- [一个零依赖、可维护性拉满的教程站：马哥的python小屋技术拆解](articles/01-技术分享-马哥python小屋架构解析.md)
- [马哥的python小屋使用指南：零基础学 Python 的正确打开方式](articles/02-功能使用-马哥python小屋小白指南.md)

---

## 这个仓库里有什么

| 目录 | 内容 |
|---|---|
| `content/` | 25 篇教程的 Markdown 原文（含 YAML frontmatter） |
| `articles/` | 两篇项目介绍文章 |
| `static/images/` | 站点 Logo 与公众号二维码 |
| `docs/screenshots/` | 网站界面截图（日间/夜间/教程页/移动端） |
| `scripts/` | 截图抓取脚本 |

> 网站源代码维护在私有仓库中，不在本仓库内。本仓库用于沉淀教程内容、展示项目，不作为代码仓库。

### 重新生成截图

```bash
pip install playwright pillow
python -m playwright install chromium   # 本机已安装 Chrome 可跳过
python scripts/capture_screenshots.py
```

脚本默认抓取 `https://mgcoding.com`，输出到 `docs/screenshots/`；也可以用 `--base-url` 指定其他地址。

---

## 关注公众号

<img src="static/images/wechat-qr.png" width="220" alt="马哥的公众号二维码">

---

## 链接

- 网站：<https://mgcoding.com>
- RSS：<https://mgcoding.com/rss.xml>
- GitHub：<https://github.com/mashukui>
- 备案：冀ICP备2026019267号-1

---

## 版权说明

教程内容版权归「马哥的python小屋」所有，欢迎个人学习使用；公众号、网站等平台转载请先联系作者授权。网站代码不开源。

---

© 2026 马哥的python小屋 —— 跟着马哥，把 Python 一点点学明白
