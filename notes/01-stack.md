# 01　单体应用与经典 Web 技术栈

[目录](../README.md)　·　[本章自测](../quiz.md#test-01)　·　[下一章 →](02-java-web.md)

> 读者打开图书详情时，谁接收请求，谁读取库存，谁决定返回哪些文字？

<a id="term-01"></a>

## 单体架构（Monolithic Architecture）

**第一次学**　[单体架构里把代码拆成多个文件，为什么还是一个应用](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/monolith.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0101)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0101)

把多个业务模块放在同一个应用中，作为一个整体构建和发布。模块之间可以通过进程内函数调用协作，代码仍然可以分层。

**例子**　目录、借阅和通知模块一起打成一个包。修改通知文案后，发布流程会替换整份应用。

**辨析**　同一份包可以运行多个副本。判断是否为单体要看能否独立发布，单看机器数或目录数容易误判。

**合上笔记想一想**　三台机器运行同一个包含全部业务的包，为什么仍可算单体？

原始资料　[Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures)

<a id="term-02"></a>

## Web 技术栈（Technology Stack）

**第一次学**　[Web 技术栈里的每一层在一次查书时做了什么](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/web-stack.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0102)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0102)

技术栈指实现和运行一套应用所组合的技术。可以沿请求依次标出操作系统、Web 服务器、应用语言或运行环境、数据存储的职责。

**例子**　同一套借阅规则既能在 PHP 中实现，也能改写成 Python 服务，两者都可以访问 MySQL。

**辨析**　组件清单只能说明用到了哪些技术。还需查明业务模块如何通信和发布，才能判断架构。

**合上笔记想一想**　只知道团队采用 Apache、PHP 和 MySQL，能断定所有模块一起发布吗？

原始资料　[AWS](https://aws.amazon.com/what-is/lamp-stack/)

<a id="term-03"></a>

## LAMP

**第一次学**　[LAMP 怎样把 Linux、Apache、MySQL 和 PHP 接成一个查书站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/lamp.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0103)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0103)

经典组合由 Linux、Apache、MySQL 和 PHP 构成。Apache 接入 HTTP，PHP 执行业务逻辑，MySQL 保存结构化数据，Linux 提供运行环境。

**例子**　图书页面的 HTML 来自 PHP 查询结果。封面文件若由 Apache 直接返回，这次图片请求就不用查询 MySQL。

**辨析**　部分组合用 MariaDB 等替代组件，也有资料用 P 代表 Perl 或 Python。部署前要核实实际软件及其版本。

**合上笔记想一想**　为什么一个使用 LAMP 的网站能在数据库短暂中断时继续返回封面图片？

原始资料　[AWS](https://aws.amazon.com/what-is/lamp-stack/) · [AWS 文档](https://docs.aws.amazon.com/linux/al2/ug/ec2-lamp-amazon-linux-2.html)

<a id="term-04"></a>

## WAMP

**第一次学**　[WAMP 在 Windows 上，为什么终端能查书，换成 Apache 就失败](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/wamp.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0104)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0104)

把 Windows 用作主机操作系统，搭配 Apache、MySQL 和 PHP。Wampserver 是把这些组件及其管理工具集成在一起的一种发行包。

**例子**　开发机上可以在多个 PHP 版本之间切换，观察同一段借阅代码能否随目标版本运行。

**辨析**　本地运行通过仍需核对线上 PHP 扩展、文件路径及数据库版本。相同的技术栈缩写可能对应不同配置。

**合上笔记想一想**　同一份代码在 WAMP 上能跑，移到 Linux 前还要核对哪些环境差异？

原始资料　[wampserver.aviatechno.net](https://wampserver.aviatechno.net/)

<a id="term-05"></a>

## Linux

**第一次学**　[Linux 上怎样从一个目录启动服务，再确认哪个程序在回答](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/linux.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0105)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0105)

Linux 内核管理进程、内存和设备。服务器发行版在此基础上提供用户空间工具，应用和数据库进程共同使用主机资源。

**例子**　在 cgroup v2 中为报表进程组设置 `cpu.max` 预算，观察限额生效时批处理用时的变化。

**辨析**　CPU 配额限制一个周期内可用的处理时间。磁盘写入和内存占用仍需分别观察。

**合上笔记想一想**　为什么单独限制报表任务的 CPU 预算后，数据库仍可能遇到磁盘竞争？

原始资料　[docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a id="term-06"></a>

## Windows

**第一次学**　[Windows 上让一份网页可访问，应该看文件、进程还是服务](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/windows.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0106)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0106)

Windows 可以通过服务控制管理器管理后台程序。服务可配置为随系统启动，并在指定账户下运行，无须保持交互式桌面会话。

**例子**　把 Apache 注册成自动启动的服务。重启后，即使开发者尚未登录，服务也能按配置启动并监听端口。

**辨析**　交互式终端与服务进程使用的账户可能不同。能手工启动却无法作为服务读取文件时，先核对运行身份和目录权限。

**合上笔记想一想**　为什么开发者在终端能读到的配置文件，后台服务却可能读不到？

