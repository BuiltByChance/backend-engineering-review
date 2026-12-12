# 只剩一本书，两位读者同时点击借阅

[返回复习目录](../README.md) · [查看可运行的实验程序](demo.py)

库存为 1 时，两位不同读者同时申请借书，只能生成一笔有效借阅。如果同一位读者因为没有收到响应又发了一遍请求，两次调用却应该拿到相同结果。这个实验分别验证这两条规则，还会在扣减库存后故意中断一次操作。

## 先预测，再运行

1. 准备带 `sqlite3` 标准库的 Python 3，建议使用 3.10 或更高版本。在仓库根目录打开终端。
2. 先写下预测。两人各发一次请求与一人重复发送同一个请求，分别应该有几条借阅单、几条回执？
3. 运行下面的命令。若本机 Python 命令为 `python3` 或 `py -3`，替换命令开头的 `python` 即可。

```sh
python lab/demo.py
```

程序只创建本地临时数据库，每次从空白状态开始。无需安装第三方包或连接网络。每个工作线程使用独立的 SQLite 连接。实验结束时，程序关闭连接并自动清理临时目录。

## 核对结果

一次运行可能显示以下内容。第二行的赢家可能是 Anna 或 Bo，先后顺序由运行时调度决定。五项检查都通过才会打印完整的五行 `PASS`。

```text
1 PASS  rollback         stock=1 loans=0 receipts=0
2 PASS  winner=Bo        stock=0 loans=1 receipts=2
3 PASS  replay           same success and same rejection
4 PASS  key conflict     stock=1 loans=0 receipts=0
5 PASS  concurrent retry stock=0 loans=1 receipts=1
```

| 步骤 | 改变的条件 | 应观察到的结果 |
| --- | --- | --- |
| 1 | 扣减 42 号书后、登记借阅前抛出异常 | 库存恢复为 1，两张记录表都为空 |
| 2 | Anna 与 Bo 同时借 42 号书 | 一人成功，一人库存不足。共 1 张借阅单和 2 张回执 |
| 3 | 两人分别用原标识重试 | 成功者拿到原单号，另一人仍得到原先的拒绝结果 |
| 4 | 成功者保留原标识，改借 43 号书 | 发生请求标识冲突，43 号书库存保持为 1 |
| 5 | Chen 同时发送两份完全相同的 43 号书借阅请求 | 两次调用都拿到同一张借阅单。共 1 张借阅单和 1 张回执 |

`stock` 是指定图书的剩余数量，`loans` 只统计成功借阅，`receipts` 记录已完成的业务决定，包括库存不足。每一步都重新打开数据库连接核对已提交的状态。

## 读懂事务

先读 `run`，再跟踪 `race → borrow → write_transaction`。读到 `return` 时先停一下，判断提交动作是否已经发生。

<details>
<summary>为什么两位读者不能都借到最后一本？</summary>

`Barrier(2)` 让两个线程都准备好后再一起出发。SQLite 同时只允许一个写事务。`BEGIN IMMEDIATE` 在查回执之前就申请写事务，另一条连接需要等待，如果超过设定的等待时间则可能报忙。

```sql
UPDATE books SET stock=stock-1 WHERE id=? AND stock>0
```

检查库存与扣减写在同一条 SQL 中。先执行的请求修改一行，产生借阅单并提交。后执行的请求看到库存为零，修改行数为零。程序确认图书确实存在后，把本次拒绝保存为回执。表上的 `CHECK (stock >= 0)` 另行约束合法的库存值。

</details>

<details>
<summary>为什么还需要回执？只用库存大于零这个条件能保证幂等吗？</summary>

假设第一次借阅已经提交，但响应丢失。重试时库存为零，单靠库存检查会把先前的成功误报为失败。若库存超过一本，同一请求还可能重复扣减。

程序把 `(reader, request_key)` 作为回执主键。查到回执后，先确认图书编号相同，再直接返回原单号或原来的拒绝结果。用同一标识改借别的书会抛出 `KeyConflict`。在本实验的约定中，库存补充后希望重新尝试借阅，应使用新的请求标识。

</details>

<details>
<summary>为什么故意抛出的异常没有留下半笔操作？</summary>

扣库存、写借阅单、写回执在同一事务内执行。正常 `return` 会先离开 `with write_transaction(db)`，上下文管理器成功提交后，调用者才收到结果。异常则触发 `ROLLBACK`，未提交的扣减被撤销。异常中断没有形成已完成的业务决定，所以不会写入拒绝回执。

</details>

## 延伸复习

- **增加库存。** 在程序副本里把 43 号书的初始库存改为 2，并相应调整第 4、5 步的库存预期。预测第 5 步结束时还有几本书，为什么即使库存充足也只生成一张借阅单？
- **区分请求与读者。** 保持 42 号书库存为 1，把 Bo 的请求标识改为与 Anna 相同的 `A1`。预测第 2 步回执数，再检查联合主键中哪个字段起了作用。
- **扩大系统边界。** 若借阅成功后还要发送通知，SQLite 回滚无法撤销已发出的消息。尝试画出先把通知任务与借阅单放进同一事务，再由独立任务发送的流程。思考接收方如何处理重复通知。

这个实验属于数据库集成测试。它能验证本地 SQLite 中的事务、约束与重试行为。迁移到其他数据库时，应重新验证各自的并发写入、隔离级别和锁等待规则。多次运行可观察不同赢家，但有限次运行无法穷尽所有调度顺序。

## 官方资料

- SQLite 的[事务模式](https://www.sqlite.org/lang_transaction.html)和[隔离行为](https://www.sqlite.org/isolation.html)解释了写事务竞争与可见性。
- Python 的 [sqlite3](https://docs.python.org/3/library/sqlite3.html)、[线程屏障](https://docs.python.org/3/library/threading.html#barrier-objects)和[临时目录](https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory)对应程序中的数据库操作、同时出发与文件清理。
- AWS Builders’ Library 的[幂等 API 与安全重试](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)讨论请求标识、重复请求与意图冲突。
