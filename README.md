# 服务端开发与测试实战笔记

从自己电脑启动一个程序开始。读者请求一本书，跟着它走过路由、处理函数、数据和测试。

**第一次学**　[从保存文件、运行命令开始](learn/basics/README.md)　·　[看懂术语和符号](learn/basics/symbols.md)　·　[逐步看](learn/walk.md)　·　[第 1 篇　Web 技术栈里的每一层在一次查书时做了什么](learn/web-stack.md)　·　[全部 22 篇讲解](learn/README.md)

**短路线**　[把一次查书写成接口](learn/README.md)　让 Flask 返回一本书，换成不存在的编号，解释为什么进入另一条路径。

从一次图书查询出发，先给 Linux 和 Windows 准备服务，再处理一份离线借阅流水。然后用 Django 做页面、Flask 写请求规则、FastAPI 与 SQLAlchemy 实现持久化，最后用 Go 验收并发请求。每个目录自成一份实验。

**先修与工具**　能读 HTTP 状态码，了解变量、函数和基本 SQL。第 1、2、6 章的运行环境分别列在章内。Python 章节推荐 3.13。在每个 Python 章节目录运行 `python -m venv .venv`，新终端先激活对应环境。PowerShell 使用 `.\.venv\Scripts\Activate.ps1`，Bash 使用 `source .venv/bin/activate`。也可直接用该目录内的 Python 可执行文件替代命令中的 python。练习环境、数据库与口令仅保留在本机。

**选一条路线**　想先完成 API，可直接做第 4、5 章。想把服务器、网页和数据库连起来，先做第 1、3 章。排查并发库存就对照第 5、6 章的写入边界。