原始资料　[Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/services/services) · [httpd.apache.org](https://httpd.apache.org/docs/2.4/platform/windows.html)

<a id="term-07"></a>

## Apache HTTP Server（Apache Web Server）

**第一次学**　[Apache HTTP Server 怎样从一个网址找到 index.php](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/apache-httpd.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0107)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0107)

Web 服务器先按地址和端口确定一组候选虚拟主机，再根据请求主机名匹配站点。站点可以配置不同的文档根目录或处理程序。

**例子**　`books.example.org` 和 `help.example.org` 解析到同一地址。各自设置 `ServerName` 和 `DocumentRoot` 后，访问相同路径也可返回不同首页。

**辨析**　虚拟主机配置不会自动创建 DNS 记录。域名须先能解析到正确的服务器。

**合上笔记想一想**　两个域名共用一个 IP 时，Apache 依据什么选择返回哪个首页？

原始资料　[httpd.apache.org](https://httpd.apache.org/docs/2.4/vhosts/name-based.html)

<a id="term-08"></a>

## MySQL

**第一次学**　[MySQL 从登录、建表、查询走到第一次事务回滚](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/mysql.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0108)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0108)

关系数据库通过 SQL 操作表。使用 InnoDB 时，可把多条数据修改放进同一个显式事务，再选择整体提交或回滚。

**例子**　开启事务后扣减一本库存，再写一条借阅记录。第二步失败时应用主动执行 `ROLLBACK`，撤销本次扣减。

**辨析**　自动提交开启时，单独执行的成功语句通常各自提交。后续写入失败不会自动撤销之前已经提交的修改。

**合上笔记想一想**　为什么扣库存后再记借阅单时，必须在第一条修改之前划清事务边界？

原始资料　[docs.oracle.com](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/commit.html)

<a id="term-09"></a>

## PHP

**第一次学**　[PHP 怎样把网址里的书号换成浏览器看得见的标题](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/php.md)

**边做边看**　[08.01　从浏览器请求到 MySQL，搭好第一套查询站](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#learn-b0109)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/01-stack/README.md#try-b0109)

PHP 可在服务器端执行嵌入模板的代码，将表达式结果与模板文本组合成响应。配置正确时，浏览器收到的是输出内容。

**例子**　在 HTML 文本位置写 `<?= htmlspecialchars($title) ?>`。书名包含 `A & B` 时，源代码中会出现 `A &amp; B`，页面显示原书名。

**辨析**　输出编码取决于嵌入位置。在 HTML 文本中使用的处理方式不能直接套到脚本或 URL 中。

**合上笔记想一想**　为什么查看网页源代码时会看到转义后的书名，却看不到 PHP 表达式？

原始资料　[php.net · 1](https://www.php.net/manual/en/language.basic-syntax.phpmode.php) · [php.net · 2](https://www.php.net/manual/en/function.htmlspecialchars.php)

<a id="term-10"></a>

## Perl

**第一次学**　[Perl 变量前的 $、@、% 怎样带你读懂一份借阅报表](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/perl.md)

**边做边看**　[08.02　Perl 与 Python 核对借阅流水](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/02-cli/README.md#learn-b0110)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/02-cli/README.md#try-b0110)

Perl 是通用脚本语言，常用于处理文本和维护早期 Web 应用。命令行选项 `-n` 可以为输入逐行建立循环，`-e` 指定待执行的代码。

**例子**　在 Bash 中运行 `perl -ne 'print if /OVERDUE/' loans.log`，输出包含大写标记的日志行。

**辨析**　`-n` 需要显式输出，`-p` 会自动打印处理后的行。筛选记录时混用两者可能多输出内容。

**合上笔记想一想**　希望只显示匹配行时，为什么这里选 `-n` 并显式调用 `print`？

原始资料　[perldoc.perl.org](https://perldoc.perl.org/perlrun)

<a id="term-11"></a>

## Python

**第一次学**　[Python 从一行 print 写到能读文件的借阅统计](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/python.md)

**边做边看**　[08.02　Perl 与 Python 核对借阅流水](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/02-cli/README.md#learn-b0111)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/02-cli/README.md#try-b0111)

Python 用模块组织可复用函数和类型。把业务计算写进独立模块，可供 Web 请求处理器和定时任务共同调用。

**例子**　在 `loans.py` 定义 `due_date`，两个入口都执行 `from loans import due_date`，相同输入按同一套规则计算到期日。

**辨析**　模块首次导入时会执行顶层语句。批量发送到期提醒这类操作应放入函数，由指定入口明确触发。

**合上笔记想一想**　仅仅导入到期日计算函数，为什么也可能意外启动整批提醒任务？

原始资料　[docs.python.org](https://docs.python.org/3/tutorial/modules.html)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

为 `GET /books/42` 画出一次完整往返。可从 Apache 进入 PHP，由 PHP 查询 MySQL 并生成 HTML，再通过 Apache 返回。若图片正常、库存查询失败，说明静态文件能访问，接下来应分别检查应用执行与数据库连接。

</details>

[目录](../README.md)　·　[本章自测](../quiz.md#test-01)　·　[下一章 →](02-java-web.md)
