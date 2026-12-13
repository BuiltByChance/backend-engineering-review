# 服务端开发与测试 · 从头学

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)

从自己电脑启动一个程序开始。读者请求一本书，跟着它走过路由、处理函数、数据和测试。

## 先完成一件小事　把一次查书写成接口

[打开终端、进入目录、读命令、停止服务](basics/terminal.md) → [Python 变量、缩进、列表、字典和循环](basics/python.md) → [Python 函数、导入、多个返回值和异常](basics/python-call.md) → [类、对象、虚拟环境和依赖安装](basics/python-env.md) → [从本机地址到 HTTP 请求与 JSON 响应](basics/network.md) → [Flask](flask.md)

让 Flask 返回一本书，换成不存在的编号，解释为什么进入另一条路径。

## 逐篇学习

第一次读代码，先按 [基础课目录](basics/README.md) 选择要补的写法。每篇开头给出本篇会用到的基础。遇到长程序先跟一组明确输入，看执行到哪一行时结果发生变化。每篇结尾有一道情境题，先选答案，再展开三种说法的理由，最后独立修改配套程序。

| 顺序 | 这篇解决什么问题 | 动手 |
| ---: | --- | --- |
| 01 | [Web 技术栈里的每一层在一次查书时做了什么](web-stack.md) | [实作 01](../practice/01-stack/README.md#learn-b0102) · [自己试](../practice/01-stack/README.md#try-b0102) |
| 02 | [单体架构里把代码拆成多个文件，为什么还是一个应用](monolith.md) | [实作 01](../practice/01-stack/README.md#learn-b0101) · [自己试](../practice/01-stack/README.md#try-b0101) |
| 03 | [Linux 上怎样从一个目录启动服务，再确认哪个程序在回答](linux.md) | [实作 01](../practice/01-stack/README.md#learn-b0105) · [自己试](../practice/01-stack/README.md#try-b0105) |
| 04 | [Windows 上让一份网页可访问，应该看文件、进程还是服务](windows.md) | [实作 01](../practice/01-stack/README.md#learn-b0106) · [自己试](../practice/01-stack/README.md#try-b0106) |
| 05 | [PHP 怎样把网址里的书号换成浏览器看得见的标题](php.md) | [实作 01](../practice/01-stack/README.md#learn-b0109) · [自己试](../practice/01-stack/README.md#try-b0109) |
| 06 | [Apache HTTP Server 怎样从一个网址找到 index.php](apache-httpd.md) | [实作 01](../practice/01-stack/README.md#learn-b0107) · [自己试](../practice/01-stack/README.md#try-b0107) |
| 07 | [MySQL 从登录、建表、查询走到第一次事务回滚](mysql.md) | [实作 01](../practice/01-stack/README.md#learn-b0108) · [自己试](../practice/01-stack/README.md#try-b0108) |
| 08 | [LAMP 怎样把 Linux、Apache、MySQL 和 PHP 接成一个查书站](lamp.md) | [实作 01](../practice/01-stack/README.md#learn-b0103) · [自己试](../practice/01-stack/README.md#try-b0103) |
| 09 | [WAMP 在 Windows 上，为什么终端能查书，换成 Apache 就失败](wamp.md) | [实作 01](../practice/01-stack/README.md#learn-b0104) · [自己试](../practice/01-stack/README.md#try-b0104) |
| 10 | [Python 从一行 print 写到能读文件的借阅统计](python.md) | [实作 02](../practice/02-cli/README.md#learn-b0111) · [自己试](../practice/02-cli/README.md#try-b0111) |
| 11 | [Perl 变量前的 $、@、% 怎样带你读懂一份借阅报表](perl.md) | [实作 02](../practice/02-cli/README.md#learn-b0110) · [自己试](../practice/02-cli/README.md#try-b0110) |
| 12 | [Python Web 框架怎样把浏览器的一次访问交给你的函数](python-web.md) | [实作 03](../practice/03-django/README.md#learn-b0501) · [自己试](../practice/03-django/README.md#try-b0501) |
| 13 | [Flask 从一个能打开的网址，写到能拒绝超借的接口](flask.md) | [实作 04](../practice/04-flask/README.md#learn-b0503) · [自己试](../practice/04-flask/README.md#try-b0503) |
| 14 | [后端测试要回答“收到拒绝后，库存还对吗”](backend-testing.md) | [实作 04](../practice/04-flask/README.md#learn-b0801) · [自己试](../practice/04-flask/README.md#try-b0801) |
| 15 | [单元测试怎样把“每次能借几本”单独拿出来验证](unit-testing.md) | [实作 04](../practice/04-flask/README.md#learn-b0802) · [自己试](../practice/04-flask/README.md#try-b0802) |
| 16 | [pytest 怎样找到测试、解释失败，并给每一条用例准备新库存](pytest.md) | [实作 04](../practice/04-flask/README.md#learn-b0804) · [自己试](../practice/04-flask/README.md#try-b0804) |
| 17 | [Django 怎样把数据库中的两本书变成能点击的目录](django.md) | [实作 03](../practice/03-django/README.md#learn-b0502) · [自己试](../practice/03-django/README.md#try-b0502) |
| 18 | [SQLAlchemy 先把一行书记录读成对象，再让两次修改一起成功](sqlalchemy.md) | [实作 05](../practice/05-fastapi/README.md#learn-b0704) · [自己试](../practice/05-fastapi/README.md#try-b0704) |
| 19 | [FastAPI 怎样分清路径上的 1、问号后的 1 和正文中的 1](fastapi.md) | [实作 05](../practice/05-fastapi/README.md#learn-b0504) · [自己试](../practice/05-fastapi/README.md#try-b0504) |
| 20 | [集成测试怎样发现“接口说成功，换个连接却找不到记录”](integration-testing.md) | [实作 05](../practice/05-fastapi/README.md#learn-b0805) · [自己试](../practice/05-fastapi/README.md#try-b0805) |
| 21 | [端到端测试从“借一本”按钮出发，为什么还要刷新一次](e2e-testing.md) | [实作 05](../practice/05-fastapi/README.md#learn-b0806) · [自己试](../practice/05-fastapi/README.md#try-b0806) |
| 22 | [Go 从一份库存表写到能同时处理借书请求的服务器](go.md) | [实作 06](../practice/06-go/README.md#learn-b0505) · [自己试](../practice/06-go/README.md#try-b0505) |

---

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)
