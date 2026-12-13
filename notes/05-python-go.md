# 05　用 Python 与 Go 编写图书接口

[← 上一章](04-node.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-05)　·　[下一章 →](06-services.md)

> 收到格式有误的图书编号时，哪一步会终止处理，数据库还会被查询吗？

<a id="term-01"></a>

## Python Web 框架

**第一次学**　[Python Web 框架怎样把浏览器的一次访问交给你的函数](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/python-web.md)

**边做边看**　[08.03　Django 从模型和迁移生成可点击的图书目录](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/03-django/README.md#learn-b0501)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/03-django/README.md#try-b0501)

把服务器收到的请求分派到 Python 函数或类，并用其返回值构造响应。WSGI 规定传统同步应用与服务器的接口，ASGI 用异步消息接口支持更丰富的连接类型。

**例子**　Flask 应用可以交给 WSGI 服务器运行。需要原生处理 WebSocket 会话时，可采用支持该连接协议的 ASGI 服务器与应用。

**辨析**　框架与承载它的服务器要使用兼容接口。换用异步服务器也不会自动把函数内部的阻塞式调用改为异步调用。

**合上笔记想一想**　为什么把同步框架直接交给异步服务器，未必能处理 WebSocket 会话？

原始资料　[docs.python.org](https://docs.python.org/3/library/wsgiref.html) · [asgi.readthedocs.io](https://asgi.readthedocs.io/en/latest/introduction.html)

<a id="term-02"></a>

## Django

**第一次学**　[Django 怎样把数据库中的两本书变成能点击的目录](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/django.md)

**边做边看**　[08.03　Django 从模型和迁移生成可点击的图书目录](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/03-django/README.md#learn-b0502)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/03-django/README.md#try-b0502)

整合 URL 分派、视图、模板、模型和管理后台。URL 配置按声明顺序尝试匹配，命中后把请求及捕获的参数交给对应视图。

**例子**　声明 `path("books/<int:pk>/", detail)` 后，访问 `/books/42/` 时视图得到整数 `42`，可据此查询图书模型并渲染模板。

**辨析**　先注册能接收任意字符串的动态路径，可能抢先匹配 `/books/new/`。将固定路径放在前面或缩窄转换器范围。

**合上笔记想一想**　为什么新增图书的固定地址会误入详情视图，如何改动路由表？

原始资料　[docs.djangoproject.com · 1](https://docs.djangoproject.com/en/stable/intro/overview/) · [docs.djangoproject.com · 2](https://docs.djangoproject.com/en/stable/topics/http/urls/)

<a id="term-03"></a>

## Flask

**第一次学**　[Flask 从一个能打开的网址，写到能拒绝超借的接口](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/flask.md)

**边做边看**　[08.04　Flask 与 pytest 把借阅规则写成可以重复验证的 API](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#learn-b0503)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#try-b0503)

轻量 WSGI 框架。用装饰器把 URL 规则绑定给 Python 视图函数，再由框架把函数返回值变成 HTTP 响应。数据库访问方式可自行选择。

**例子**　`@app.get("/books/<int:book_id>")` 要求这段路径符合整数规则。若只有此路由，请求 `/books/abc` 时将得到 404，视图不会执行。

**辨析**　合法编号也可能查无记录。路由匹配成功后，应用仍需根据查询结果决定是否返回资源缺失。

**合上笔记想一想**　同一个 404 可能在进入视图前和查询数据库后分别发生，如何区分？

原始资料　[flask.palletsprojects.com](https://flask.palletsprojects.com/en/stable/quickstart/)

<a id="term-04"></a>

## FastAPI

**第一次学**　[FastAPI 怎样分清路径上的 1、问号后的 1 和正文中的 1](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/fastapi.md)

**边做边看**　[08.05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#learn-b0504)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#try-b0504)

使用 Python 类型标注描述输入，借助 Pydantic 对参数进行解析与校验，并能把参数约束写入自动生成的 API 文档。

**例子**　路由 `/books/{book_id}` 声明 `book_id: int` 时，`42` 会转换成整数。传入 `abc` 默认得到 422 校验错误，处理函数不会执行。

**辨析**　类型正确只表明输入符合声明。编号是否存在、当前读者能否借到这本书仍由业务代码判断。

**合上笔记想一想**　为什么 `/books/abc` 与 `/books/999` 可能走完全不同的错误处理流程？

原始资料　[fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/)

<a id="term-05"></a>

## Go 语言（Golang）

**第一次学**　[Go 从一份库存表写到能同时处理借书请求的服务器](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/go.md)

**边做边看**　[08.06　Go 用标准库写服务，验证 20 次并发借阅](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/06-go/README.md#learn-b0505)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/06-go/README.md#try-b0505)

静态类型的编译型语言。标准库 `net/http` 定义了处理器接口，函数可以接收响应写入器与请求对象，完成路由处理和响应输出。

**例子**　使用 `http.HandleFunc` 注册图书查询函数后，多个客户端可并发进入处理逻辑。每次请求的编号适合保存在函数局部变量中。

**辨析**　多个处理器共享可变的内存库存时要同步读写。可以在测试中使用 `go test -race` 检查实际运行路径上发生的数据竞争。

**合上笔记想一想**　为什么开发机上按顺序查书正常，并不能证明并发修改同一份库存是安全的？

原始资料　[pkg.go.dev](https://pkg.go.dev/net/http) · [go.dev](https://go.dev/doc/articles/race_detector)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

给 `/books/42` 与 `/books/abc` 各画一条路径。Flask 的整数路径转换器可在匹配阶段排除后者，FastAPI 的整数类型声明会触发输入校验。再用格式正确却不存在的 `/books/999` 检查业务层能否区分无效输入与资源缺失。

</details>

[← 上一章](04-node.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-05)　·　[下一章 →](06-services.md)
