# 服务端开发与测试 · 自测

[回到专题首页](../README.md)　·　[按词找练习](index.md)

先回答，再展开核对。能解释原理后，回到对应小节，改动一个输入或条件，预测并检查结果。

[改错挑战 · 借阅记录没有写成，库存为什么少了一本](challenge/README.md)

<a id="quiz-01"></a>

## [01　从浏览器请求到 MySQL，搭好第一套查询站](01-stack/README.md)

**1**　三台机器运行同一个包含全部业务的包，为什么仍可算单体？

<details>
<summary>展开核对</summary>

**[单体架构（Monolithic Architecture）](01-stack/README.md#learn-b0101)**　把多个业务模块放在同一个应用中，作为一个整体构建和发布。模块之间可以通过进程内函数调用协作，代码仍然可以分层。

目录、借阅和通知模块一起打成一个包。修改通知文案后，发布流程会替换整份应用。

同一份包可以运行多个副本。判断是否为单体要看能否独立发布，单看机器数或目录数容易误判。

[用具体任务验证](01-stack/README.md#try-b0101)

</details>

**2**　只知道团队采用 Apache、PHP 和 MySQL，能断定所有模块一起发布吗？

<details>
<summary>展开核对</summary>

**[Web 技术栈（Technology Stack）](01-stack/README.md#learn-b0102)**　技术栈指实现和运行一套应用所组合的技术。可以沿请求依次标出操作系统、Web 服务器、应用语言或运行环境、数据存储的职责。

同一套借阅规则既能在 PHP 中实现，也能改写成 Python 服务，两者都可以访问 MySQL。

组件清单只能说明用到了哪些技术。还需查明业务模块如何通信和发布，才能判断架构。

[用具体任务验证](01-stack/README.md#try-b0102)

</details>

**3**　为什么一个使用 LAMP 的网站能在数据库短暂中断时继续返回封面图片？

<details>
<summary>展开核对</summary>

**[LAMP](01-stack/README.md#learn-b0103)**　经典组合由 Linux、Apache、MySQL 和 PHP 构成。Apache 接入 HTTP，PHP 执行业务逻辑，MySQL 保存结构化数据，Linux 提供运行环境。

图书页面的 HTML 来自 PHP 查询结果。封面文件若由 Apache 直接返回，这次图片请求就不用查询 MySQL。

部分组合用 MariaDB 等替代组件，也有资料用 P 代表 Perl 或 Python。部署前要核实实际软件及其版本。

[用具体任务验证](01-stack/README.md#try-b0103)

</details>

**4**　同一份代码在 WAMP 上能跑，移到 Linux 前还要核对哪些环境差异？

<details>
<summary>展开核对</summary>

**[WAMP](01-stack/README.md#learn-b0104)**　把 Windows 用作主机操作系统，搭配 Apache、MySQL 和 PHP。Wampserver 是把这些组件及其管理工具集成在一起的一种发行包。

开发机上可以在多个 PHP 版本之间切换，观察同一段借阅代码能否随目标版本运行。

本地运行通过仍需核对线上 PHP 扩展、文件路径及数据库版本。相同的技术栈缩写可能对应不同配置。

[用具体任务验证](01-stack/README.md#try-b0104)

</details>

**5**　为什么扣库存后再记借阅单时，必须在第一条修改之前划清事务边界？

<details>
<summary>展开核对</summary>

**[MySQL](01-stack/README.md#learn-b0108)**　关系数据库通过 SQL 操作表。使用 InnoDB 时，可把多条数据修改放进同一个显式事务，再选择整体提交或回滚。

开启事务后扣减一本库存，再写一条借阅记录。第二步失败时应用主动执行 `ROLLBACK`，撤销本次扣减。

自动提交开启时，单独执行的成功语句通常各自提交。后续写入失败不会自动撤销之前已经提交的修改。

[用具体任务验证](01-stack/README.md#try-b0108)

</details>

**6**　为什么单独限制报表任务的 CPU 预算后，数据库仍可能遇到磁盘竞争？

<details>
<summary>展开核对</summary>

**[Linux](01-stack/README.md#learn-b0105)**　Linux 内核管理进程、内存和设备。服务器发行版在此基础上提供用户空间工具，应用和数据库进程共同使用主机资源。

在 cgroup v2 中为报表进程组设置 `cpu.max` 预算，观察限额生效时批处理用时的变化。

CPU 配额限制一个周期内可用的处理时间。磁盘写入和内存占用仍需分别观察。

[用具体任务验证](01-stack/README.md#try-b0105)

</details>

**7**　为什么开发者在终端能读到的配置文件，后台服务却可能读不到？

<details>
<summary>展开核对</summary>

**[Windows](01-stack/README.md#learn-b0106)**　Windows 可以通过服务控制管理器管理后台程序。服务可配置为随系统启动，并在指定账户下运行，无须保持交互式桌面会话。

把 Apache 注册成自动启动的服务。重启后，即使开发者尚未登录，服务也能按配置启动并监听端口。

交互式终端与服务进程使用的账户可能不同。能手工启动却无法作为服务读取文件时，先核对运行身份和目录权限。

[用具体任务验证](01-stack/README.md#try-b0106)

</details>

**8**　为什么查看网页源代码时会看到转义后的书名，却看不到 PHP 表达式？

<details>
<summary>展开核对</summary>

**[PHP](01-stack/README.md#learn-b0109)**　PHP 可在服务器端执行嵌入模板的代码，将表达式结果与模板文本组合成响应。配置正确时，浏览器收到的是输出内容。

在 HTML 文本位置写 `<?= htmlspecialchars($title) ?>`。书名包含 `A & B` 时，源代码中会出现 `A &amp; B`，页面显示原书名。

输出编码取决于嵌入位置。在 HTML 文本中使用的处理方式不能直接套到脚本或 URL 中。

[用具体任务验证](01-stack/README.md#try-b0109)

</details>

**9**　两个域名共用一个 IP 时，Apache 依据什么选择返回哪个首页？

<details>
<summary>展开核对</summary>

**[Apache HTTP Server（Apache Web Server）](01-stack/README.md#learn-b0107)**　Web 服务器先按地址和端口确定一组候选虚拟主机，再根据请求主机名匹配站点。站点可以配置不同的文档根目录或处理程序。

`books.example.org` 和 `help.example.org` 解析到同一地址。各自设置 `ServerName` 和 `DocumentRoot` 后，访问相同路径也可返回不同首页。

虚拟主机配置不会自动创建 DNS 记录。域名须先能解析到正确的服务器。

[用具体任务验证](01-stack/README.md#try-b0107)

</details>

<a id="quiz-02"></a>

## [02　Perl 与 Python 核对借阅流水](02-cli/README.md)

**10**　希望只显示匹配行时，为什么这里选 `-n` 并显式调用 `print`？

<details>
<summary>展开核对</summary>

**[Perl](02-cli/README.md#learn-b0110)**　Perl 是通用脚本语言，常用于处理文本和维护早期 Web 应用。命令行选项 `-n` 可以为输入逐行建立循环，`-e` 指定待执行的代码。

在 Bash 中运行 `perl -ne 'print if /OVERDUE/' loans.log`，输出包含大写标记的日志行。

`-n` 需要显式输出，`-p` 会自动打印处理后的行。筛选记录时混用两者可能多输出内容。

[用具体任务验证](02-cli/README.md#try-b0110)

</details>

**11**　仅仅导入到期日计算函数，为什么也可能意外启动整批提醒任务？

<details>
<summary>展开核对</summary>

**[Python](02-cli/README.md#learn-b0111)**　Python 用模块组织可复用函数和类型。把业务计算写进独立模块，可供 Web 请求处理器和定时任务共同调用。

在 `loans.py` 定义 `due_date`，两个入口都执行 `from loans import due_date`，相同输入按同一套规则计算到期日。

模块首次导入时会执行顶层语句。批量发送到期提醒这类操作应放入函数，由指定入口明确触发。

[用具体任务验证](02-cli/README.md#try-b0111)

</details>

<a id="quiz-03"></a>

## [03　Django 从模型和迁移生成可点击的图书目录](03-django/README.md)

**12**　为什么把同步框架直接交给异步服务器，未必能处理 WebSocket 会话？

<details>
<summary>展开核对</summary>

**[Python Web 框架](03-django/README.md#learn-b0501)**　把服务器收到的请求分派到 Python 函数或类，并用其返回值构造响应。WSGI 规定传统同步应用与服务器的接口，ASGI 用异步消息接口支持更丰富的连接类型。

Flask 应用可以交给 WSGI 服务器运行。需要原生处理 WebSocket 会话时，可采用支持该连接协议的 ASGI 服务器与应用。

框架与承载它的服务器要使用兼容接口。换用异步服务器也不会自动把函数内部的阻塞式调用改为异步调用。

[用具体任务验证](03-django/README.md#try-b0501)

</details>

**13**　为什么新增图书的固定地址会误入详情视图，如何改动路由表？

<details>
<summary>展开核对</summary>

**[Django](03-django/README.md#learn-b0502)**　整合 URL 分派、视图、模板、模型和管理后台。URL 配置按声明顺序尝试匹配，命中后把请求及捕获的参数交给对应视图。

声明 `path("books/<int:pk>/", detail)` 后，访问 `/books/42/` 时视图得到整数 `42`，可据此查询图书模型并渲染模板。

先注册能接收任意字符串的动态路径，可能抢先匹配 `/books/new/`。将固定路径放在前面或缩窄转换器范围。

[用具体任务验证](03-django/README.md#try-b0502)

</details>

<a id="quiz-04"></a>

## [04　Flask 与 pytest 把借阅规则写成可以重复验证的 API](04-flask/README.md)

**14**　同一个 404 可能在进入视图前和查询数据库后分别发生，如何区分？

<details>
<summary>展开核对</summary>

**[Flask](04-flask/README.md#learn-b0503)**　轻量 WSGI 框架。用装饰器把 URL 规则绑定给 Python 视图函数，再由框架把函数返回值变成 HTTP 响应。数据库访问方式可自行选择。

`@app.get("/books/<int:book_id>")` 要求这段路径符合整数规则。若只有此路由，请求 `/books/abc` 时将得到 404，视图不会执行。

合法编号也可能查无记录。路由匹配成功后，应用仍需根据查询结果决定是否返回资源缺失。

[用具体任务验证](04-flask/README.md#try-b0503)

</details>

**15**　为什么大量正常借阅用例都通过，仍无法排除库存被扣成负数的可能？

<details>
<summary>展开核对</summary>

**[后端测试（Backend Testing）](04-flask/README.md#learn-b0801)**　按风险和依赖范围组织验证。业务规则可在进程内快速检查，持久化与事务需要验证真实协作，关键用户流程还要确认对外可观察的结果。

先验证零库存时拒绝借阅，再通过数据库检查失败是否回滚，最后从读者页面确认失败后仍没有新增记录。

用例数量无法说明高风险路径是否被验证。超时重试、并发竞争和异常回滚通常需要刻意设计输入与观测点。

[用具体任务验证](04-flask/README.md#try-b0801)

</details>

**16**　一个完全使用内存仓库的测试通过后，哪些数据访问问题仍然可能存在？

<details>
<summary>展开核对</summary>

**[单元测试（Unit Testing）](04-flask/README.md#learn-b0802)**　隔离一个函数或对象，在可控输入下检查输出和必要的副作用。用测试替身代替外部依赖，使失败能指向具体业务规则。

让库存替身返回零，调用借阅服务，断言结果为“不可借”且保存借阅记录的函数从未被调用。

替身按测试预先定义的方式响应。它无法证明 SQL、真实表结构或事务隔离行为正确。

[用具体任务验证](04-flask/README.md#try-b0802)

</details>

**17**　一条用例单跑通过，放进整个测试集后失败，为什么要先检查 fixture 的作用域？

<details>
<summary>展开核对</summary>

**[pytest（PyTest，Python）](04-flask/README.md#learn-b0804)**　测试函数可按参数名请求 fixture，由 pytest 准备数据或资源。使用 `yield` 的 fixture 可把清理逻辑安排在测试结束后执行。

给每个测试准备初始库存为一的内存仓库，先运行成功借阅用例，再运行库存不足用例，两个测试分别设置自己的初始状态。

扩大 fixture 作用域可以减少初始化成本，但共享可变数据会引入顺序依赖。若只在整套运行时失败，应检查共享状态和清理方式。

[用具体任务验证](04-flask/README.md#try-b0804)

</details>

<a id="quiz-05"></a>

## [05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](05-fastapi/README.md)

**18**　为什么 `/books/abc` 与 `/books/999` 可能走完全不同的错误处理流程？

<details>
<summary>展开核对</summary>

**[FastAPI](05-fastapi/README.md#learn-b0504)**　使用 Python 类型标注描述输入，借助 Pydantic 对参数进行解析与校验，并能把参数约束写入自动生成的 API 文档。

路由 `/books/{book_id}` 声明 `book_id: int` 时，`42` 会转换成整数。传入 `abc` 默认得到 422 校验错误，处理函数不会执行。

类型正确只表明输入符合声明。编号是否存在、当前读者能否借到这本书仍由业务代码判断。

[用具体任务验证](05-fastapi/README.md#try-b0504)

</details>

**19**　两个同时执行的借阅任务为什么不宜共用一个会话，即使它们访问同一数据库？

<details>
<summary>展开核对</summary>

**[SQLAlchemy（Python）](05-fastapi/README.md#learn-b0704)**　ORM 层通过 `Session` 管理对象身份、待写入的变更和事务。刷新将变更发送给数据库，提交完成事务，回滚则撤销未提交的写入。

在既有会话中使用 `with session.begin()` 包裹扣库存和新增借阅。正常退出时提交，异常传播出该代码块时回滚。

会话承载可变事务状态。不同线程应使用各自的 `Session`，不同并发异步任务应分别使用 `AsyncSession`。

[用具体任务验证](05-fastapi/README.md#try-b0704)

</details>

**20**　为什么判断扣减是否真正提交时，要从另一事务重新读取数据？

<details>
<summary>展开核对</summary>

**[集成测试（Integration Testing）](05-fastapi/README.md#learn-b0805)**　让多个实际组件共同运行，检查接口契约、对象装配、数据库映射及事务等边界。选择真实依赖的范围取决于本次要验证的行为。

接入隔离的测试数据库，让扣库存成功后写借阅记录时触发受控异常。待业务事务结束，用新事务读取库存，期望仍为一。

若测试自身在结束时统一回滚，可能掩盖业务事务是否正确提交。验证提交结果时要区分测试事务和业务事务。

[用具体任务验证](05-fastapi/README.md#try-b0805)

</details>

**21**　为何看到一次成功提示后，还值得刷新页面重新检查记录？

<details>
<summary>展开核对</summary>

**[端到端测试（E2E，End-to-End Testing）](05-fastapi/README.md#learn-b0806)**　从用户入口操作系统，穿过页面、服务和存储，验证关键任务能否完成。应优先选择少量价值高、跨组件的路径。

用浏览器以测试读者身份借书，等待成功提示。刷新后打开“我的借阅”，确认目标书名仍然出现，并核对数量。

依赖固定休眠时间容易产生偶发失败。使用能够等待条件满足的断言，并为每次运行准备独立的数据。

[用具体任务验证](05-fastapi/README.md#try-b0806)

</details>

<a id="quiz-06"></a>

## [06　Go 用标准库写服务，验证 20 次并发借阅](06-go/README.md)

**22**　为什么开发机上按顺序查书正常，并不能证明并发修改同一份库存是安全的？

<details>
<summary>展开核对</summary>

**[Go 语言（Golang）](06-go/README.md#learn-b0505)**　静态类型的编译型语言。标准库 `net/http` 定义了处理器接口，函数可以接收响应写入器与请求对象，完成路由处理和响应输出。

使用 `http.HandleFunc` 注册图书查询函数后，多个客户端可并发进入处理逻辑。每次请求的编号适合保存在函数局部变量中。

多个处理器共享可变的内存库存时要同步读写。可以在测试中使用 `go test -race` 检查实际运行路径上发生的数据竞争。

[用具体任务验证](06-go/README.md#try-b0505)

</details>
