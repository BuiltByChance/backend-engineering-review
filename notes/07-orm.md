# 07　对象、SQL 与事务边界

[← 上一章](06-services.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-07)　·　[下一章 →](08-tests.md)

> 把图书对象的库存改成零之后，其他数据库连接能立刻看到这个变化吗？

<a id="term-01"></a>

## 对象关系映射（ORM，Object-Relational Mapping）

**第一次学**　[ORM 到底把一行数据库记录变成了什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/orm.md)

**边做边看**　[09.05　Hibernate 和 MyBatis 访问同一张表，为什么读到两个库存](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/05-data/README.md#learn-b0701)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/05-data/README.md#try-b0701)

ORM 建立对象属性与表字段之间的对应关系，把关联和常见读写转换为 SQL。具体工具可能自动跟踪实体变化，也可能要求显式保存。

**例子**　借阅记录通过 `book_id` 关联图书。访问三条记录各自的书名时，若按需逐条加载，可能产生一次列表查询和三次关联查询。

**辨析**　遇到 N+1 查询应检查实际 SQL 和加载方式。批量预取或连接查询可减少往返，但大规模关联也可能使返回行数膨胀。

**合上笔记想一想**　页面只调用一次列表方法，为什么数据库日志却可能出现四条 SELECT？

原始资料　[docs.sqlalchemy.org](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) · [docs.hibernate.org](https://docs.hibernate.org/orm/7.1/introduction/html_single/)

<a id="term-02"></a>

## Hibernate（Java）

**第一次学**　[Hibernate 为什么 find 第二次仍读到旧库存，refresh 后才变成 1](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/hibernate.md)

**边做边看**　[09.05　Hibernate 和 MyBatis 访问同一张表，为什么读到两个库存](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/05-data/README.md#learn-b0702)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/05-data/README.md#try-b0702)

Hibernate ORM 在持久化上下文中跟踪受管实体。脏检查识别对象的字段变化，在刷新阶段将待处理的修改同步到数据库。

**例子**　在普通事务中加载受管的 `Book`，调用 `book.setStock(0)`。采用默认刷新策略时，Hibernate 可在提交前生成更新语句。

**辨析**　刷新也可能发生在查询之前。SQL 已发出并不等于事务已经提交，后续回滚仍可撤销事务中的写入。脱管对象也不会自动被持续跟踪。

**合上笔记想一想**　为什么日志里已经出现 UPDATE，最后重新查询却仍看到旧库存？

原始资料　[docs.hibernate.org](https://docs.hibernate.org/orm/7.1/introduction/html_single/)

<a id="term-03"></a>

## MyBatis（Java）

**第一次学**　[MyBatis 用一个没有方法体的接口执行 SQL，返回的 1 到底是什么](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/mybatis.md)

**边做边看**　[09.05　Hibernate 和 MyBatis 访问同一张表，为什么读到两个库存](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/05-data/README.md#learn-b0703)　·　[独立练习与参考解法](https://github.com/BuiltByChance/java-spring-practice/blob/main/practice/05-data/README.md#try-b0703)

以 SQL 映射为中心，开发者编写语句，由框架绑定参数并将结果映射到对象。可用 `resultMap` 处理列名、属性名和关联结构的差异。

**例子**　在映射语句中写 `WHERE id = #{id}` 传入图书编号，再把查询结果中的 `book_title` 映射给对象的 `title` 属性。

**辨析**　`#{id}` 通过预处理语句绑定参数，`${id}` 执行文本替换。普通输入值应使用绑定参数。修改查询返回的对象后仍需明确执行更新语句。

**合上笔记想一想**　修改返回对象后一直没有 UPDATE，应检查哪种映射操作是否被调用？

原始资料　[mybatis.org](https://mybatis.org/mybatis-3/sqlmap-xml.html)

<a id="term-04"></a>

## SQLAlchemy（Python）

**第一次学**　[SQLAlchemy 先把一行书记录读成对象，再让两次修改一起成功](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/sqlalchemy.md)

**边做边看**　[08.05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#learn-b0704)　·　[独立练习与参考解法](https://github.com/BuiltByChance/backend-engineering-review/blob/main/practice/05-fastapi/README.md#try-b0704)

ORM 层通过 `Session` 管理对象身份、待写入的变更和事务。刷新将变更发送给数据库，提交完成事务，回滚则撤销未提交的写入。

**例子**　在既有会话中使用 `with session.begin()` 包裹扣库存和新增借阅。正常退出时提交，异常传播出该代码块时回滚。

**辨析**　会话承载可变事务状态。不同线程应使用各自的 `Session`，不同并发异步任务应分别使用 `AsyncSession`。

**合上笔记想一想**　两个同时执行的借阅任务为什么不宜共用一个会话，即使它们访问同一数据库？

原始资料　[docs.sqlalchemy.org](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)

<a id="term-05"></a>

## Prisma ORM（Node.js 与 TypeScript）

**第一次学**　[Prisma 从模型文件生成查书工具，再用事务留下正确的借阅记录](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/prisma.md)

**边做边看**　[10.07　Prisma 从 schema 生成客户端，验证借阅与回滚](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/07-prisma/README.md#learn-b0705)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/07-prisma/README.md#try-b0705)

以 Prisma ORM 6 为例，生成的 Prisma Client 可按模型声明查询所需字段与关联，并根据查询形状推断 TypeScript 返回类型。

**例子**　查图书列表时，`include` 可带回借阅记录。若只需读者编号，可在不需要其他字段的关联层内用 `select` 缩小结果集。

**辨析**　一次客户端调用可能对应联结查询或多次数据库查询。要核对版本、数据库支持、加载策略和 SQL 日志，不能只数方法调用。

**合上笔记想一想**　只想展示几列借阅信息，如何避免把关联对象的全部字段带回？

原始资料　[prisma.io](https://www.prisma.io/docs/orm/v6/prisma-client/queries/relation-queries)

<a id="term-06"></a>

## TypeORM（Node.js 与 TypeScript）

**第一次学**　[TypeORM 把一本书从 A 架挪到 B 架，B 不存在时怎样撤销](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/typeorm.md)

**边做边看**　[10.08　TypeORM 用一个事务把书从 A 架移到 B 架](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/08-typeorm/README.md#learn-b0706)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/08-typeorm/README.md#try-b0706)

以实体为中心提供仓库接口。`EntityManager` 可操作多类实体，`Repository` 则把常用查询与保存操作限定在某个具体实体上。

**例子**　用 `dataSource.getRepository(Book)` 获得图书仓库，调用 `findOneBy` 查出图书。先判断结果是否存在，再修改书名并等待 `save` 完成。

**辨析**　事务回调中应使用回调传入的管理器或从它取得的仓库。随手使用外层仓库，操作可能落到另一条连接上。

**合上笔记想一想**　为什么在事务内保存新书时要从事务管理器重新取得仓库？

原始资料　[typeorm.io · 1](https://typeorm.io/docs/working-with-entity-manager/working-with-repository/) · [typeorm.io · 2](https://typeorm.io/docs/advanced-topics/transactions/)

<a id="term-07"></a>

## Sequelize（Node.js）

**第一次学**　[Sequelize 为什么改了数据库还要 reload，怎样让扣书和登记一起撤销](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/sequelize.md)

**边做边看**　[10.09　Sequelize 用 PostgreSQL 验证两张表一起回滚](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/09-sequelize/README.md#learn-b0707)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/09-sequelize/README.md#try-b0707)

以 Sequelize 6 为例，模型描述表的字段与行为，模型实例代表具体记录。构建实例与将其持久化是两个可分开的步骤。

**例子**　`Book.build(data)` 先创建内存对象，`await book.save()` 才写入新行。希望一次完成两步时可用 `await Book.create(data)`。

**辨析**　修改已加载对象的属性后要等保存成功再报告结果。忽略异步保存返回的 Promise，会让后续逻辑过早运行。

**合上笔记想一想**　调试器中已经能看到图书对象，为何重新打开数据库仍找不到这条记录？

原始资料　[sequelize.org](https://sequelize.org/docs/v6/core-concepts/model-instances/)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

在测试数据库准备三条借阅记录，分别关联三本书。先取记录，再逐条按需读取书名，观察是否执行了四次查询。改为显式加载所需关联并核对相同结果。比较日志中的语句数和返回行数，解释为什么减少往返也可能增加单次传输量。

</details>

[← 上一章](06-services.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-07)　·　[下一章 →](08-tests.md)
