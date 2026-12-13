# 改错挑战 · 借阅记录没有写成，库存为什么少了一本

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)

**目标**　用 SQL 条件更新与一个事务保证库存和借阅记录共同生效，通过独立连接验证并发结果。

**实测**　Python 3.13。已验证初始实现触发失败，参考实现通过同一套 4 项检查。

## 先复现失败

工作目录 `practice/challenge`。运行环境为 Python 3.10+ 标准库。初始文件特意保留了问题，第一次出现失败属于预期。只改 [work.py](work.py)，保留 [检查程序](check.py) 作为对照。

每次请求只借一本。某次记录表的插入由于练习编号重复而失败，数据库里没有新增记录，库存却少了一本。第二个故障来自多人同时借最后两本。测试程序为每道题建立独立的临时 SQLite 数据库。没有现成数据库也可以跑。

```sh
python check.py
```

修好后用 `python check.py --answer` 对照。Windows 也可用 `py -3` 代替 python。

## 写下预测后再改

1. `borrow(db, book, ticket)` 使用检查程序传入的空闲连接。成功返回 200，书号未知返回 404，已无库存返回 409。库存不能小于零。
2. 只有扣减成功才插入借阅流水，`ticket` 是唯一的流水号。这里刻意让重复编号抛出 `sqlite3.IntegrityError`，上层才能看到存储故障。异常时两次写入都要回滚。本题暂不把重复请求转换成幂等成功。
3. 阅读检查程序里的并发场景，每个工作线程打开自己的连接。列出请求成功数、冲突数、最终库存与记录数应满足的关系。数据库忙和库存不足要保留不同含义。

**[work.py](work.py)**

```python
def borrow(db, book, ticket):
    with db:
        db.execute("UPDATE stock SET free=free-1 WHERE id=?", (book,))
    with db:
        db.execute("INSERT INTO loan(ticket,book) VALUES(?,?)", (ticket, book))
    return 200
```

## 对照答案

<details>
<summary>先尝试自己修好，再展开看原因和参考代码</summary>

在连接的事务上下文内先执行带条件的更新。由数据库在写入时判断当前库存。受影响行数为零时再用一次查询区分未找到和已耗尽。插入失败的异常穿过上下文，导致回滚。测试使用 sqlite3 默认事务设置，进入连接上下文本身不会自动开启或关闭连接，第一次写入触发事务。改用自动提交模式时要重新设计事务边界。

**[answer.py](answer.py)**

```python
def borrow(db, book, ticket):
    with db:
        update = db.execute(
            "UPDATE stock SET free=free-1 WHERE id=? AND free>0", (book,)
        )
        if update.rowcount != 1:
            exists = db.execute("SELECT 1 FROM stock WHERE id=?", (book,)).fetchone()
            return 409 if exists else 404
        db.execute("INSERT INTO loan(ticket,book) VALUES(?,?)", (ticket, book))
        return 200
```

</details>

## 再加一条测试

将初始库存改为 3，同时发 20 个不同流水号的请求。再用新连接查询持久结果，核对成功次数等于新增流水数，成功次数加剩余库存等于 3。把同一组断言移到 FastAPI 路由测试。

[Python 连接事务上下文](https://docs.python.org/3/library/sqlite3.html#how-to-use-the-connection-context-manager)　·　[SQLite 更新条件](https://www.sqlite.org/lang_update.html)

**回到对应章节**　[04-flask](../04-flask/README.md)　·　[05-fastapi](../05-fastapi/README.md)　·　[06-go](../06-go/README.md)

---

**全部文件**　[answer.py](answer.py)　·　[check.py](check.py)　·　[work.py](work.py)

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)
