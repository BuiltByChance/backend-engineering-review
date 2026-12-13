# 08　从借阅规则到完整流程的测试

[← 上一章](07-orm.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-08)　·　[动手实验 →](../lab/README.md)

> 一次“借书成功”需要哪些证据，才能说明库存、借阅记录和页面状态相互一致？

<a id="term-01"></a>

## 后端测试（Backend Testing）

**第一次学**　[后端测试要回答“收到拒绝后，库存还对吗”](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/backend-testing.md)

**边做边看**　[08.04　Flask 与 pytest 把借阅规则写成可以重复验证的 API](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#learn-b0801)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#try-b0801)

按风险和依赖范围组织验证。业务规则可在进程内快速检查，持久化与事务需要验证真实协作，关键用户流程还要确认对外可观察的结果。

**例子**　先验证零库存时拒绝借阅，再通过数据库检查失败是否回滚，最后从读者页面确认失败后仍没有新增记录。

**辨析**　用例数量无法说明高风险路径是否被验证。超时重试、并发竞争和异常回滚通常需要刻意设计输入与观测点。

**合上笔记想一想**　为什么大量正常借阅用例都通过，仍无法排除库存被扣成负数的可能？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/testing.html) · [Spring 文档 · 2](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html)

<a id="term-02"></a>

## 单元测试（Unit Testing）

**第一次学**　[单元测试怎样把“每次能借几本”单独拿出来验证](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/unit-testing.md)