[下载源码与笔记 ZIP](https://github.com/BuiltByChance/backend-engineering-review/archive/refs/heads/main.zip)　·　[首次运行指南](https://github.com/BuiltByChance/web-protocols-review/blob/main/GETTING_STARTED.md)　·　[按词查找](practice/index.md)　·　[闭卷自测](practice/quiz.md)　·　[离线阅读](https://github.com/BuiltByChance/backend-engineering-review/raw/refs/heads/main/workshop.html)　·　[18 个专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)

**6 章 · 22 个条目 · 22 道分项练习与对应解法 · 1 道改错挑战 · 1 项综合验收**

## 按技术从头看

先看讲解中的例子，做篇末情境题，对照三种说法的理由。再合上答案自己改一个条件，到配套实作对照源码。

**01　从浏览器请求到 MySQL，搭好第一套查询站**

[Web 技术栈](learn/web-stack.md)　·　[单体架构](learn/monolith.md)　·　[Linux](learn/linux.md)　·　[Windows](learn/windows.md)　·　[PHP](learn/php.md)　·　[Apache HTTP Server](learn/apache-httpd.md)　·　[MySQL](learn/mysql.md)　·　[LAMP](learn/lamp.md)　·　[WAMP](learn/wamp.md)

**02　Perl 与 Python 核对借阅流水**

[Python](learn/python.md)　·　[Perl](learn/perl.md)

**03　Django 从模型和迁移生成可点击的图书目录**

[Python Web 框架](learn/python-web.md)　·　[Django](learn/django.md)

**04　Flask 与 pytest 把借阅规则写成可以重复验证的 API**

[Flask](learn/flask.md)　·　[后端测试](learn/backend-testing.md)　·　[单元测试](learn/unit-testing.md)　·　[pytest](learn/pytest.md)

**05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交**

[SQLAlchemy](learn/sqlalchemy.md)　·　[FastAPI](learn/fastapi.md)　·　[集成测试](learn/integration-testing.md)　·　[端到端测试](learn/e2e-testing.md)

**06　Go 用标准库写服务，验证 20 次并发借阅**

[Go 语言](learn/go.md)

## 第一次动手

从仓库下载 ZIP 并解压。准备 Python 3，进入 [practice/02-cli](practice/02-cli/README.md)。

`python report.py loans.tsv`

**通过条件**　101 共 5 本，102 共 1 本。再用 Perl 交叉核对。

## 改错挑战

**[借阅记录没有写成，库存为什么少了一本](practice/challenge/README.md)**　用 SQL 条件更新与一个事务保证库存和借阅记录共同生效，通过独立连接验证并发结果。

在 `practice/challenge` 中先运行检查，观察失败再改代码。初始版本故意保留问题。Python 3.13。已验证初始实现触发失败，参考实现通过同一套 4 项检查。

## 从单体站点到可自动验收的图书服务

各章以对应的章节文件夹为工作目录。先预测结果，再运行示例。完成章末的改写任务后，用下方综合练习检验自己能否脱离原代码。

| 章节 | 完成时能验证什么 | 验证范围 |
| --- | --- | --- |
| [01　从浏览器请求到 MySQL，搭好第一套查询站](practice/01-stack/README.md) | 把 Web 根目录、PHP 处理器、数据库连接和读权限逐层接通，凭返回码定位故障。 | 部分实测 |
| [02　Perl 与 Python 核对借阅流水](practice/02-cli/README.md) | 从参数取得文件，逐行解析、按书号聚合，在格式错误时拒绝给出不完整的统计。 | 实测 |
| [03　Django 从模型和迁移生成可点击的图书目录](practice/03-django/README.md) | 从空数据库建立列表和详情页，并确认命名路由、模板转义和 404 均按预期工作。 | 实测 |
| [04　Flask 与 pytest 把借阅规则写成可以重复验证的 API](practice/04-flask/README.md) | 编写 GET 与 POST 视图，隔离每条测试的库存，验证失败请求不会意外扣减。 | 实测 |
| [05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](practice/05-fastapi/README.md) | 定义输入约束，原子扣减库存，失败时回滚，用浏览器确认刷新后仍能看到真实库存。 | 实测 |
| [06　Go 用标准库写服务，验证 20 次并发借阅](practice/06-go/README.md) | 从模块、结构体和 Handler 写到并发验证，保证单进程内两本库存只会发放两次。 | 实测 |

## 独立验收

从空目录重写一个图书借阅服务，支持查库存、借一本和查询失败。库存初始为 2。给出业务函数测试、带数据库的接口测试和一次真实客户端验证。再同时发出多笔请求，记录成功次数与最终库存。

<details>
<summary>判断是否达标</summary>

未知书应能与零库存区分。合法扣减使库存从 2 到 1 到 0，再借返回冲突，失败不新建借阅记录。关掉进程重启后若声称支持持久化，库存仍应为 0。20 个相互竞争的单本请求最多成功两次，不能出现负库存。若出现数据库忙，记录独立故障并处理，不把它伪装成库存不足。最后指出哪些操作依赖一把进程内锁，哪些由数据库保证。

</details>

## 怎样核对

每章开头注明实际验证的环境和边界。章内可展开概念回顾和原始资料。示例使用练习数据，真实系统还需根据版本、权限、容量与部署环境核对。

**离线复习**　解压后打开 `workshop.html`，点「入门 → 动手改代码」试运行简单的网页。可以在代码旁查语法、选择情境题答案并查看理由、在本机记录进度。首次装依赖和查阅外部资料可能需要网络。

## 接着练

[12　关系型、文档型与分布式数据库](https://github.com/BuiltByChance/data-systems-review)　·　[11　微服务、网关与反向代理](https://github.com/BuiltByChance/distributed-services-practice)

[跨专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)　·　[双窗口综合项目](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/project/README.md)

## 补充速查 · 后端框架与服务设计

这里保留跨专题的 66 条知识速查。每个词条都能跳转到配套的完整练习。

[词条索引](index.md)　·　[概念自测](quiz.md)　·　[离线速查](https://github.com/BuiltByChance/backend-engineering-review/raw/refs/heads/main/review.html)　·　[小实验 · 最后一本书与重复申请](lab/README.md)
