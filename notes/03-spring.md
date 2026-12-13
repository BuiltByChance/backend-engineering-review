# 03　Spring 如何把对象连成一个应用

[← 上一章](02-java-web.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-03)　·　[下一章 →](04-node.md)

> 一次借阅请求经过哪些对象？哪些对象在启动时创建，哪些行为等到请求到来才执行？

<a id="term-01"></a>

## Spring Framework

**第一次学**　[Spring Framework 从第一次 getBean 开始，看懂配置和对象怎样连起来](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-framework.md)

**边做边看**　[09.03　不启动 Web 服务，先弄清 Spring 容器究竟做了什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#learn-b0301)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#try-b0301)

Java 应用框架，围绕对象装配提供事务、数据访问、Web 开发等模块。应用可以选择所需模块，将核心业务写在普通 Java 对象中。

**例子**　借阅服务只依赖库存接口。Spring 负责把实际仓库传给服务，Web 模块负责把外部请求转成对服务的方法调用。

**辨析**　Spring 生态包含多个项目。分析代码时可分开查找负责对象管理的核心框架、负责 HTTP 的 MVC 模块和提供自动配置的 Boot。

**合上笔记想一想**　排查控制器如何获得借阅服务时，应先看 Spring 的哪类能力？

原始资料　[Spring 文档](https://docs.spring.io/spring-framework/reference/overview.html)

<a id="term-02"></a>

## 控制反转（IoC，Inversion of Control）

**第一次学**　[控制反转到底把哪一步交给了谁](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/inversion-of-control.md)

**边做边看**　[09.03　不启动 Web 服务，先弄清 Spring 容器究竟做了什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#learn-b0302)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#try-b0302)

把对象创建、依赖选择或调用时机等控制权交给外部机制。以 Spring 为例，容器根据配置创建对象并装配它们之间的关系。

**例子**　原先借阅服务在内部创建数据库仓库。改造后它只声明需要一个仓库，启动时由容器决定实际使用哪个实现。

**辨析**　IoC 描述控制权的归属。依赖注入是实现它的一种方法，手工传入依赖也可以让业务对象摆脱对具体实现的选择。

**合上笔记想一想**　仓库实现从数据库换成内存版本时，哪一方应负责选择新实现？

原始资料　[Spring 文档](https://docs.spring.io/spring-framework/reference/core/beans/introduction.html)

<a id="term-03"></a>

## 依赖注入（DI，Dependency Injection）

**第一次学**　[依赖注入怎样让查书程序不用改一行就能换库存来源](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/dependency-injection.md)

**边做边看**　[09.03　不启动 Web 服务，先弄清 Spring 容器究竟做了什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#learn-b0303)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#try-b0303)

对象通过构造器、工厂方法参数或属性接收协作者。构造器注入可直接表达必需依赖，便于在不同环境里单独创建和测试对象。

**例子**　`new LoanService(fakeRepo)` 给服务传入内存仓库，测试可以预先设定库存并验证处理结果。

**辨析**　若两个 Bean 同时实现所需接口，按类型装配可能出现歧义。可用限定符指定候选项，或为常用实现设定首选地位。

**合上笔记想一想**　两个仓库都实现同一个接口时，如何消除自动装配歧义？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html) · [Spring 文档 · 2](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/autowired-qualifiers.html)

<a id="term-04"></a>

## Spring 容器（IoC Container）

**第一次学**　[Spring 容器怎样挑选对象，同一个类为什么能有两份 Bean](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-container.md)

**边做边看**　[09.03　不启动 Web 服务，先弄清 Spring 容器究竟做了什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#learn-b0304)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#try-b0304)

`ApplicationContext` 读取配置，创建并管理称为 Bean 的对象。对象作用域决定实例如何复用，默认单例按容器内的 Bean 定义计算。

**例子**　两个控制器在同一上下文注入同一个默认作用域的借阅服务，通常拿到相同对象。另一个独立上下文可以创建自己的实例。

**辨析**　共享实例并不会自动获得线程安全。把当前用户等可变请求数据存入单例字段，会让并发请求相互干扰。

**合上笔记想一想**　默认单例能否保证整台机器上的所有应用只创建一个实例？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/core/beans/basics.html) · [Spring 文档 · 2](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html)

<a id="term-05"></a>

## 面向切面编程（AOP，Aspect-Oriented Programming）

**第一次学**　[Spring AOP 为什么执行了三次 left，计数器却只增加两次](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-aop.md)

**边做边看**　[09.03　不启动 Web 服务，先弄清 Spring 容器究竟做了什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#learn-b0305)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/03-spring/README.md#try-b0305)

把计时、日志和事务等跨多个方法的共同行为提取为切面。Spring AOP 常用代理拦截符合条件的方法调用，在目标方法前后执行附加逻辑。

**例子**　控制器经代理调用 `borrow()` 时会计时。该对象内部执行 `this.check()`，内部这次调用绕过代理，针对 `check()` 的计时可能没有记录。

**辨析**　排查切面失效时要看调用路径。若内部方法需要独立拦截，可以把它移到另一个经注入的 Bean 中。

**合上笔记想一想**　切点匹配了 `check()`，为何从同一个对象内部调用却看不到计时？

原始资料　[Spring 文档](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)

<a id="term-06"></a>

## Spring MVC

**第一次学**　[Spring MVC 追踪一本书，从 URL 的 1 到 JSON 里的 left](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-mvc.md)

**边做边看**　[09.04　用 Spring MVC 和 Spring Boot 暴露可测试的借阅接口](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/04-mvc/README.md#learn-b0306)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/04-mvc/README.md#try-b0306)

基于 Servlet 的 Web 框架。`DispatcherServlet` 接收请求，通过映射和适配器调用控制器，再根据返回值处理视图或写入响应体。

**例子**　`GET /books/42` 命中返回图书对象的方法。在 `@RestController` 和 JSON 转换器配合下，客户端收到序列化后的图书数据。

**辨析**　普通 `@Controller` 返回字符串时，字符串通常表示视图名。若希望直接输出文本，需要明确采用响应体语义。

**合上笔记想一想**　同样返回字符串，为什么有的接口直接输出文字，有的却去查找页面模板？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet.html) · [Spring 文档 · 2](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/responsebody.html)

<a id="term-07"></a>

## Spring Boot

**第一次学**　[Spring Boot 为什么只写一个 main 就能启动网站](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-boot.md)

**边做边看**　[09.04　用 Spring MVC 和 Spring Boot 暴露可测试的借阅接口](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/04-mvc/README.md#learn-b0307)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/04-mvc/README.md#try-b0307)

在 Spring 基础上用依赖组合与条件式自动配置简化应用启动。类路径上的库、配置属性以及已有 Bean 共同决定某个默认配置是否生效。

**例子**　存在合适的嵌入式数据库依赖且满足其他条件时，Boot 可配置数据源。显式提供 `DataSource` Bean 后，默认创建逻辑会退让。

**辨析**　发现配置未生效时，先看条件评估报告和用户定义的 Bean。添加依赖并不保证所有相关功能都会启用。

**合上笔记想一想**　为什么引入内嵌数据库后，应用仍可能使用自定义的数据源？

原始资料　[Spring 文档](https://docs.spring.io/spring-boot/reference/using/auto-configuration.html)

<a id="term-08"></a>

## 约定优于配置（Convention over Configuration）

**第一次学**　[约定优于配置，为什么只改一个 package 就找不到页面](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/convention.md)

**边做边看**　[09.04　用 Spring MVC 和 Spring Boot 暴露可测试的借阅接口](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/04-mvc/README.md#learn-b0308)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/04-mvc/README.md#try-b0308)

框架把常见的项目组织方式设为默认行为，开发者只需明确声明例外。理解扫描起点，比记住所有配置项更有助于定位组件缺失。

**例子**　启动类位于 `org.example.library` 时，默认组件扫描可覆盖其子包 `org.example.library.loans`。同级的 `org.example.catalog` 通常不在范围内。

**辨析**　添加 `@Service` 后仍找不到 Bean，应检查包结构及扫描范围。可上移启动类或显式指定需要扫描的包。

**合上笔记想一想**　为什么同一个服务类只改了包名，应用启动时就可能找不到它？

原始资料　[Spring 文档](https://docs.spring.io/spring-boot/reference/using/structuring-your-code.html)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

画出控制器、借阅服务、库存仓库三个对象的依赖方向。在单元测试里手工给借阅服务传入一个永远返回零库存的仓库。预期得到“不可借”，且无需启动服务器。再说明生产环境由谁创建真实仓库并传给服务。

</details>

[← 上一章](02-java-web.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-03)　·　[下一章 →](04-node.md)
