# MySQL 从登录、建表、查询走到第一次事务回滚

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0108)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[表、行、键、查询和聚合](basics/sql.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)

**需要时回看**　[Web 技术栈](web-stack.md)

想知道编号 1 的书还有几本。网页进程关闭又重启，数字还应该在。同时有两个请求借同一本时，也不希望库存变成负数。MySQL 是关系型数据库管理系统，负责按表保存记录、接受 SQL、执行约束和事务等操作。

刚开始时请先分清三个东西。mysqld 是实际运行的服务器进程。mysql 是我们在终端用来发送命令的客户端程序。一个服务器里可以有多个命名的数据库，每个库再有多张表。连接成功和已经选对数据库是两步。

## 登录和建一张临时表

本例使用单独的本机 MySQL 8.4 练习实例。按 [官方安装说明](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/installing.html) 为当前系统准备服务器和客户端。使用本机有建临时表权限的练习账户，以下命令假设它叫 learner、端口是 3306。若使用配套实作的初始化账户，在自己环境中换成对应名字。只读的 books_lab_reader 只用于查询现有书目。

```sh
mysql --version
mysql -h 127.0.0.1 -P 3306 -u learner -p
```

第一行显示客户端版本。-h 是主机，大写 P 是端口，-u 是用户名，小写 p 让客户端提示输入口令。不要把真实口令直接粘在命令或公开文件里。进入 `mysql>` 提示符后才输入 SQL。不需要把提示符本身复制进去。

若练习账户已分配可用的空数据库，先 `USE` 那个数据库。否则由有建库权限的练习管理员在全新实例执行以下两句。如果已经存在同名库，换一个新名字，避免覆盖旧数据。

```sql
CREATE DATABASE shelf_practice CHARACTER SET utf8mb4;
USE shelf_practice;
```

继续在同一连接中执行。这里显式创建会话临时表，退出连接后它会消失，方便练习而不留下真实书目。刚创建的空数据库本身仍会保留。

```sql
SELECT VERSION(), DATABASE();
CREATE TEMPORARY TABLE shelf (
  id INT PRIMARY KEY,
  title VARCHAR(80) NOT NULL,
  stock INT NOT NULL CHECK (stock >= 0)
) ENGINE=InnoDB;

INSERT INTO shelf (id, title, stock)
VALUES (1, 'Web', 2), (2, 'Go', 0);
SELECT id, title, stock FROM shelf ORDER BY id;
```

分号结束一条 SQL。VERSION 和 DATABASE 分别确认服务器版本与当前选择的库。`INT` 存整数。`PRIMARY KEY` 让编号唯一。VARCHAR(80) 给标题设置字符长度上限，NOT NULL 要求必须有值。CHECK 检查库存不为负。InnoDB 是本例使用的存储引擎，支持下面要练习的事务。INSERT 中列顺序要和每组值的顺序相同。

## 先把三种查询结果分开

```sql
SELECT title, stock FROM shelf WHERE id = 1;
SELECT title, stock FROM shelf WHERE id = 2;
SELECT title, stock FROM shelf WHERE id = 9;
```

FROM 指到哪张表，WHERE 选出满足条件的行，SELECT 指定要交回的列。第一条得到一行 Web 与 2。第二条得到一行 Go 与 0。第三条没有对应行。若在页面中用「库存是否为零」来判断「有没有这本书」，就会把第二种情况错误地当成第三种。

## 让一次扣减可以撤销

```sql
START TRANSACTION;
UPDATE shelf
SET stock = stock - 1
WHERE id = 1 AND stock >= 1;
SELECT ROW_COUNT();
SELECT stock FROM shelf WHERE id = 1;
ROLLBACK;
SELECT stock FROM shelf WHERE id = 1;
```

事务是一组准备一起确认或撤销的操作。START TRANSACTION 打开本次事务。SET 右边的 stock 指原有库存，减一后交给左边。WHERE 要求书号正确，而且当前至少有一本。`ROW_COUNT()` 紧接 UPDATE，读取刚才受影响的行数，预期是 1。接着在这个连接中看到库存 1，ROLLBACK 后再看是 2。

重试时把所有 `id = 1` 改成 `id = 2`。库存为 0，扣减条件不成立，受影响行数是 0，库存仍是 0。检查和扣减写在同一条更新里，避免先在应用里拿一个可能过时的数字，再无条件覆盖数据库。当借阅还要写另一张流水表，应把成功扣减和对应流水放在同一事务处理，并设计失败回退。

## 把这次经验带到正式练习

把 ROLLBACK 改成 COMMIT，再按书号 1 执行一次。在同一连接后续查询仍是 1，因为修改已提交。退出连接不会保存这张特意创建的临时表。想长期保留记录，要使用普通表并管理数据库的数据目录。配套 schema.sql 就会在独立练习库中创建普通的 books 表，再授予只读账户相应查询权限。

如果命令一直等在 `->` 提示符，先看上一句是否缺少分号或没有闭合引号。若报告没有选择数据库，核对 USE 与 DATABASE()。若提示权限问题，确认当前账户承担的是初始化还是网页查询的工作。

<details>
<summary>独立练习　库存 2，本次想借 3 本，改哪几个数字才能确保两本也不会被误扣？</summary>

用 `SET stock = stock - 3 WHERE id = 1 AND stock >= 3`，让扣减量与检查条件一致。执行后立即查询 ROW_COUNT() 应为 0。再按编号查到库存仍为 2。换成 2 本，条件成立，受影响一行，库存为 0。每轮练习可以用回滚恢复起点。

</details>

[连接服务器](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/connecting.html)　·　[建表](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/creating-tables.html)　·　[临时表](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/create-temporary-table.html)　·　[事务开始、提交与回滚](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/commit.html)

## 换个情况，自己判断

MySQL 的 InnoDB 表中初始库存为 2。显式开始事务，扣 1，当前会话看到 1，随后 ROLLBACK。没有并发改动，再查库存是多少？

- **A**　0
- **B**　2
- **C**　1

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 同一事务能看到自己的暂时修改。回滚撤销尚未提交的扣减，恢复原来的 2。

**如果你选了 A**　ROLLBACK 不是再扣一次，它撤回的是这次事务的修改。

**如果你选了 C**　看到修改后的查询结果并不等于已经提交。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0108)

**原始资料**　[docs.oracle.com](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/commit.html)

[← Apache HTTP Server](apache-httpd.md)　·　[专题目录](README.md)　·　[LAMP →](lamp.md)
