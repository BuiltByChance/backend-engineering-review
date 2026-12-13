# 集成测试怎样发现“接口说成功，换个连接却找不到记录”

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-fastapi/README.md)　·　[独立练习](../practice/05-fastapi/README.md#try-b0805)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[pytest](pytest.md)　·　[FastAPI](fastapi.md)　·　[SQLAlchemy](sqlalchemy.md)

单独检查输入范围、单独检查减法都通过，实际请求仍可能出错。比如代码改动了一个 Python 对象，却忘记把事务提交给数据库。要发现这种问题，需要让真正的路由、参数校验、业务代码和数据库协同工作，再从另一个位置验证结果。这类检查叫集成测试。

## 把测试库与平时练习的库隔开

在 `practice/05-fastapi` 的副本中启用虚拟环境，执行 `python -m pip install -r requirements.txt`。新建 `test_persist.py`，只运行 `python -m pytest -q test_persist.py`。不需要手动启动 Uvicorn。

```python
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from main import create_app
from storage import Book, Loan

def test_persist(tmp_path):
    path = tmp_path / "copy.db"
    app = create_app(path)

    with TestClient(app) as client:
        url = "/books/1/loans"
        ok = client.post(url, json={"count": 2})
        assert ok.status_code == 201
        refused = client.post(url, json={"count": 1})
        assert refused.status_code == 409

        with Session(app.state.engine) as db:
            assert db.get(Book, 1).stock == 0
            assert list(db.scalars(select(Loan.quantity))) == [2]

    with TestClient(create_app(path)) as fresh:
        assert fresh.get("/books/1").json()["stock"] == 0
```

tmp_path 是 pytest 提供的临时目录对象，每个测试有自己的一份。斜线在这里拼路径。第一次创建应用时指向 copy.db，和手动练习使用的 books.db 无关。测试成功显示 1 passed。

`with TestClient(app)` 会运行应用启动步骤，建表并初始化库存。两个 POST 在同一套数据上先后发生。接下来用新的数据库会话独立查询。`select(Loan.quantity)` 只看数量这一列，`scalars` 依次取每行的这一列，list 收集成列表。正确情况是 `[2]`，既能证明第一次借的本数写对了，也能证明被拒绝的请求没有额外留下 1 本的记录。

第二个 TestClient 已退到第一个 with 之外。它用同一个路径创建新的应用，旧应用的内存对象不会继续当库存使用。若误换成另一个文件，会重新得到 2。这不是模拟整机断电，但足以区分应用对象的生命期与文件中保存的数据。

## 故障应该放在哪一行

打开配套 test_api.py，找到 test_rollback。它临时替换 main 里正在使用的 deduct 名字。替身先调用原函数，确认扣减后得到 1，再抛出异常。这样失败发生在执行更新之后、完成事务之前。

`with pytest.raises(RuntimeError, match="after update"):` 表示这段代码**应该**抛出指定类型且文字匹配的异常。没有抛出也算失败。monkeypatch.context 的范围结束后会恢复旧函数，随后重新读库存应该是 2，Loan 记录数应为 0。最后正常再借一次，验证功能仍能继续使用。执行 `python -m pytest -q test_api.py -k rollback` 看这一条结果。

这里已经连接真实 SQLite，但 TestClient 直接调用应用，不经过真实 TCP 端口。SQLite 的锁和数据类型也不能代替生产数据库的全部行为。要验证特定数据库的并发保证，要用相应数据库和独立连接另做实验。

<details>
<summary>练习　如果开发者把错误消息显示为成功，但数据库没变，哪些检查能发现？</summary>

只看状态码和响应正文可能全部通过。上面读回的 stock 仍是 2，数量列表为空，都会违反预期。如果错误只出在浏览器展示，API 和数据库反而可能全部正确，那就需要下一篇从按钮开始的检查。

</details>

[FastAPI 测试](https://fastapi.tiangolo.com/tutorial/testing/)　·　[pytest 临时目录](https://docs.pytest.org/en/stable/how-to/tmp_path.html)　·　[临时替换](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)

## 换个情况，自己判断

写入接口说成功。同一连接能查到记录，独立连接却查不到。想测出漏提交的问题，应怎样验收？

- **A**　沿用写入事务再查一次就足够
- **B**　请求结束后用新连接查同一库
- **C**　换成另一个全新的内存数据库再查

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 在合适的隔离设置下，新事务可验证先前修改是否已经成功提交。先确认不是两个不同内存库。

**如果你选了 A**　同一个事务通常能看自己的未提交改动，容易给出假成功。

**如果你选了 C**　不同数据库本来就没有相同记录，这不能单独证明上一笔没有提交。

</details>

---

**继续动手**　[FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](../practice/05-fastapi/README.md)　·　[独立完成一道变式](../practice/05-fastapi/README.md#try-b0805)

**原始资料**　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/testing/integration.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-framework/reference/testing/testcontext-framework/tx.html)

[← FastAPI](fastapi.md)　·　[专题目录](README.md)　·　[端到端测试 →](e2e-testing.md)
