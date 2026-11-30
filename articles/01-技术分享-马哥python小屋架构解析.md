# 一个零依赖、可维护性拉满的教程站：马哥的python小屋技术拆解

> 马哥的python小屋（https://mgcoding.com）是一个面向 Python 初学者的免费学习网站，目前有 7 章 25 篇教程、完整的评论社区和用户系统。本文从技术角度拆解它的架构设计与实现细节，聊聊「小项目也能做得很工程化」这件事。

---

## 一、总体架构

```
浏览器 (原生 HTML/CSS/JS + Jinja2 模板)
        │
        ▼
Cloudflare（免费 HTTPS + CDN 边缘缓存）
        │
        ▼
Waitress（Windows Server 2022 上的 WSGI 服务器，端口 8008）
        │
        ▼
Flask 应用（工厂模式）
   ├── 路由层：首页 / 教程页 / 认证 / 评论 API / SEO 路由
   ├── 评论 API：SSR 预渲染 + AJAX 提交 + IP 限流
   └── 用户系统：Flask-Login + 密码哈希 + 邮箱重置
        │
        ▼
数据层
   ├── SQLite（评论、用户，Flask-SQLAlchemy）
   └── 文件系统（content/ 下的 Markdown + YAML frontmatter）
```

技术选型一句话：内容用 Markdown 文件管理，互动数据用 SQLite，渲染全部在服务端完成，前端零框架。

| 层面 | 选型 | 关键理由 |
|---|---|---|
| Web 框架 | Flask（应用工厂） | 轻量、可测试、生态成熟 |
| 数据库 | SQLite + SQLAlchemy | 零配置部署，评论量级绰绰有余 |
| 内容存储 | Markdown 文件 + YAML frontmatter | 博主直接改文件，Git 版本控制，无需后台 |
| Markdown 渲染 | Python-Markdown + Pygments（服务端） | 无 JS 高亮库，无 FOUC（样式闪烁） |
| 前端 | 原生 HTML/CSS/JS | 页面类型少，框架开销没必要 |
| 部署 | Waitress + Cloudflare | Windows 服务器上的纯 Python 方案 |

---

## 二、内容管线：Markdown 文件 + 内存缓存热更新

这是整个站点最有意思的设计：内容即文件，缓存靠 mtime。

每篇教程是一个 `.md` 文件，YAML frontmatter 携带元数据：

```markdown
---
title: Hello World —— 你的第一个 Python 程序
description: 从零开始，安装 Python，运行第一行代码……
date: 2026-01-15
---
```

### slug 与排序规则

文件名与目录名的 `NN-` 前缀同时决定排序和 URL，不用维护任何索引表：

```
content/
├── 01-python-basics/          # 目录前缀 → 章节排序
│   ├── 01-hello-world.md      # 文件前缀 → 节排序
│   └── 02-variables-and-types.md

slug 生成：01-hello-world.md → "hello-world"
URL 映射：/tutorial/hello-world/ → content/01-python-basics/01-hello-world.md
```

章节名、章节序号（第X章）、节序号（第X节）都在扫描时自动生成，中文数字转换（1 → "一"）也由代码完成。新增一篇教程，就是往目录里扔一个文件。

### 缓存策略：mtime 校验

```python
def _needs_refresh() -> bool:
    for root, _dirs, files in os.walk(Config.CONTENT_DIR):
        for f in files:
            if f.endswith('.md'):
                mtime = os.path.getmtime(os.path.join(root, f))
                if path not in _mtimes or _mtimes[path] != mtime:
                    return True
    return False
```

- 生产环境：`os.walk` 一次毫秒级，mtime 没变就直接命中缓存，零解析开销；
- 开发环境：改了文件 mtime 就变，自动重扫，改完刷新就生效，不用重启。

开发时改完即生效、生产上零解析开销，比上 Redis 或文件锁这类方案省事多了。

---

## 三、渲染层：服务端 Markdown + Pygments

Markdown 渲染在服务端完成，扩展配置：

```python
html_content = markdown.markdown(
    post.content,
    extensions=['fenced_code', 'codehilite', 'tables', 'toc'],
    extension_configs={'codehilite': {'css_class': 'codehilite', 'guess_lang': False}},
)
```

