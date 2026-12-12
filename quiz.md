# 后端框架与服务设计 · 闭卷自测

[返回目录](README.md)　·　[按词查找](index.md)　·　[动手实验](lab/README.md)

每题先用自己的话解释机制，举一个例子，再说出一个会改变结论的条件。展开核对后，在纸上记下答漏的题号。隔天只重答这些题。

[01 单体应用与经典 Web 技术栈](#test-01)　·　[02 从 Java 源码到服务端生成的 HTML](#test-02)　·　[03 Spring 如何把对象连成一个应用](#test-03)　·　[04 Node.js Web 框架与实时事件](#test-04)　·　[05 用 Python 与 Go 编写图书接口](#test-05)　·　[06 微服务、远程调用与局部故障](#test-06)　·　[07 对象、SQL 与事务边界](#test-07)　·　[08 从借阅规则到完整流程的测试](#test-08)

<a id="test-01"></a>

## [01　单体应用与经典 Web 技术栈](notes/01-stack.md)

**01-01**　三台机器运行同一个包含全部业务的包，为什么仍可算单体？

<details>
<summary>展开核对</summary>

**[单体架构（Monolithic Architecture）](notes/01-stack.md#term-01)**　把多个业务模块放在同一个应用中，作为一个整体构建和发布。模块之间可以通过进程内函数调用协作，代码仍然可以分层。

目录、借阅和通知模块一起打成一个包。修改通知文案后，发布流程会替换整份应用。

同一份包可以运行多个副本。判断是否为单体要看能否独立发布，单看机器数或目录数容易误判。

</details>

**01-02**　只知道团队采用 Apache、PHP 和 MySQL，能断定所有模块一起发布吗？

<details>
<summary>展开核对</summary>

**[Web 技术栈（Technology Stack）](notes/01-stack.md#term-02)**　技术栈指实现和运行一套应用所组合的技术。可以沿请求依次标出操作系统、Web 服务器、应用语言或运行环境、数据存储的职责。

同一套借阅规则既能在 PHP 中实现，也能改写成 Python 服务，两者都可以访问 MySQL。

组件清单只能说明用到了哪些技术。还需查明业务模块如何通信和发布，才能判断架构。

</details>

**01-03**　为什么一个使用 LAMP 的网站能在数据库短暂中断时继续返回封面图片？

<details>
<summary>展开核对</summary>

**[LAMP](notes/01-stack.md#term-03)**　经典组合由 Linux、Apache、MySQL 和 PHP 构成。Apache 接入 HTTP，PHP 执行业务逻辑，MySQL 保存结构化数据，Linux 提供运行环境。

图书页面的 HTML 来自 PHP 查询结果。封面文件若由 Apache 直接返回，这次图片请求就不用查询 MySQL。

部分组合用 MariaDB 等替代组件，也有资料用 P 代表 Perl 或 Python。部署前要核实实际软件及其版本。

</details>

**01-04**　同一份代码在 WAMP 上能跑，移到 Linux 前还要核对哪些环境差异？

<details>
<summary>展开核对</summary>

**[WAMP](notes/01-stack.md#term-04)**　把 Windows 用作主机操作系统，搭配 Apache、MySQL 和 PHP。Wampserver 是把这些组件及其管理工具集成在一起的一种发行包。

开发机上可以在多个 PHP 版本之间切换，观察同一段借阅代码能否随目标版本运行。

本地运行通过仍需核对线上 PHP 扩展、文件路径及数据库版本。相同的技术栈缩写可能对应不同配置。

</details>

**01-05**　为什么单独限制报表任务的 CPU 预算后，数据库仍可能遇到磁盘竞争？

<details>
<summary>展开核对</summary>

**[Linux](notes/01-stack.md#term-05)**　Linux 内核管理进程、内存和设备。服务器发行版在此基础上提供用户空间工具，应用和数据库进程共同使用主机资源。

在 cgroup v2 中为报表进程组设置 `cpu.max` 预算，观察限额生效时批处理用时的变化。

CPU 配额限制一个周期内可用的处理时间。磁盘写入和内存占用仍需分别观察。

</details>

**01-06**　为什么开发者在终端能读到的配置文件，后台服务却可能读不到？

<details>
<summary>展开核对</summary>

**[Windows](notes/01-stack.md#term-06)**　Windows 可以通过服务控制管理器管理后台程序。服务可配置为随系统启动，并在指定账户下运行，无须保持交互式桌面会话。

把 Apache 注册成自动启动的服务。重启后，即使开发者尚未登录，服务也能按配置启动并监听端口。

交互式终端与服务进程使用的账户可能不同。能手工启动却无法作为服务读取文件时，先核对运行身份和目录权限。

</details>

**01-07**　两个域名共用一个 IP 时，Apache 依据什么选择返回哪个首页？

<details>
<summary>展开核对</summary>

**[Apache HTTP Server（Apache Web Server）](notes/01-stack.md#term-07)**　Web 服务器先按地址和端口确定一组候选虚拟主机，再根据请求主机名匹配站点。站点可以配置不同的文档根目录或处理程序。

`books.example.org` 和 `help.example.org` 解析到同一地址。各自设置 `ServerName` 和 `DocumentRoot` 后，访问相同路径也可返回不同首页。

虚拟主机配置不会自动创建 DNS 记录。域名须先能解析到正确的服务器。

</details>

**01-08**　为什么扣库存后再记借阅单时，必须在第一条修改之前划清事务边界？

<details>
<summary>展开核对</summary>

**[MySQL](notes/01-stack.md#term-08)**　关系数据库通过 SQL 操作表。使用 InnoDB 时，可把多条数据修改放进同一个显式事务，再选择整体提交或回滚。

开启事务后扣减一本库存，再写一条借阅记录。第二步失败时应用主动执行 `ROLLBACK`，撤销本次扣减。

自动提交开启时，单独执行的成功语句通常各自提交。后续写入失败不会自动撤销之前已经提交的修改。

</details>

**01-09**　为什么查看网页源代码时会看到转义后的书名，却看不到 PHP 表达式？

<details>
<summary>展开核对</summary>

**[PHP](notes/01-stack.md#term-09)**　PHP 可在服务器端执行嵌入模板的代码，将表达式结果与模板文本组合成响应。配置正确时，浏览器收到的是输出内容。

在 HTML 文本位置写 `<?= htmlspecialchars($title) ?>`。书名包含 `A & B` 时，源代码中会出现 `A &amp; B`，页面显示原书名。

输出编码取决于嵌入位置。在 HTML 文本中使用的处理方式不能直接套到脚本或 URL 中。

</details>

**01-10**　希望只显示匹配行时，为什么这里选 `-n` 并显式调用 `print`？

<details>
<summary>展开核对</summary>

**[Perl](notes/01-stack.md#term-10)**　Perl 是通用脚本语言，常用于处理文本和维护早期 Web 应用。命令行选项 `-n` 可以为输入逐行建立循环，`-e` 指定待执行的代码。

在 Bash 中运行 `perl -ne 'print if /OVERDUE/' loans.log`，输出包含大写标记的日志行。

`-n` 需要显式输出，`-p` 会自动打印处理后的行。筛选记录时混用两者可能多输出内容。

</details>

**01-11**　仅仅导入到期日计算函数，为什么也可能意外启动整批提醒任务？

<details>
<summary>展开核对</summary>

**[Python](notes/01-stack.md#term-11)**　Python 用模块组织可复用函数和类型。把业务计算写进独立模块，可供 Web 请求处理器和定时任务共同调用。

在 `loans.py` 定义 `due_date`，两个入口都执行 `from loans import due_date`，相同输入按同一套规则计算到期日。

模块首次导入时会执行顶层语句。批量发送到期提醒这类操作应放入函数，由指定入口明确触发。

</details>

<a id="test-02"></a>

## [02　从 Java 源码到服务端生成的 HTML](notes/02-java-web.md)

**02-01**　本机编译成功的类为什么可能在旧服务器加载失败？

<details>
<summary>展开核对</summary>

**[Java](notes/02-java-web.md#term-01)**　Java 是静态类型编程语言，也有配套的开发和运行平台。常规构建中，编译器将源文件编译为字节码，兼容的 Java 虚拟机负责执行。

对包含主方法且未声明包名的 `BookApp.java` 执行 `javac BookApp.java`，再在相同目录执行 `java BookApp` 运行。

跨平台仍有版本前提。面向较新 JDK 编译的类可能超出旧运行时支持的版本，可用 `--release` 指定受支持的目标平台。

</details>

**02-02**　旧项目的 Servlet 源码能编译，为什么换容器后还要检查包名？

<details>
<summary>展开核对</summary>

**[J2EE（Java 2 Platform, Enterprise Edition）](notes/02-java-web.md#term-02)**　J2EE 是 Java 企业平台的历史名称，后续演变为 Java EE 和 Jakarta EE。平台规定 Web 组件等标准，由兼容的服务器或容器实现。

维护旧借阅系统时，看到 `javax.servlet` 说明需要核对目标容器。迁入采用 Jakarta Servlet 的 Tomcat 10 时需考虑 `jakarta.servlet` 包名变化。

历史教程适合理解组件职责。应用依赖、导入路径与容器版本必须配套，简单替换服务器可能导致类加载失败。

</details>

**02-03**　把当前读者编号存在 Servlet 的可变实例字段里会产生什么风险？

<details>
<summary>展开核对</summary>

**[Servlet 与 Web 容器（Servlet Container）](notes/02-java-web.md#term-03)**　Servlet 是处理请求、构造响应的服务器端 Java 组件。Web 容器管理组件生命周期，将匹配 URL 的请求交给相应组件处理。

两个读者同时查书时，容器可以并发调用同一个 Servlet 实例。把当前读者编号放进方法局部变量，可避免两个请求覆盖同一个字段。

Servlet 实例字段可能由多个请求共享。与某次请求绑定的数据应保存在该请求或局部变量中。

</details>

**02-04**　响应中有完整书名，能否证明每次访问都实时查询了库存？

<details>
<summary>展开核对</summary>

**[后端渲染（服务端渲染，SSR）](notes/02-java-web.md#term-04)**　服务端把数据和模板组合成 HTML 再交给浏览器。动态页面往往在请求到达时生成，浏览器解析 HTML 后就能显示其中的文字。

访问详情页后查看网络面板中主文档的响应。若服务端已把书名填入标题，即使尚未运行前端脚本也能在那里找到书名。

现成的 HTML 也可能来自构建阶段或缓存。仅凭响应中有书名，无法判定本次请求是否执行了数据库查询。

</details>

**02-05**　为什么第二次打开书页时能看到不同书名，却通常无须重新编译模板？

<details>
<summary>展开核对</summary>

**[JSP（JavaServer Pages，现称 Jakarta Pages）](notes/02-java-web.md#term-05)**　用模板文字、表达式和标签组合动态页面。容器把 JSP 转换成 Servlet 并编译，后续请求可以复用编译结果。

控制器把 `book` 放到请求作用域，模板用 `${book.title}` 读取属性。查看 HTML 响应时将看到对应书名。

模板负责组织展示。数据库查询留在服务或数据访问层，更便于复用与测试。普通表达式输出仍应按上下文处理转义。

</details>

**02-06**　部署时报缺少某个数据库驱动，除检查服务器环境，还应到 WAR 的哪个位置查找？

<details>
<summary>展开核对</summary>

**[WAR 包（Web Application Archive，.war）](notes/02-java-web.md#term-06)**　WAR 按约定目录结构打包 Java Web 模块。常见内容有页面、静态资源、`WEB-INF/classes` 下的应用类和 `WEB-INF/lib` 下的依赖。

解开 `library.war` 后可以查找负责书目查询的类文件，并检查它依赖的库是否已随包发布或由运行环境提供。

WAR 描述应用交付结构。它通常交给兼容容器部署，能否直接运行还取决于是否额外配置了可执行入口和嵌入式运行环境。

</details>

<a id="test-03"></a>

## [03　Spring 如何把对象连成一个应用](notes/03-spring.md)

**03-01**　排查控制器如何获得借阅服务时，应先看 Spring 的哪类能力？

<details>
<summary>展开核对</summary>

**[Spring Framework](notes/03-spring.md#term-01)**　Java 应用框架，围绕对象装配提供事务、数据访问、Web 开发等模块。应用可以选择所需模块，将核心业务写在普通 Java 对象中。

借阅服务只依赖库存接口。Spring 负责把实际仓库传给服务，Web 模块负责把外部请求转成对服务的方法调用。

Spring 生态包含多个项目。分析代码时可分开查找负责对象管理的核心框架、负责 HTTP 的 MVC 模块和提供自动配置的 Boot。

</details>

**03-02**　仓库实现从数据库换成内存版本时，哪一方应负责选择新实现？

<details>
<summary>展开核对</summary>

**[控制反转（IoC，Inversion of Control）](notes/03-spring.md#term-02)**　把对象创建、依赖选择或调用时机等控制权交给外部机制。以 Spring 为例，容器根据配置创建对象并装配它们之间的关系。

原先借阅服务在内部创建数据库仓库。改造后它只声明需要一个仓库，启动时由容器决定实际使用哪个实现。

IoC 描述控制权的归属。依赖注入是实现它的一种方法，手工传入依赖也可以让业务对象摆脱对具体实现的选择。

</details>

**03-03**　两个仓库都实现同一个接口时，如何消除自动装配歧义？

<details>
<summary>展开核对</summary>

**[依赖注入（DI，Dependency Injection）](notes/03-spring.md#term-03)**　对象通过构造器、工厂方法参数或属性接收协作者。构造器注入可直接表达必需依赖，便于在不同环境里单独创建和测试对象。

`new LoanService(fakeRepo)` 给服务传入内存仓库，测试可以预先设定库存并验证处理结果。

若两个 Bean 同时实现所需接口，按类型装配可能出现歧义。可用限定符指定候选项，或为常用实现设定首选地位。

</details>

**03-04**　默认单例能否保证整台机器上的所有应用只创建一个实例？

<details>
<summary>展开核对</summary>

**[Spring 容器（IoC Container）](notes/03-spring.md#term-04)**　`ApplicationContext` 读取配置，创建并管理称为 Bean 的对象。对象作用域决定实例如何复用，默认单例按容器内的 Bean 定义计算。

两个控制器在同一上下文注入同一个默认作用域的借阅服务，通常拿到相同对象。另一个独立上下文可以创建自己的实例。

共享实例并不会自动获得线程安全。把当前用户等可变请求数据存入单例字段，会让并发请求相互干扰。

</details>

**03-05**　切点匹配了 `check()`，为何从同一个对象内部调用却看不到计时？

<details>
<summary>展开核对</summary>

**[面向切面编程（AOP，Aspect-Oriented Programming）](notes/03-spring.md#term-05)**　把计时、日志和事务等跨多个方法的共同行为提取为切面。Spring AOP 常用代理拦截符合条件的方法调用，在目标方法前后执行附加逻辑。

控制器经代理调用 `borrow()` 时会计时。该对象内部执行 `this.check()`，内部这次调用绕过代理，针对 `check()` 的计时可能没有记录。

排查切面失效时要看调用路径。若内部方法需要独立拦截，可以把它移到另一个经注入的 Bean 中。

</details>

**03-06**　同样返回字符串，为什么有的接口直接输出文字，有的却去查找页面模板？

<details>
<summary>展开核对</summary>

**[Spring MVC](notes/03-spring.md#term-06)**　基于 Servlet 的 Web 框架。`DispatcherServlet` 接收请求，通过映射和适配器调用控制器，再根据返回值处理视图或写入响应体。

`GET /books/42` 命中返回图书对象的方法。在 `@RestController` 和 JSON 转换器配合下，客户端收到序列化后的图书数据。

普通 `@Controller` 返回字符串时，字符串通常表示视图名。若希望直接输出文本，需要明确采用响应体语义。

</details>

**03-07**　为什么引入内嵌数据库后，应用仍可能使用自定义的数据源？

<details>
<summary>展开核对</summary>

**[Spring Boot](notes/03-spring.md#term-07)**　在 Spring 基础上用依赖组合与条件式自动配置简化应用启动。类路径上的库、配置属性以及已有 Bean 共同决定某个默认配置是否生效。

存在合适的嵌入式数据库依赖且满足其他条件时，Boot 可配置数据源。显式提供 `DataSource` Bean 后，默认创建逻辑会退让。

发现配置未生效时，先看条件评估报告和用户定义的 Bean。添加依赖并不保证所有相关功能都会启用。

</details>

**03-08**　为什么同一个服务类只改了包名，应用启动时就可能找不到它？

<details>
<summary>展开核对</summary>

**[约定优于配置（Convention over Configuration）](notes/03-spring.md#term-08)**　框架把常见的项目组织方式设为默认行为，开发者只需明确声明例外。理解扫描起点，比记住所有配置项更有助于定位组件缺失。

启动类位于 `org.example.library` 时，默认组件扫描可覆盖其子包 `org.example.library.loans`。同级的 `org.example.catalog` 通常不在范围内。

添加 `@Service` 后仍找不到 Bean，应检查包结构及扫描范围。可上移启动类或显式指定需要扫描的包。

</details>

<a id="test-04"></a>

## [04　Node.js Web 框架与实时事件](notes/04-node.md)

**04-01**　把 Express 换成 Koa 后，哪些基础能力依然由 Node.js 提供？

<details>
<summary>展开核对</summary>

**[Node.js Web 框架（Nodejs Web Framework）](notes/04-node.md#term-01)**　Node.js 的 `node:http` 提供请求、响应和流等底层能力。框架在其上组织路由、中间件、参数解析、错误处理等重复工作。

对 `GET /books/42`，框架可将路径匹配到查书函数并提取编号，函数再调用仓库，决定返回图书或缺失提示。

运行时、HTTP 框架、实时通信库解决的问题不同。需要接收普通请求时先看路由，持续推送则另看连接与事件语义。

</details>

**04-02**　服务端打印了请求日志，后续路由却没有执行，首先要检查日志中间件的哪个分支？

<details>
<summary>展开核对</summary>

**[Express.js](notes/04-node.md#term-02)**　按注册顺序组织中间件和路由。匹配的处理函数可以修改请求、结束响应，或调用 `next()` 把控制权交给后面的处理逻辑。

把日志中间件注册在图书路由之前。它写完请求记录后调用 `next()`，后面的路由再用 `res.json(book)` 返回结果。

没有发送响应也没有继续传递的分支会让请求挂起。发送响应后仍继续进入其他写响应的处理器，又可能造成重复写入。

</details>

**04-03**　为什么把 `await next()` 换成直接调用 `next()`，计时结果可能突然变短？

<details>
<summary>展开核对</summary>

**[Koa.js](notes/04-node.md#term-03)**　中间件通过 `ctx` 访问请求与响应。外层执行 `await next()` 把控制权交给内层，待下游完成后从等待点继续执行。

外层先记录起点，内层查询书目并赋值给 `ctx.body`，随后外层计算耗时。正常顺序为外层进入、内层完成、外层退出。

漏掉 `await` 或等价的等待逻辑，外层就可能在数据库返回前计算耗时。还需考虑异常路径，可用 `finally` 记录。

</details>

**04-04**　为什么不能先向所有客户端发布完整借阅表，再靠界面筛选个人记录？

<details>
<summary>展开核对</summary>

**[Meteor.js](notes/04-node.md#term-04)**　全栈 JavaScript 框架。服务端可发布满足条件的一组文档，客户端订阅后通过本地集合读取数据，响应式视图可随数据变化而更新。

发布函数只返回当前读者的有效借阅记录。另一终端办理归还后，已订阅页面中的有效借阅列表可随之变化。

界面隐藏字段时，数据可能已经传到客户端。发布端应先校验访问范围，并只发送需要的记录和字段。

</details>

**04-05**　页面显示已重新连接，为什么仍需主动核对当前库存？

<details>
<summary>展开核对</summary>

**[Socket.IO](notes/04-node.md#term-05)**　在客户端和服务端之间提供双向事件通信，可使用 WebSocket 等传输方式，另有事件封装和重连逻辑。可与普通 HTTP 路由配合使用。

服务端发出 `bookReturned` 事件，在线客户端更新可借数量。断线重连后再查询一次库存，校正断线期间遗漏的变化。

原生 WebSocket 客户端无法直接理解 Socket.IO 协议。默认投递语义也不保证所有错过的事件都会补发。

</details>

**04-06**　服务类已标注可注入，为什么另一个模块的控制器仍可能无法得到它？

<details>
<summary>展开核对</summary>

**[NestJS（Nest.js）](notes/04-node.md#term-06)**　通过模块组织控制器与提供者。控制器处理路由，服务和仓库等对象作为提供者注册，依赖注入机制负责把它们传给使用方。

将 `LoansService` 加入模块的 `providers`，控制器通过构造器接收服务。测试时可以给同一依赖标识提供一个替代实现。

加上 `@Injectable()` 后仍需正确注册提供者。跨模块使用时，还要检查所属模块是否导出、消费模块是否导入。

</details>

**04-07**　为何能自动生成图书查询接口，仍需手写“借出一本书”的处理逻辑？

<details>
<summary>展开核对</summary>

**[Sails.js](notes/04-node.md#term-07)**　面向 Node.js 的 MVC 框架。蓝图机制能根据模型、控制器及配置提供常见资源操作的路由与处理逻辑，适合快速验证数据接口。

按默认命名建立 `Book` 模型及对应控制器并启用 REST 蓝图后，`GET /book/42` 可调用内置的单条查询操作。

通用查询只了解模型和标识符。借阅资格、库存扣减与记录写入的先后关系需要专门实现，并检查哪些自动路由确实应开放。

</details>

**04-08**　用户离开页面后取消了网络请求，能否据此推断远端一定没有处理它？

<details>
<summary>展开核对</summary>

**[Total.js](notes/04-node.md#term-08)**　基于 Node.js 的 JavaScript 框架，可组织 Web 服务并发起对外 HTTP 请求。第 5 版的 `RESTBuilder` 可以把取消信号传给正在执行的请求。

查书时还要向外部服务读取封面简介。将同一任务的 `AbortSignal` 传给请求构建器，取消任务后就能停止本地等待并处理取消结果。

取消本地请求不保证远端没有收到请求。涉及写入时仍需明确远端结果，且旧版本示例应与所用框架版本核对。

</details>

**04-09**　为什么路由能成功匹配 `/books/abc` 却不能说明这是有效的数字编号？

<details>
<summary>展开核对</summary>

**[hapi（Hapi.js）](notes/04-node.md#term-09)**　Node.js 服务框架，用包含 HTTP 方法、路径和处理函数的配置对象注册路由。路径参数、输入验证等选项可以和路由一起声明。

注册 `GET /books/{id}` 后访问 `/books/42`，处理函数通过 `request.params.id` 取得路径参数，未转换时是字符串 `"42"`。

路径占位符只负责匹配。若业务只接受正整数，应增加明确的验证与转换规则，再去查询数据库。

</details>

<a id="test-05"></a>

## [05　用 Python 与 Go 编写图书接口](notes/05-python-go.md)

**05-01**　为什么把同步框架直接交给异步服务器，未必能处理 WebSocket 会话？

<details>
<summary>展开核对</summary>

**[Python Web 框架](notes/05-python-go.md#term-01)**　把服务器收到的请求分派到 Python 函数或类，并用其返回值构造响应。WSGI 规定传统同步应用与服务器的接口，ASGI 用异步消息接口支持更丰富的连接类型。

Flask 应用可以交给 WSGI 服务器运行。需要原生处理 WebSocket 会话时，可采用支持该连接协议的 ASGI 服务器与应用。

框架与承载它的服务器要使用兼容接口。换用异步服务器也不会自动把函数内部的阻塞式调用改为异步调用。

</details>

**05-02**　为什么新增图书的固定地址会误入详情视图，如何改动路由表？

<details>
<summary>展开核对</summary>

**[Django](notes/05-python-go.md#term-02)**　整合 URL 分派、视图、模板、模型和管理后台。URL 配置按声明顺序尝试匹配，命中后把请求及捕获的参数交给对应视图。

声明 `path("books/<int:pk>/", detail)` 后，访问 `/books/42/` 时视图得到整数 `42`，可据此查询图书模型并渲染模板。

先注册能接收任意字符串的动态路径，可能抢先匹配 `/books/new/`。将固定路径放在前面或缩窄转换器范围。

</details>

**05-03**　同一个 404 可能在进入视图前和查询数据库后分别发生，如何区分？

<details>
<summary>展开核对</summary>

**[Flask](notes/05-python-go.md#term-03)**　轻量 WSGI 框架。用装饰器把 URL 规则绑定给 Python 视图函数，再由框架把函数返回值变成 HTTP 响应。数据库访问方式可自行选择。

`@app.get("/books/<int:book_id>")` 要求这段路径符合整数规则。若只有此路由，请求 `/books/abc` 时将得到 404，视图不会执行。

合法编号也可能查无记录。路由匹配成功后，应用仍需根据查询结果决定是否返回资源缺失。

</details>

**05-04**　为什么 `/books/abc` 与 `/books/999` 可能走完全不同的错误处理流程？

<details>
<summary>展开核对</summary>

**[FastAPI](notes/05-python-go.md#term-04)**　使用 Python 类型标注描述输入，借助 Pydantic 对参数进行解析与校验，并能把参数约束写入自动生成的 API 文档。

路由 `/books/{book_id}` 声明 `book_id: int` 时，`42` 会转换成整数。传入 `abc` 默认得到 422 校验错误，处理函数不会执行。

类型正确只表明输入符合声明。编号是否存在、当前读者能否借到这本书仍由业务代码判断。

</details>

**05-05**　为什么开发机上按顺序查书正常，并不能证明并发修改同一份库存是安全的？

<details>
<summary>展开核对</summary>

**[Go 语言（Golang）](notes/05-python-go.md#term-05)**　静态类型的编译型语言。标准库 `net/http` 定义了处理器接口，函数可以接收响应写入器与请求对象，完成路由处理和响应输出。

使用 `http.HandleFunc` 注册图书查询函数后，多个客户端可并发进入处理逻辑。每次请求的编号适合保存在函数局部变量中。

多个处理器共享可变的内存库存时要同步读写。可以在测试中使用 `go test -race` 检查实际运行路径上发生的数据竞争。

</details>

<a id="test-06"></a>

## [06　微服务、远程调用与局部故障](notes/06-services.md)

**06-01**　目录与借阅已经运行在两个进程中，为什么仍可能无法独立演进？

<details>
<summary>展开核对</summary>

**[微服务架构（Microservices）](notes/06-services.md#term-01)**　围绕业务能力拆分能独立开发和部署的服务。各服务管理自己的数据和内部实现，借助明确的接口或事件对外协作。

目录服务可独立发布检索改进。借阅服务通过目录接口取书目信息，不必同时部署新版检索代码。

服务拆分会引入网络故障和数据一致性成本。若每次改动都要求多个服务按顺序同步上线，应重新检查业务边界。

</details>

**06-02**　库存请求已经超时，为什么换一个新请求标识重试可能多扣一本书？

<details>
<summary>展开核对</summary>

**[分布式系统（Distributed Systems）](notes/06-services.md#term-02)**　多个节点通过消息协作，节点与网络可能独立发生故障。调用方在期限内没有收到响应，只能确定自己没拿到结果。

库存服务已扣减并提交，回程响应却丢失。重试时沿用同一个借阅请求标识，由接收方识别重复操作并返回相应结果。

重试会增加负载，还可能造成重复写入。接收端应让去重记录与业务修改保持一致，同一个标识也不能复用于另一笔借阅。

</details>

**06-03**　两种语言都能解析 JSON，为什么仍要专门约定图书编号的类型？

<details>
<summary>展开核对</summary>

**[技术异构性（Polyglot Programming）](notes/06-services.md#term-03)**　不同服务可根据负载、工具和团队经验选择语言、框架与数据存储。稳定的外部契约允许实现细节各自变化。

Java 服务记录借阅事件，Python 服务生成推荐。双方约定图书编号是字符串，避免 `"0042"` 被某一端转成整数后丢失前导零。

语言越多，构建、依赖升级、日志规范与排障成本越高。只有能明确说明收益时，才值得额外维护另一套运行环境。

</details>

**06-04**　为什么熔断冷却期结束后要先放行少量请求？

<details>
<summary>展开核对</summary>

**[熔断（Circuit Breaker）](notes/06-services.md#term-04)**　关闭时放行远程调用。失败达到阈值后打开，快速拒绝一段时间。随后进入半开状态，放行少量探测请求，再据结果恢复或重新打开。

推荐服务持续超时，熔断器打开后新请求不再排队等待它。冷却期过后先试少量请求，恢复稳定再放行正常流量。

熔断决定是否发起调用，重试决定失败后是否再发，降级决定给用户什么结果。三种措施可以搭配，但要分别设计。

</details>

**06-05**　为什么推荐栏可用缓存兜底，确认借阅时却不能用上次库存直接承诺成功？

<details>
<summary>展开核对</summary>

**[服务降级（Graceful Degradation）](notes/06-services.md#term-05)**　资源紧张或依赖不可用时，减少返回的数据、改用成本更低的计算，或暂时关闭次要功能，优先维持核心流程。

个性化推荐超时，可展示带更新时间的热门书单。若扣减库存的结果未知，则显示“正在确认”并提供结果查询。

备选结果必须符合业务含义。推荐可以采用旧结果，借阅成功却必须有可靠凭据。还要观察降级比例，以免长期掩盖故障。

</details>

**06-06**　一个 Spring Boot 工程包含全部借阅和目录业务，凭依赖能判断它是微服务吗？

<details>
<summary>展开核对</summary>

**[Java 微服务框架](notes/06-services.md#term-06)**　为 Java 服务提供启动、HTTP 接口、配置和管理等运行能力，通常借助配套组件处理跨进程通信、服务定位和故障隔离。

可以先用 Spring Boot 做一个单独运行的书目查询服务，新增第二个服务后，再根据访问方式决定是否需要服务发现或统一网关。

是否属于微服务取决于业务和发布边界。仅添加一套依赖，仍可能得到一个集中发布的单体应用。

</details>

**06-07**　两个服务只需要集中读取配置，是否必须同时引入网关与注册中心？

<details>
<summary>展开核对</summary>

**[Spring Cloud](notes/06-services.md#term-07)**　一组建立在 Spring 生态之上的项目，为分布式应用提供配置管理、服务发现、路由等常见能力。可根据需求选择具体组件。

已有两个 Spring Boot 服务只想共享外部配置时，可先引入 Config。以后需要统一入口时，再评估 Gateway。

需要核对 Spring Boot 与 Spring Cloud 发布系列的兼容关系，并用依赖管理清单统一组件版本，避免逐个猜版本。

</details>

**06-08**　拿到一个实例地址后，为什么还要单独设计超时和故障处理？

<details>
<summary>展开核对</summary>

**[服务发现（Service Discovery）](notes/06-services.md#term-08)**　把逻辑服务名解析为当前可用的候选实例地址。应用可通过服务注册表或平台提供的发现机制获取实例列表，再由负载均衡策略选择目标。

调用方查找 `inventory` 得到两个地址。扩容后列表可能出现第三个实例，调用方不必为每次扩容修改固定地址。

发现结果可能有缓存或传播延迟。已选中的实例也可能临时失效，客户端仍需设置超时并处理失败。

</details>

**06-09**　记录请求耗时与判断是否允许续借，分别适合放在哪一层？

<details>
<summary>展开核对</summary>

**[API 网关（API Gateway）](notes/06-services.md#term-09)**　网关作为访问多个后端的统一入口，根据路径等条件匹配路由。过滤器可在转发前处理请求，也可在后端返回后处理响应。

把 `/api/books/**` 转到目录服务，`/api/loans/**` 转到借阅服务。网关可在两类请求前后统一记录处理时间。

借阅资格和库存规则应由对应业务服务负责。将这些规则集中到网关会让它和每个服务的发布紧密耦合。

</details>

**06-10**　查书方法看起来和本地调用相同，为什么仍需专门处理超时？

<details>
<summary>展开核对</summary>

**[声明式 HTTP 客户端（Declarative HTTP Client）](notes/06-services.md#term-10)**　用接口和注解描述 HTTP 方法、路径、参数与返回类型，框架生成客户端代理，把方法调用转换为网络交互。

Spring HTTP Service Clients 可以在接口方法上标记 `@GetExchange("/books/{id}")`。调用代理时将编号填入路径，再把响应转换为对象。

本地方法外观容易隐藏超时等远程故障。Spring Cloud OpenFeign 已进入功能完备维护阶段，官方建议考虑迁移到 Spring HTTP Service Clients。

</details>

**06-11**　为什么配置已提交，运行中的两个借阅实例仍可能使用不同期限？

<details>
<summary>展开核对</summary>

**[分布式配置中心（Distributed Config Center）](notes/06-services.md#term-11)**　集中维护多个应用的外部配置。Spring Cloud Config 可按应用名、运行环境和版本标签选取配置，客户端在启动等阶段读取并应用。

给 `loans` 的测试环境设置较短的借阅期限，生产环境保留正常期限。两者可使用同一构建产物，启动时读取不同配置。

配置仓库中的修改何时生效取决于客户端的读取、刷新和重启策略。变更后要核实各实例实际使用的值。

</details>

<a id="test-07"></a>

## [07　对象、SQL 与事务边界](notes/07-orm.md)

**07-01**　页面只调用一次列表方法，为什么数据库日志却可能出现四条 SELECT？

<details>
<summary>展开核对</summary>

**[对象关系映射（ORM，Object-Relational Mapping）](notes/07-orm.md#term-01)**　ORM 建立对象属性与表字段之间的对应关系，把关联和常见读写转换为 SQL。具体工具可能自动跟踪实体变化，也可能要求显式保存。

借阅记录通过 `book_id` 关联图书。访问三条记录各自的书名时，若按需逐条加载，可能产生一次列表查询和三次关联查询。

遇到 N+1 查询应检查实际 SQL 和加载方式。批量预取或连接查询可减少往返，但大规模关联也可能使返回行数膨胀。

</details>

**07-02**　为什么日志里已经出现 UPDATE，最后重新查询却仍看到旧库存？

<details>
<summary>展开核对</summary>

**[Hibernate（Java）](notes/07-orm.md#term-02)**　Hibernate ORM 在持久化上下文中跟踪受管实体。脏检查识别对象的字段变化，在刷新阶段将待处理的修改同步到数据库。

在普通事务中加载受管的 `Book`，调用 `book.setStock(0)`。采用默认刷新策略时，Hibernate 可在提交前生成更新语句。

刷新也可能发生在查询之前。SQL 已发出并不等于事务已经提交，后续回滚仍可撤销事务中的写入。脱管对象也不会自动被持续跟踪。

</details>

**07-03**　修改返回对象后一直没有 UPDATE，应检查哪种映射操作是否被调用？

<details>
<summary>展开核对</summary>

**[MyBatis（Java）](notes/07-orm.md#term-03)**　以 SQL 映射为中心，开发者编写语句，由框架绑定参数并将结果映射到对象。可用 `resultMap` 处理列名、属性名和关联结构的差异。

在映射语句中写 `WHERE id = #{id}` 传入图书编号，再把查询结果中的 `book_title` 映射给对象的 `title` 属性。

`#{id}` 通过预处理语句绑定参数，`${id}` 执行文本替换。普通输入值应使用绑定参数。修改查询返回的对象后仍需明确执行更新语句。

</details>

**07-04**　两个同时执行的借阅任务为什么不宜共用一个会话，即使它们访问同一数据库？

<details>
<summary>展开核对</summary>

**[SQLAlchemy（Python）](notes/07-orm.md#term-04)**　ORM 层通过 `Session` 管理对象身份、待写入的变更和事务。刷新将变更发送给数据库，提交完成事务，回滚则撤销未提交的写入。

在既有会话中使用 `with session.begin()` 包裹扣库存和新增借阅。正常退出时提交，异常传播出该代码块时回滚。

会话承载可变事务状态。不同线程应使用各自的 `Session`，不同并发异步任务应分别使用 `AsyncSession`。

</details>

**07-05**　只想展示几列借阅信息，如何避免把关联对象的全部字段带回？

<details>
<summary>展开核对</summary>

**[Prisma ORM（Node.js 与 TypeScript）](notes/07-orm.md#term-05)**　以 Prisma ORM 6 为例，生成的 Prisma Client 可按模型声明查询所需字段与关联，并根据查询形状推断 TypeScript 返回类型。

查图书列表时，`include` 可带回借阅记录。若只需读者编号，可在不需要其他字段的关联层内用 `select` 缩小结果集。

一次客户端调用可能对应联结查询或多次数据库查询。要核对版本、数据库支持、加载策略和 SQL 日志，不能只数方法调用。

</details>

**07-06**　为什么在事务内保存新书时要从事务管理器重新取得仓库？

<details>
<summary>展开核对</summary>

**[TypeORM（Node.js 与 TypeScript）](notes/07-orm.md#term-06)**　以实体为中心提供仓库接口。`EntityManager` 可操作多类实体，`Repository` 则把常用查询与保存操作限定在某个具体实体上。

用 `dataSource.getRepository(Book)` 获得图书仓库，调用 `findOneBy` 查出图书。先判断结果是否存在，再修改书名并等待 `save` 完成。

事务回调中应使用回调传入的管理器或从它取得的仓库。随手使用外层仓库，操作可能落到另一条连接上。

</details>

**07-07**　调试器中已经能看到图书对象，为何重新打开数据库仍找不到这条记录？

<details>
<summary>展开核对</summary>

**[Sequelize（Node.js）](notes/07-orm.md#term-07)**　以 Sequelize 6 为例，模型描述表的字段与行为，模型实例代表具体记录。构建实例与将其持久化是两个可分开的步骤。

`Book.build(data)` 先创建内存对象，`await book.save()` 才写入新行。希望一次完成两步时可用 `await Book.create(data)`。

修改已加载对象的属性后要等保存成功再报告结果。忽略异步保存返回的 Promise，会让后续逻辑过早运行。

</details>

<a id="test-08"></a>

## [08　从借阅规则到完整流程的测试](notes/08-tests.md)

**08-01**　为什么大量正常借阅用例都通过，仍无法排除库存被扣成负数的可能？

<details>
<summary>展开核对</summary>

**[后端测试（Backend Testing）](notes/08-tests.md#term-01)**　按风险和依赖范围组织验证。业务规则可在进程内快速检查，持久化与事务需要验证真实协作，关键用户流程还要确认对外可观察的结果。

先验证零库存时拒绝借阅，再通过数据库检查失败是否回滚，最后从读者页面确认失败后仍没有新增记录。

用例数量无法说明高风险路径是否被验证。超时重试、并发竞争和异常回滚通常需要刻意设计输入与观测点。

</details>

**08-02**　一个完全使用内存仓库的测试通过后，哪些数据访问问题仍然可能存在？

<details>
<summary>展开核对</summary>

**[单元测试（Unit Testing）](notes/08-tests.md#term-02)**　隔离一个函数或对象，在可控输入下检查输出和必要的副作用。用测试替身代替外部依赖，使失败能指向具体业务规则。

让库存替身返回零，调用借阅服务，断言结果为“不可借”且保存借阅记录的函数从未被调用。

替身按测试预先定义的方式响应。它无法证明 SQL、真实表结构或事务隔离行为正确。

</details>

**08-03**　只允许增加两个测试库存值时，为什么零和一比五和十更有价值？

<details>
<summary>展开核对</summary>

**[JUnit（Java）](notes/08-tests.md#term-03)**　JUnit Jupiter 用注解声明测试方法，配合断言比较实际与期望。参数化测试能让同一项规则在多组输入下分别执行并报告结果。

若规则规定库存大于零才允许借阅，可以对 `@ParameterizedTest` 配置 `@CsvSource({"0,false","1,true","2,true"})`，逐行验证。

参数应覆盖规则发生变化的位置。只选 2、5、10 这类正常值，无法发现把条件误写成大于等于零的问题。

</details>

**08-04**　一条用例单跑通过，放进整个测试集后失败，为什么要先检查 fixture 的作用域？

<details>
<summary>展开核对</summary>

**[pytest（PyTest，Python）](notes/08-tests.md#term-04)**　测试函数可按参数名请求 fixture，由 pytest 准备数据或资源。使用 `yield` 的 fixture 可把清理逻辑安排在测试结束后执行。

给每个测试准备初始库存为一的内存仓库，先运行成功借阅用例，再运行库存不足用例，两个测试分别设置自己的初始状态。

扩大 fixture 作用域可以减少初始化成本，但共享可变数据会引入顺序依赖。若只在整套运行时失败，应检查共享状态和清理方式。

</details>

**08-05**　为什么判断扣减是否真正提交时，要从另一事务重新读取数据？

<details>
<summary>展开核对</summary>

**[集成测试（Integration Testing）](notes/08-tests.md#term-05)**　让多个实际组件共同运行，检查接口契约、对象装配、数据库映射及事务等边界。选择真实依赖的范围取决于本次要验证的行为。

接入隔离的测试数据库，让扣库存成功后写借阅记录时触发受控异常。待业务事务结束，用新事务读取库存，期望仍为一。

若测试自身在结束时统一回滚，可能掩盖业务事务是否正确提交。验证提交结果时要区分测试事务和业务事务。

</details>

**08-06**　为何看到一次成功提示后，还值得刷新页面重新检查记录？

<details>
<summary>展开核对</summary>

**[端到端测试（E2E，End-to-End Testing）](notes/08-tests.md#term-06)**　从用户入口操作系统，穿过页面、服务和存储，验证关键任务能否完成。应优先选择少量价值高、跨组件的路径。

用浏览器以测试读者身份借书，等待成功提示。刷新后打开“我的借阅”，确认目标书名仍然出现，并核对数量。

依赖固定休眠时间容易产生偶发失败。使用能够等待条件满足的断言，并为每次运行准备独立的数据。

</details>

**08-07**　为什么只断言创建接口返回成功状态码，无法判断实际借走的是哪本书？

<details>
<summary>展开核对</summary>

**[API 测试工具（API Testing Tools）](notes/08-tests.md#term-07)**　直接向服务发送请求并验证响应协议与业务结果，无须通过浏览器界面触发。可以把多次请求串联，检查写入后的可读状态。

先创建借阅并获取记录编号，再按编号读取，核对书号、读者和状态。最后使用测试数据清理流程恢复环境。

HTTP 请求成功不保证响应体符合契约。还应验证字段类型、错误分支、相关资源状态以及重复请求的结果。

</details>

**08-08**　服务端仍返回 200 却把图书编号由数值改成字符串，如何让测试发现它？

<details>
<summary>展开核对</summary>

**[Postman](notes/08-tests.md#term-08)**　可把 HTTP 请求保存为集合，在响应返回后运行脚本。`pm.test` 为检查命名，`pm.expect` 等断言用于比较返回字段和期望值。

在查书请求中同时断言状态码为 200、`pm.response.json().id` 等于数值 42。若后端改为字符串，严格相等断言能发现类型变化。

发出请求后看到 JSON 仍需核对测试结果。对错误响应，要按错误契约判断内容，避免脚本先访问并不存在的成功字段。

</details>

**08-09**　第二次请求查到了记录，为什么仍可能查到上一次测试的数据？

<details>
<summary>展开核对</summary>

**[Insomnia](notes/08-tests.md#term-09)**　请求前脚本可准备变量和请求参数，响应后脚本可用 `insomnia.test`、`insomnia.expect` 验证结果，也能为下一次请求保存数据。

创建借阅后先核对状态及返回编号，再将编号写入测试环境变量，下一次请求按这个编号查详情，验证读者和书号。

若创建失败仍沿用上轮残留的编号，详情查询可能意外通过。运行前清除旧值，只有前置断言通过才继续后续请求。

</details>

## 综合题

通知服务失联时，能否把已经成功提交的借阅单也当作失败？

<details>
<summary>展开核对</summary>

先明确借阅提交与通知的边界。借阅结果以已提交的记录为准，通知可通过可靠事件异步重试，并单独提示状态。对通知依赖可限时、熔断；对库存和借阅写入仍须保持事务和幂等。

</details>

[动手实验](lab/README.md)　·　[回到目录](README.md)
