# 02　从 Java 源码到服务端生成的 HTML

[← 上一章](01-stack.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-02)　·　[下一章 →](03-spring.md)

> 部署一个 Java 网站时，哪些文件随应用发布，哪些内容会真正传到浏览器？

<a id="term-01"></a>

## Java

**第一次学**　[Java 给借书写一条规则，弄懂参数、返回值和异常究竟走向哪里](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/java.md)

**边做边看**　[09.01　Java 与 JUnit 先把借阅规则写成可执行的约定](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/01-java/README.md#learn-b0201)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/01-java/README.md#try-b0201)

Java 是静态类型编程语言，也有配套的开发和运行平台。常规构建中，编译器将源文件编译为字节码，兼容的 Java 虚拟机负责执行。

**例子**　对包含主方法且未声明包名的 `BookApp.java` 执行 `javac BookApp.java`，再在相同目录执行 `java BookApp` 运行。

**辨析**　跨平台仍有版本前提。面向较新 JDK 编译的类可能超出旧运行时支持的版本，可用 `--release` 指定受支持的目标平台。

**合上笔记想一想**　本机编译成功的类为什么可能在旧服务器加载失败？

原始资料　[docs.oracle.com · 1](https://docs.oracle.com/javase/tutorial/getStarted/intro/definition.html) · [docs.oracle.com · 2](https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html)

<a id="term-02"></a>

## J2EE（Java 2 Platform, Enterprise Edition）

**第一次学**　[J2EE、Java EE、Jakarta EE 与 Tomcat 的名字分别说明什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/j2ee.md)

**边做边看**　[09.02　Servlet 接收参数，JSP 渲染 HTML，再封装成 WAR](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#learn-b0202)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#try-b0202)

J2EE 是 Java 企业平台的历史名称，后续演变为 Java EE 和 Jakarta EE。平台规定 Web 组件等标准，由兼容的服务器或容器实现。

**例子**　维护旧借阅系统时，看到 `javax.servlet` 说明需要核对目标容器。迁入采用 Jakarta Servlet 的 Tomcat 10 时需考虑 `jakarta.servlet` 包名变化。

**辨析**　历史教程适合理解组件职责。应用依赖、导入路径与容器版本必须配套，简单替换服务器可能导致类加载失败。

**合上笔记想一想**　旧项目的 Servlet 源码能编译，为什么换容器后还要检查包名？

原始资料　[docs.oracle.com](https://docs.oracle.com/javaee/1.4/tutorial/doc/Overview2.html) · [tomcat.apache.org](https://tomcat.apache.org/migration-10.html)

<a id="term-03"></a>

## Servlet 与 Web 容器（Servlet Container）

**第一次学**　[Servlet 的 doGet 没人调用，浏览器为什么却拿到了书号](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/servlet.md)

**边做边看**　[09.02　Servlet 接收参数，JSP 渲染 HTML，再封装成 WAR](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#learn-b0203)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#try-b0203)

Servlet 是处理请求、构造响应的服务器端 Java 组件。Web 容器管理组件生命周期，将匹配 URL 的请求交给相应组件处理。

**例子**　两个读者同时查书时，容器可以并发调用同一个 Servlet 实例。把当前读者编号放进方法局部变量，可避免两个请求覆盖同一个字段。

**辨析**　Servlet 实例字段可能由多个请求共享。与某次请求绑定的数据应保存在该请求或局部变量中。

**合上笔记想一想**　把当前读者编号存在 Servlet 的可变实例字段里会产生什么风险？

原始资料　[jakarta.ee](https://jakarta.ee/specifications/servlet/6.1/jakarta-servlet-spec-6.1)

<a id="term-04"></a>

## 后端渲染（服务端渲染，SSR）

**第一次学**　[后端渲染怎样确认“可借 2 本”在网页到达之前就已写好](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/server-rendering.md)

**边做边看**　[09.02　Servlet 接收参数，JSP 渲染 HTML，再封装成 WAR](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#learn-b0204)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#try-b0204)

服务端把数据和模板组合成 HTML 再交给浏览器。动态页面往往在请求到达时生成，浏览器解析 HTML 后就能显示其中的文字。

**例子**　访问详情页后查看网络面板中主文档的响应。若服务端已把书名填入标题，即使尚未运行前端脚本也能在那里找到书名。

**辨析**　现成的 HTML 也可能来自构建阶段或缓存。仅凭响应中有书名，无法判定本次请求是否执行了数据库查询。

**合上笔记想一想**　响应中有完整书名，能否证明每次访问都实时查询了库存？

原始资料　[web.dev](https://web.dev/articles/rendering-on-the-web)

<a id="term-05"></a>

## JSP（JavaServer Pages，现称 Jakarta Pages）

**第一次学**　[JSP 怎样把请求属性填入 HTML，浏览器为什么看不到美元符号](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/jsp.md)

**边做边看**　[09.02　Servlet 接收参数，JSP 渲染 HTML，再封装成 WAR](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#learn-b0205)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#try-b0205)

用模板文字、表达式和标签组合动态页面。容器把 JSP 转换成 Servlet 并编译，后续请求可以复用编译结果。

**例子**　控制器把 `book` 放到请求作用域，模板用 `${book.title}` 读取属性。查看 HTML 响应时将看到对应书名。

**辨析**　模板负责组织展示。数据库查询留在服务或数据访问层，更便于复用与测试。普通表达式输出仍应按上下文处理转义。

**合上笔记想一想**　为什么第二次打开书页时能看到不同书名，却通常无须重新编译模板？

原始资料　[docs.oracle.com](https://docs.oracle.com/javaee/1.4/tutorial/doc/JSPIntro4.html) · [jakarta.ee](https://jakarta.ee/specifications/pages/4.0/)

<a id="term-06"></a>

## WAR 包（Web Application Archive，.war）

**第一次学**　[WAR 包里面要放什么，为什么有时能编译却整个站都是 404](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/war.md)

**边做边看**　[09.02　Servlet 接收参数，JSP 渲染 HTML，再封装成 WAR](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#learn-b0206)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/02-servlet/README.md#try-b0206)

WAR 按约定目录结构打包 Java Web 模块。常见内容有页面、静态资源、`WEB-INF/classes` 下的应用类和 `WEB-INF/lib` 下的依赖。

**例子**　解开 `library.war` 后可以查找负责书目查询的类文件，并检查它依赖的库是否已随包发布或由运行环境提供。

**辨析**　WAR 描述应用交付结构。它通常交给兼容容器部署，能否直接运行还取决于是否额外配置了可执行入口和嵌入式运行环境。

**合上笔记想一想**　部署时报缺少某个数据库驱动，除检查服务器环境，还应到 WAR 的哪个位置查找？

原始资料　[docs.oracle.com](https://docs.oracle.com/javaee/1.4/tutorial/doc/WebApp3.html) · [jakarta.ee](https://jakarta.ee/specifications/servlet/6.1/jakarta-servlet-spec-6.1)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

追踪一次 `GET /books/42`。把编译后的类和 JSP 装入 WAR，交给兼容的 Web 容器。请求到达时由 Servlet 读取图书并转给 JSP。查看响应应能找到书名，但找不到模板表达式和 Java 字节码。

</details>

[← 上一章](01-stack.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-02)　·　[下一章 →](03-spring.md)
