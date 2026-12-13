# 05　FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交

[← 上一章](../04-flask/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)　·　[下一章 →](../06-go/README.md)

**验收目标**　定义输入约束，原子扣减库存，失败时回滚，用浏览器确认刷新后仍能看到真实库存。

**实测**　Python 3.13、FastAPI、SQLAlchemy 2、SQLite。验证 API 契约、重启持久化以及 Chrome 端到端流程

<details>
<summary>本章文件 · 6 份</summary>

- [e2e.py](e2e.py)
- [index.html](index.html)
- [main.py](main.py)
- [requirements.txt](requirements.txt)
- [storage.py](storage.py)
- [test_api.py](test_api.py)

</details>

<a id="learn-b0504"></a>

**先读懂这一步**　[FastAPI](../../learn/fastapi.md)

<details>
<summary>先修回顾与原始资料 · FastAPI</summary>

**FastAPI**　使用 Python 类型标注描述输入，借助 Pydantic 对参数进行解析与校验，并能把参数约束写入自动生成的 API 文档。

[fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/)　·　[独立练习](#try-b0504)

</details>

使用独立环境、Python 3.11 以上和 SQLite 3.35 以上。`python -c "import sqlite3;print(sqlite3.sqlite_version)"` 查看实际运行库。本章使用 UPDATE RETURNING。执行以下命令。

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app --host 127.0.0.1 --port 8385
```

先到 `http://127.0.0.1:8385/docs`，展开 GET，填书号 1 发送。新目录的初始库存为 2。再打开 POST，正文依次填 `{"count":"1"}`、`{"count":2}`、`{"count":1}`，预期依次返回 422、201、409。访问首页确认状态。使用同一份 books.db 重启不会自动回满，想重做请使用另一份全新的测试数据库或运行下方隔离测试。

## 请求进入后在何处失败

**[main.py](main.py)**

```python
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from storage import Book, Loan, initialise, deduct

class Order(BaseModel):
    count: int = Field(strict=True, ge=1, le=3)

def create_app(path="books.db"):
    @asynccontextmanager
    async def lifespan(app):
        app.state.engine = initialise(path)
        try:
            yield
        finally:
            app.state.engine.dispose()

    app = FastAPI(lifespan=lifespan)

    @app.get("/", include_in_schema=False)
    def page():
        return FileResponse(Path(__file__).with_name("index.html"))

    @app.get("/books/{book_id}")
    def show(book_id: int):
        with Session(app.state.engine) as db:
            book = db.get(Book, book_id)
            if book is None:
                raise HTTPException(404, "unknown book")
            return {"id": book.id, "stock": book.stock}

    @app.post("/books/{book_id}/loans", status_code=201)
    def lend(book_id: int, order: Order):
        with Session(app.state.engine) as db, db.begin():
            left = deduct(db, book_id, order.count)
            if left is None:
                if db.get(Book, book_id) is None:
                    raise HTTPException(404, "unknown book")
                raise HTTPException(409, "not enough copies")
            loan = Loan(book_id=book_id, quantity=order.count)
            db.add(loan)
            db.flush()
            result = {"loan": loan.id, "stock": left}
        return result
    return app

app = create_app()
```

路径参数按 int 解析，正文由 Pydantic 模型描述。strict=True 使数字字符串也无法通过。请求格式合法却找不到书，返回 404。能找到却不足，返回 409。`/openapi.json` 展示自动生成的接口契约。读写使用同步 SQLAlchemy Session，处理函数使用 def。若切换异步数据库驱动，要成套使用相应的异步会话和等待方式。

## 不让两个写请求共用一次旧读数

<a id="learn-b0704"></a>

**先读懂这一步**　[SQLAlchemy](../../learn/sqlalchemy.md)

<details>
<summary>先修回顾与原始资料 · SQLAlchemy</summary>

**SQLAlchemy（Python）**　ORM 层通过 `Session` 管理对象身份、待写入的变更和事务。刷新将变更发送给数据库，提交完成事务，回滚则撤销未提交的写入。

[docs.sqlalchemy.org](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)　·　[独立练习](#try-b0704)

</details>

**[storage.py](storage.py)**

```python
from sqlalchemy import CheckConstraint, ForeignKey, create_engine, update, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Book(Base):
    __tablename__ = "book"
    __table_args__ = (CheckConstraint("stock >= 0"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    stock: Mapped[int]

class Loan(Base):
    __tablename__ = "loan"
    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    quantity: Mapped[int]

def initialise(path):
    engine = create_engine("sqlite:///" + str(path), echo=False)
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        if db.get(Book, 1) is None:
            db.add(Book(id=1, stock=2))
            db.add(Book(id=2, stock=0))
    return engine

def deduct(db, book_id, count):
    change = (update(Book)
              .where(Book.id == book_id, Book.stock >= count)
              .values(stock=Book.stock - count)
              .returning(Book.stock))
    return db.scalar(change)
```

Engine 管理数据库连接来源。Book 和 Loan 描述行与对象的映射，主键定位一行，检查约束守住库存非负。示例在启动时对全新单进程练习库建表填样本。create_all 不负责演化已有表结构。SQLite 的连接监听器会为每条新连接启用外键约束。

- 每次操作独立创建 Session。读取用 db.get，写入则把 `stock >= count` 与减法放进同一条 UPDATE，避免先在 Python 里读旧库存再回写。
- 返回的 left 可能是 0，表示恰好借完。没有更新到行才是 None，再查主键区分 404 与 409。
- db.add 把新记录交给会话，flush 把变更发给数据库并取得主键，不代表永久提交。正常退出 db.begin 后才 commit，异常退出会 rollback。先保存要返回的标量，避免关闭会话后访问失效对象。

此练习应对库存竞争，但还没有处理请求超时后的重复提交。数据库锁等待和连接失败也需要单独处理。不要把“受影响行数为零”解释成所有可能的数据库异常。

## 集成测试检查数据确实写进去了

<a id="learn-b0805"></a>

**先读懂这一步**　[集成测试](../../learn/integration-testing.md)

<details>
<summary>先修回顾与原始资料 · 集成测试</summary>

**集成测试（Integration Testing）**　让多个实际组件共同运行，检查接口契约、对象装配、数据库映射及事务等边界。选择真实依赖的范围取决于本次要验证的行为。

[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/testing/integration.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-framework/reference/testing/testcontext-framework/tx.html)　·　[独立练习](#try-b0805)

</details>

**[test_api.py](test_api.py)**

```python
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from main import create_app
from storage import Loan

def test_contract(tmp_path):
    app = create_app(tmp_path / "test.db")
    with TestClient(app) as c:
        url = "/books/1/loans"
        for value in [0, -1, "1", True, 4]:
            assert c.post(url, json={"count":value}).status_code == 422
        assert c.post("/books/9/loans", json={"count":1}).status_code == 404
        assert c.get("/books/1").json()["stock"] == 2
        result = c.post(url, json={"count":2})
        assert result.status_code == 201 and result.json()["stock"] == 0
        assert c.post(url, json={"count":1}).status_code == 409
        assert c.get("/books/1").json()["stock"] == 0
        with Session(app.state.engine) as db:
            assert db.scalar(select(func.count()).select_from(Loan)) == 1

def test_restart(tmp_path):
    path = tmp_path / "restart.db"
    with TestClient(create_app(path)) as c:
        assert c.post("/books/1/loans", json={"count":1}).status_code == 201
    with TestClient(create_app(path)) as c:
        assert c.get("/books/1").json()["stock"] == 1


def test_rollback(tmp_path, monkeypatch):
    import main
    import pytest
    path = tmp_path / "rollback.db"
    app = create_app(path)
    original = main.deduct

    def fail_after_update(db, book_id, count):
        assert original(db, book_id, count) == 1
        raise RuntimeError("test failure after update")

    with TestClient(app) as c:
        with monkeypatch.context() as patches:
            patches.setattr(main, "deduct", fail_after_update)
            with pytest.raises(RuntimeError, match="after update"):
                c.post("/books/1/loans", json={"count":1})
        assert c.get("/books/1").json()["stock"] == 2
        with Session(app.state.engine) as db:
            assert db.scalar(select(func.count()).select_from(Loan)) == 0
        assert c.post("/books/1/loans", json={"count":1}).status_code == 201
```

每个测试通过 tmp_path 得到独立路径，with TestClient 进入并退出 lifespan。测试横跨参数解析、路由、事务和真实 SQLite，断言数据库里只有一次成功的借阅。第二个测试重新构造应用，证明结果不依赖旧的 Python 对象。第三个用 monkeypatch 在扣减后模拟异常，确认事务恢复库存，随后验证仍可成功借阅。这些检查没有真实浏览器和 TCP。

## 从按钮到数据库，再从服务器读回

<a id="learn-b0806"></a>

**先读懂这一步**　[端到端测试](../../learn/e2e-testing.md)

<details>
<summary>先修回顾与原始资料 · 端到端测试</summary>

**端到端测试（E2E，End-to-End Testing）**　从用户入口操作系统，穿过页面、服务和存储，验证关键任务能否完成。应优先选择少量价值高、跨组件的路径。

[playwright.dev · 1](https://playwright.dev/docs/writing-tests)　·　[playwright.dev · 2](https://playwright.dev/docs/best-practices)　·　[独立练习](#try-b0806)

</details>

打开 [前端代码](index.html) 对照点击事件。它在请求时禁用按钮，成功或冲突都重新读取库存，对无法判断结果的网络错误提示先确认。以下端到端脚本自己启动本机临时端口和数据库，无需重置手工练习数据。

```sh
python -m pip install playwright
python -m playwright install chromium
python e2e.py
```

也可将 CHROME_BIN 设置成已有本机 Chrome 可执行文件的绝对路径，跳过浏览器下载。若超时，先看页面是否加载、接口状态和数据库路径，再检查定位器。使用可见文本和角色断言，不能依赖延迟几秒便假定请求已完成。

**[e2e.py](e2e.py)**

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import os, socket, threading, time
from playwright.sync_api import sync_playwright, expect
import uvicorn
from main import create_app

with TemporaryDirectory() as tmp, socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    url = "http://127.0.0.1:" + str(sock.getsockname()[1])
    app = create_app(Path(tmp) / "isolated.db")
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
    thread.start()
    try:
        for _ in range(120):
            if server.started:
                break
            time.sleep(.05)
        if not server.started:
            raise RuntimeError("server did not start")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROME_BIN") or None)
            page = browser.new_page()
            page.goto(url)
            expect(page.locator("#stock")).to_have_text("可借 2 本")
            for n in (1, 0):
                page.get_by_role("button", name="借一本").click()
                expect(page.locator("#stock")).to_have_text(f"可借 {n} 本")
            page.reload()
            expect(page.locator("#stock")).to_have_text("可借 0 本")
            page.get_by_role("button").click()
            expect(page.locator("output")).to_have_text("库存不足")
            browser.close()
            print("2 -> 1 -> 0 -> reload -> 409 UI OK")
    finally:
        server.should_exit = True
        thread.join(timeout=8)
```

## 独立验收

将最后一个故障点移到写入借阅记录并执行 flush 之后、事务退出之前。在隔离测试里证明两张表都没有变化，随后再正常借出一次。

<details>
<summary>一种实现</summary>

给 create_app 增加仅由测试传入的钩子参数，默认空操作。在 db.begin 范围内、db.flush() 之后调用。传入会抛 RuntimeError 的测试函数，使用 pytest.raises 包住请求。重新打开一个 Session，确认 Book 1 仍有 2 本且 Loan 数量为 0。用同一测试库创建无故障的新应用再借 1 本，确认库存 1、记录数 1。不要给公开 API 增加触发故障的开关。

</details>

[请求模型](https://fastapi.tiangolo.com/tutorial/body/) · [FastAPI 测试](https://fastapi.tiangolo.com/tutorial/testing/) · [SQLAlchemy ORM](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) · [会话事务](https://docs.sqlalchemy.org/en/20/orm/session_basics.html) · [SQLite RETURNING](https://www.sqlite.org/lang_returning.html) · [Playwright Python](https://playwright.dev/python/docs/intro)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0504"></a>

### FastAPI

在 FastAPI 的本地文档页发送数字 1、字符串 1、数字 4 与一个库存不足的合法请求。

<details>
<summary>核对做法与结果</summary>

查看 /openapi.json 与实际响应。严格整数和范围约束先拦下两项不合法输入，返回 422。合法请求进入业务层，缺少库存时得到 409，成功写入为 201。

[回看讲解](#learn-b0504)

</details>

<a id="try-b0704"></a>

### SQLAlchemy（Python）

在 SQLAlchemy 的扣库存和写借阅记录之间人为抛出测试异常，用第二个 Session 查结果。

<details>
<summary>核对做法与结果</summary>

把条件更新和新增记录放在同一 db.begin() 内。异常离开事务上下文后应回滚。flush 后已有编号不代表已提交，另开会话读取应看到原库存且无新记录。

[回看讲解](#learn-b0704)

</details>

<a id="try-b0805"></a>

### 集成测试（Integration Testing）

把 API 客户端与临时 SQLite 文件接在一起。两次申请最后一本书，如何验证数据库和响应一致？

<details>
<summary>核对做法与结果</summary>

通过同一临时库执行两次请求，预期一次 201、另一次 409。独立查询时库存 0，借阅记录只有一条。用独立测试目录和生命周期，避免连到开发用数据库。

[回看讲解](#learn-b0805)

</details>

<a id="try-b0806"></a>

### 端到端测试（E2E，End-to-End Testing）

借阅按钮点击后页面显示成功，怎样证明并非只更新了前端数字？

<details>
<summary>核对做法与结果</summary>

让浏览器连接实际后端，点击并等待目标请求和界面更新。刷新或另开页面，重新 GET 核对库存，再检查借阅记录。演练冲突时显示失败且可恢复，不能只看截图。

[回看讲解](#learn-b0806)

</details>

---

[← 上一章](../04-flask/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)　·　[下一章 →](../06-go/README.md)