- Pygments 高亮在服务端生成：HTML 一次性输出，不会出现「先加载 JS 再闪一下才高亮」的 FOUC，对 SEO 也友好；
- TOC（目录）直接从渲染结果里正则提取 `<h2>` 生成，纯文本标签再经 `unescape` 还原；
- 文章里的代码块还配了一键复制按钮（copy-code.js），对初学者很实用。

---

## 四、评论系统：SSR + AJAX 双通道

评论的加载和提交走了两条路：首次加载由服务端渲染，提交走 AJAX。

```
首次加载 (SSR)              提交 (AJAX)
GET /tutorial/<slug>/       POST /api/comments
   │  SQL 查评论                 │  客户端校验
   │  Jinja2 渲染（自动转义）      │  Flask 校验 + 限流
   ▼                           ▼  写入 SQLite
   完整 HTML                  返回 JSON → JS 插入 DOM 顶部
```

### 数据模型：支持嵌套回复

```python
class Comment(db.Model):
    tutorial_slug = db.Column(db.String(200), nullable=False, index=True)
    author_name   = db.Column(db.String(80), nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    parent_id     = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=True)
    reply_to_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    reply_to_name = db.Column(db.String(80), nullable=True)
```

自关联 `parent_id` 实现一级回复，`reply_to_name` 用于「@谁」的展示。评论关联用户（`user_id`），用户改名或换头像后，历史评论会通过 `to_dict()` 实时取最新的昵称和头像，不会留下旧资料。

### 防刷与安全

- IP 频率限制：内存字典记录每 IP 最后评论时间，10 秒内禁止重复提交，直接返回 429：
  ```python
  _comment_timestamps: dict[str, datetime] = {}
  def check_rate_limit(ip: str) -> bool:
      now = datetime.now(BEIJING_TZ)
      last = _comment_timestamps.get(ip)
      if last and (now - last).total_seconds() < Config.COMMENT_RATE_LIMIT_SECONDS:
          return False
      _comment_timestamps[ip] = now
      return True
  ```
- XSS 防护：服务端渲染走 Jinja2 自动转义；AJAX 插入用 `createTextNode` 构造文本节点；
- SQL 注入：全程 SQLAlchemy ORM 参数化查询，无字符串拼接 SQL；
- 评论必须登录（Flask-Login 的 `@login_required`），从源头挡住绝大多数匿名垃圾。

---

## 五、用户系统：注册 → 验证码 → 密码重置 → 头像

### 认证链路

- 注册/登录：用户名+邮箱+密码，校验含算术验证码（防机器人）。验证码答案存 session，用一次即销毁：
  ```python
  def _new_captcha(purpose: str) -> str:
      left, right = random.randint(2, 9), random.randint(1, 9)
      session[f'{purpose}_captcha_answer'] = str(left + right)
      return f'{left} + {right} = ?'
  ```
- 密码安全：werkzeug 的 `generate_password_hash`（自带随机盐），数据库中不存明文；
- 忘记密码：`itsdangerous.URLSafeTimedSerializer` 签发带 30 分钟时效的签名 token，邮件里附重置链接，收到即验签（`SignatureExpired` / `BadSignature` 分别处理），比存数据库里的重置码更干净；
- 邮件发送：QQ 邮箱 SMTP（587 + STARTTLS），纯标准库 `smtplib` + `EmailMessage`，没引第三方邮件库；
- 头像上传：PIL 做「EXIF 方向校正 → RGBA 白底合成 → 居中裁切 256×256 → JPEG 压缩」，原图经过这些处理，落盘只有几十 KB：
  ```python
  image.thumbnail((512, 512), Image.Resampling.LANCZOS)
  image = ImageOps.fit(image, (256, 256), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
  ```

### 时区处理

统一用东八区（`BEIJING_TZ = timezone(timedelta(hours=8))`），`created_at` 默认值直接取北京时间，展示层零转换。单一时区就得这么干，比存 UTC 再到处换算少踩一半坑。

---

## 六、搜索：内存全文检索 + 打分排序

25 篇教程量级下，全文搜索用一个内存循环 + 加权打分就够：

| 匹配位置 | 权重 |
|---|---|
| 标题完全包含 | +10 |
| 标题分词包含 | +3/词 |
| 描述包含 | +5 |
| 正文包含 | +2，每多一次出现额外 +1（封顶 +5） |

命中后从原文截取关键词前后 30/50 字符生成摘要，按总分降序返回前 30 条。这个量级没必要上 Elasticsearch。先测量，再选型。