**边做边看**　[08.04　Flask 与 pytest 把借阅规则写成可以重复验证的 API](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#learn-b0802)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#try-b0802)

隔离一个函数或对象，在可控输入下检查输出和必要的副作用。用测试替身代替外部依赖，使失败能指向具体业务规则。

**例子**　让库存替身返回零，调用借阅服务，断言结果为“不可借”且保存借阅记录的函数从未被调用。

**辨析**　替身按测试预先定义的方式响应。它无法证明 SQL、真实表结构或事务隔离行为正确。

**合上笔记想一想**　一个完全使用内存仓库的测试通过后，哪些数据访问问题仍然可能存在？

原始资料　[Spring 文档](https://docs.spring.io/spring-framework/reference/testing/unit.html)

<a id="term-03"></a>

## JUnit（Java）

**第一次学**　[JUnit 把“库存 2，借 2，应该余 0”变成能自动运行的例子](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/junit.md)

**边做边看**　[09.01　Java 与 JUnit 先把借阅规则写成可执行的约定](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/01-java/README.md#learn-b0803)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/01-java/README.md#try-b0803)

JUnit Jupiter 用注解声明测试方法，配合断言比较实际与期望。参数化测试能让同一项规则在多组输入下分别执行并报告结果。

**例子**　若规则规定库存大于零才允许借阅，可以对 `@ParameterizedTest` 配置 `@CsvSource({"0,false","1,true","2,true"})`，逐行验证。

**辨析**　参数应覆盖规则发生变化的位置。只选 2、5、10 这类正常值，无法发现把条件误写成大于等于零的问题。

**合上笔记想一想**　只允许增加两个测试库存值时，为什么零和一比五和十更有价值？

原始资料　[docs.junit.org](https://docs.junit.org/current/writing-tests/parameterized-classes-and-tests.html)

<a id="term-04"></a>

## pytest（PyTest，Python）

**第一次学**　[pytest 怎样找到测试、解释失败，并给每一条用例准备新库存](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/pytest.md)

**边做边看**　[08.04　Flask 与 pytest 把借阅规则写成可以重复验证的 API](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#learn-b0804)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/04-flask/README.md#try-b0804)

测试函数可按参数名请求 fixture，由 pytest 准备数据或资源。使用 `yield` 的 fixture 可把清理逻辑安排在测试结束后执行。

**例子**　给每个测试准备初始库存为一的内存仓库，先运行成功借阅用例，再运行库存不足用例，两个测试分别设置自己的初始状态。

**辨析**　扩大 fixture 作用域可以减少初始化成本，但共享可变数据会引入顺序依赖。若只在整套运行时失败，应检查共享状态和清理方式。

**合上笔记想一想**　一条用例单跑通过，放进整个测试集后失败，为什么要先检查 fixture 的作用域？

原始资料　[docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

<a id="term-05"></a>

## 集成测试（Integration Testing）

**第一次学**　[集成测试怎样发现“接口说成功，换个连接却找不到记录”](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/integration-testing.md)

**边做边看**　[08.05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#learn-b0805)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#try-b0805)

让多个实际组件共同运行，检查接口契约、对象装配、数据库映射及事务等边界。选择真实依赖的范围取决于本次要验证的行为。

**例子**　接入隔离的测试数据库，让扣库存成功后写借阅记录时触发受控异常。待业务事务结束，用新事务读取库存，期望仍为一。

**辨析**　若测试自身在结束时统一回滚，可能掩盖业务事务是否正确提交。验证提交结果时要区分测试事务和业务事务。

**合上笔记想一想**　为什么判断扣减是否真正提交时，要从另一事务重新读取数据？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/testing/integration.html) · [Spring 文档 · 2](https://docs.spring.io/spring-framework/reference/testing/testcontext-framework/tx.html)

<a id="term-06"></a>

## 端到端测试（E2E，End-to-End Testing）

**第一次学**　[端到端测试从“借一本”按钮出发，为什么还要刷新一次](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/e2e-testing.md)

**边做边看**　[08.05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#learn-b0806)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#try-b0806)

从用户入口操作系统，穿过页面、服务和存储，验证关键任务能否完成。应优先选择少量价值高、跨组件的路径。

**例子**　用浏览器以测试读者身份借书，等待成功提示。刷新后打开“我的借阅”，确认目标书名仍然出现，并核对数量。

**辨析**　依赖固定休眠时间容易产生偶发失败。使用能够等待条件满足的断言，并为每次运行准备独立的数据。

**合上笔记想一想**　为何看到一次成功提示后，还值得刷新页面重新检查记录？

原始资料　[playwright.dev · 1](https://playwright.dev/docs/writing-tests) · [playwright.dev · 2](https://playwright.dev/docs/best-practices)

<a id="term-07"></a>

## API 测试工具（API Testing Tools）

**第一次学**　[API 测试工具怎样证明一次保存真的成功](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/api-testing.md)

**边做边看**　[02.02　把手工请求变成可回归的接口测试](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/02-tools/README.md#learn-b0807)　·　[独立练习与参考解法](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/02-tools/README.md#try-b0807)

直接向服务发送请求并验证响应协议与业务结果，无须通过浏览器界面触发。可以把多次请求串联，检查写入后的可读状态。

**例子**　先创建借阅并获取记录编号，再按编号读取，核对书号、读者和状态。最后使用测试数据清理流程恢复环境。

**辨析**　HTTP 请求成功不保证响应体符合契约。还应验证字段类型、错误分支、相关资源状态以及重复请求的结果。

**合上笔记想一想**　为什么只断言创建接口返回成功状态码，无法判断实际借走的是哪本书？

原始资料　[playwright.dev](https://playwright.dev/docs/api-testing)

<a id="term-08"></a>

## Postman

**第一次学**　[Postman 从空白请求到自动沿用上一条的地址](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/postman.md)

**边做边看**　[02.02　把手工请求变成可回归的接口测试](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/02-tools/README.md#learn-b0808)　·　[独立练习与参考解法](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/02-tools/README.md#try-b0808)

可把 HTTP 请求保存为集合，在响应返回后运行脚本。`pm.test` 为检查命名，`pm.expect` 等断言用于比较返回字段和期望值。

**例子**　在查书请求中同时断言状态码为 200、`pm.response.json().id` 等于数值 42。若后端改为字符串，严格相等断言能发现类型变化。

**辨析**　发出请求后看到 JSON 仍需核对测试结果。对错误响应，要按错误契约判断内容，避免脚本先访问并不存在的成功字段。

**合上笔记想一想**　服务端仍返回 200 却把图书编号由数值改成字符串，如何让测试发现它？

原始资料　[learning.postman.com · 1](https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-scripts/) · [learning.postman.com · 2](https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-examples/)

<a id="term-09"></a>

## Insomnia

**第一次学**　[Insomnia 用两次相同的 PATCH 看懂版本冲突](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/insomnia.md)

**边做边看**　[02.02　把手工请求变成可回归的接口测试](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/02-tools/README.md#learn-b0809)　·　[独立练习与参考解法](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/02-tools/README.md#try-b0809)

请求前脚本可准备变量和请求参数，响应后脚本可用 `insomnia.test`、`insomnia.expect` 验证结果，也能为下一次请求保存数据。

**例子**　创建借阅后先核对状态及返回编号，再将编号写入测试环境变量，下一次请求按这个编号查详情，验证读者和书号。

**辨析**　若创建失败仍沿用上轮残留的编号，详情查询可能意外通过。运行前清除旧值，只有前置断言通过才继续后续请求。

**合上笔记想一想**　第二次请求查到了记录，为什么仍可能查到上一次测试的数据？

原始资料　[developer.konghq.com](https://developer.konghq.com/insomnia/scripts/)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

在隔离环境只放一本可借图书，让两个不同读者同时发起借阅。按约定应一人成功、另一人得到库存不足，数据库最终库存为零，且只有一笔有效借阅。再模拟写记录失败，确认扣减已回滚。分别指出哪些断言需要真实数据库，哪些需要浏览器。

</details>

[← 上一章](07-orm.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-08)　·　[动手实验 →](../lab/README.md)
