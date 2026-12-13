# SQLAlchemy 先把一行书记录读成对象，再让两次修改一起成功

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-fastapi/README.md)　·　[独立练习](../practice/05-fastapi/README.md#try-b0704)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[Python](python.md)　·　[MySQL](mysql.md)

有两件事必须成对出现。书的库存从 2 变成 1，同时新增一条借出 1 本的记录。假如第一件事执行了，第二件事失败，库存就和账本对不上。要看懂配套的借阅程序，先把网页放在一边，专心观察数据库。

SQLAlchemy 是 Python 访问关系数据库的工具。它既能用表达式组装 SQL，也提供 ORM，即让程序中的对象和数据库表中的行对应。在 `practice/05-fastapi` 的副本准备虚拟环境，执行 `python -m pip install -r requirements.txt`。需要 SQLite 3.35 或以上支持本课的 RETURNING 语法。以下使用临时内存数据库，每次运行都从头开始。

## 第一步，描述一行数据的形状

新建 `shelf_db.py`。先写以下内容，运行 `python shelf_db.py`。

```python
from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Book(Base):
    __tablename__ = "book"
    id: Mapped[int] = mapped_column(primary_key=True)
    stock: Mapped[int]

engine = create_engine("sqlite:///:memory:")
Base.metadata.create_all(engine)

with Session(engine) as db, db.begin():
    db.add(Book(id=1, stock=2))

with Session(engine) as db:
    item = db.get(Book, 1)
    print(item.id, item.stock)
    print(db.scalar(select(Book.stock).where(Book.id == 1)))
```

先看输出的 1 2 和下一行 2。两个 2 表示同一列的值。前一种读法先得到一整本书的对象，再从对象读字段。后一种只选中库存列，scalar 取第一行第一列的单个值。

- Base 继承库提供的基础类。pass 是空语句，让没有其他内容的类体在语法上完整。继承 Base 的 Book 会把自己的表登记到同一套描述信息中。
- `__tablename__` 对应 SQL 中的表名。`id: Mapped[int]` 里，冒号右边是类型标注，说明该属性映射整数值。等号右边进一步标出主键。stock 也有映射说明，工具可以根据标注建列。
- engine 是连接数据库的入口。这里用内存 SQLite。`create_all` 根据登记好的结构创建缺失的表。改过类定义后它不会自动改造现有的列。
- Session 是本次读写使用的会话。`with Session(engine) as db, db.begin():` 先打开会话，再开始一组要共同提交或放弃的修改，这一组叫事务。缩进结束时先处理事务，再关闭会话。执行 add 把新对象交给会话，在正常完成事务时写入并提交。

## 第二步，故意让修改失败

在同一文件末尾追加以下内容，重新运行。

```python
try:
    with Session(engine) as db, db.begin():
        item = db.get(Book, 1)
        item.stock -= 1
        db.flush()
        print("事务内", item.stock)
        raise ValueError("暂时无法登记借阅")
except ValueError as error:
    print(error)

with Session(engine) as db:
    print("重新查询", db.get(Book, 1).stock)
```

事务内打印 1。flush 把尚未发送的变动发给数据库。此时仍能撤销。raise 抛出的异常越过 db.begin 的范围，它自动做 rollback，放弃本事务修改。外面的 except 才接住错误，所以新会话查到 2。这是区分 flush 和最终 commit 的直接证据。暂时去掉 raise，重跑应查到 1，随后恢复原样。

如果把异常在事务内部捕获、忽略并正常离开，管理器看到的可能是正常结束，已经做的修改就有可能提交。失败逻辑放在哪里会改变结果。

## 第三步，让数据库自己判断够不够

回看上一步，读取和扣减是两件事。多人同时操作时可能都读到旧值。在文件末尾加以下代码，让条件和减法进入同一条更新语句。

```python
def borrow(count):
    if type(count) is not int or count < 1:
        raise ValueError("数量必须为正整数")
    change = (update(Book)
              .where(Book.id == 1, Book.stock >= count)
              .values(stock=Book.stock - count)
              .returning(Book.stock))
    with Session(engine) as db, db.begin():
        return db.scalar(change)

print(borrow(2))
print(borrow(1))
```

`update(Book)` 指定要改的表。外层长圆括号允许在多行里写同一个表达式。每个点号接着构造语句，where 的两个条件要同时满足，values 表示按原列值减去这次借的数量，returning 要回更新后的库存。假设 count 为 2，它表达的意思近似如下。

```sql
UPDATE book SET stock = stock - 2
WHERE id = 1 AND stock >= 2
RETURNING stock;
```

第一次正好借光，返回整数 0，正常离开 with 后提交。第二次没有可更新的行，scalar 返回 None。用 `if not left` 会把这两种不同情况合并，需要明确写 `if left is None`。没有更新到行还可能是书号不存在，要区分原因就再查一下这本书。

## 最后拼回配套的两张表

打开 storage.py。Loan.book_id 通过 `ForeignKey("book.id")` 指向书表中的标识，防止借阅记录引用不存在的书。SQLite 练习里每次连接都启用外键。`CheckConstraint("stock >= 0")` 又要求数据库拒绝负数。主项目把扣减函数写成 `deduct(db, book_id, count)`，把打开事务的责任放到了调用方 main.py。

为什么不直接调用上面这个 borrow？它自己完成了提交。再写 Loan 失败时，前面的事务已经结束。配套版把相同 db 传给扣减和写借阅两步，共用一个事务，db.flush 取到新编号后仍然可以一起回滚。这个设计还需要为网络超时后重试等情况另行考虑重复提交。

<details>
<summary>迁移练习　连续借 1、2、1 本，三次返回值和最终余量是多少？</summary>

将最后两条 print 改成三次调用，初始库存为 2，前面的故障实验仍保留 raise。第一次扣 1 剩 1。第二次不满足 1 ≥ 2，得到 None，仍剩 1。最后一次恰好用光，得到 0。再开一个新 Session 读回结果。若得到不同答案，先查是否去掉了故障实验的 raise，导致初始库存已变。

</details>

[ORM 从建表到查询](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)　·　[UPDATE 和 RETURNING](https://docs.sqlalchemy.org/en/20/tutorial/data_update.html)　·　[事务管理](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html)

## 换个情况，自己判断

SQLAlchemy 的 Session 已经 flush 了扣库存操作，登记借阅时出错，随后同一事务回滚。初始 2 本，扣了 1 本，最终如何？

- **A**　扣掉两本，因为回滚会重放上次 SQL
- **B**　仍有 2 本，flush 后尚未提交，能够回滚
- **C**　只剩 1 本，flush 之后绝对无法撤销

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** flush 可以把变更发送到数据库，但没有独立提交。两项在同一个可回滚事务里，前一步可以一起撤回。

**如果你选了 A**　回滚撤销这批修改，不是在原有库存上再次执行扣减。

**如果你选了 C**　把同步待处理语句和最终提交混在了一起。

</details>

---

**继续动手**　[FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](../practice/05-fastapi/README.md)　·　[独立完成一道变式](../practice/05-fastapi/README.md#try-b0704)

**原始资料**　[docs.sqlalchemy.org](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)

[← Django](django.md)　·　[专题目录](README.md)　·　[FastAPI →](fastapi.md)