---

## 七、SEO 工程：一个 Python 文件的完整矩阵

SEO 这块站点做得很全，而且全部是动态生成：

- sitemap.xml：遍历内容自动生成全部 URL，`lastmod` 取自教程日期；
- rss.xml：标准 RSS 2.0，`pubDate` 用 +0800 时区；
- robots.txt：放行 `/tutorial/`，屏蔽 `/api/` 和登录注册；
- 每页带 canonical 和 OG 标签，静态页（关于/协议/隐私）也进 sitemap；
- 接入了百度统计，页脚备案号齐全（冀ICP备2026019267号-1）。

实测线上响应头：

```
strict-transport-security: max-age=63072000
x-content-type-options: nosniff
x-frame-options: SAMEORIGIN
referrer-policy: strict-origin-when-cross-origin
permissions-policy: camera=(), microphone=(), geolocation=()
```

这些安全头一个不缺。

---

## 八、前端：CSS 变量设计系统，零预处理器

「Warm Study Room（暖色书房）」风格：暖纸底色 + Python 蓝主色 + 暖金黄点缀。全部通过 CSS 自定义属性驱动：

```css
:root {
    --color-primary: #2d5f8a;      /* 深蓝 */
    --color-accent: #f0c830;       /* 暖金 */
    --color-bg: #fdfaf5;           /* 暖白底 */
    --space-1: 0.25rem;            /* 8px 网格 */
    --shadow-md: ...;
}
```

- 布局：CSS Grid 双栏（侧边栏 + 内容区），断点 1024/768/480 响应式；
- 暗色模式：`theme.js` 切换 `data-theme` 属性 + localStorage 持久化，CSS 变量体系改一套值即可；
- 动效：评论滑入、卡片上浮、`cubic-bezier` 缓动曲线统一管理；
- 细节：代码块复制按钮、回到顶部按钮、移动端汉堡菜单。

---

## 九、部署与性能：小成本跑到 130ms

架构：Windows Server 2022 + Waitress + Cloudflare。

- Waitress 是纯 Python 的 WSGI 服务器，Windows 上开箱即用，一条命令启动：
  ```powershell
  waitress-serve --host=0.0.0.0 --port=8008 wsgi:app
  ```
- Cloudflare 免费提供 HTTPS 和全球 CDN；
- `ProxyFix` 中间件正确还原 `X-Forwarded-Proto`，保证 `url_for(_external=True)` 生成的 URL 都是 https；
- 实测：TTFB 约 130ms，整页 150ms（Cloudflare 边缘 + SQLite 本地查询）。

一次教程页请求 = 一次 mtime 扫描（毫秒级）+ 一次 SQLite 索引查询 + 模板渲染。没有缓存框架、没有 Redis，但就是快，因为最费时的解析已经被缓存挡掉了。

---

## 十、选型反思：为什么这么做

**为什么不用前后端分离？** 全站只有首页、教程页、认证页三种页面类型，服务端渲染天然 SEO 友好、首屏即内容，单文件 `app.py`（约 590 行）就能讲清全站逻辑。引入 Vue/React 只会多一层构建、多一份维护成本。

**为什么不用 MySQL/PostgreSQL？** 数据量级是「评论 + 用户」，SQLite 单文件备份、零运维，`instance/comments.db` 只有 36KB。

**为什么评论要登录？** 开放匿名评论，撑不了多久就会被广告淹没。登录 + 算术验证码 + 10 秒限流，成本最低，效果也够。

**踩过的坑 / 可改进点：**
- 静态资源目前没有 gzip/brotli 压缩（CSS 88KB），Cloudflare 面板开一下即可；
- `sitemap.xml` 的 `lastmod` 应改用文件 mtime 而非发布日期；
- 内存限流器重启即失效，量大后可换 SQLite 记录 + 定期清理。

---

## 结语

这个站没有用复杂的东西：文件就是内容，mtime 就是缓存，ORM 挡住了 SQL 注入，模板转义挡住了 XSS。每个环节都挑了最简单够用的方案，最后整体却挺工程化。做内容站，架构可以很省，但每个决定都得想清楚为什么。

- 网站：https://mgcoding.com
- 技术栈：Flask / SQLite / Markdown / Pygments / Waitress / Cloudflare
- 内容结构：7 章 25 篇教程，持续更新中
