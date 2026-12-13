# FastAPI 怎样分清路径上的 1、问号后的 1 和正文中的 1

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-fastapi/README.md)　·　[独立练习](../practice/05-fastapi/README.md#try-b0504)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[Python Web 框架](python-web.md)　·　[Flask](flask.md)　·　[SQLAlchemy](sqlalchemy.md)

你准备让别人调用借阅接口。别人会问，书号放在哪？数量能写成文字吗？填错了能看出错在哪个字段吗？FastAPI 允许我们用函数参数和类型说明同时表达一部分约定。它据此提取输入、检查数据、生成说明页，最后才让函数做业务判断。

## 第一个 GET，先看类型转换

在 `practice/05-fastapi` 的练习副本里启用独立虚拟环境，按实作要求使用 Python 3.11 或以上，执行 `python -m pip install -r requirements.txt`。新建 `tiny.py`。

```python
from fastapi import FastAPI, HTTPException

app = FastAPI()
books = {1: 2, 2: 0}

@app.get("/books/{book_id}")
def show(book_id: int, extra: int = 0):
    print("进入 show", book_id, extra)
    if book_id not in books:
        raise HTTPException(status_code=404, detail="找不到这本书")
    return {"stock": books[book_id], "after_return": books[book_id] + extra}
```

启动 `python -m uvicorn tiny:app --host 127.0.0.1 --port 8385`。Uvicorn 是接收网络请求、按 ASGI 约定调用应用的服务器。tiny 是文件名去掉 .py，app 是该文件中创建的应用对象。只在本机试验，暂时保持运行。

在浏览器使用 `http://127.0.0.1:8385` 加上下面各段路径。extra 表示假设归还的数量，先假设非负。这里做的是预览，没有写入。

| 路径 | show 有没有运行 | 为什么 |
| --- | --- | --- |
| /books/1 | 有 | 书号为 1，extra 默认 0，得到 2 和 2 |
| /books/1?extra=3 | 有 | 书号为 1，extra 变成整数 3，得到 2 和 5 |
| /books/1?extra=abc | 没有 | extra 不能解析成整数，默认 422 |
| /books/xyz | 没有 | book_id 解析失败，默认 422 |
| /books/9 | 有 | 参数能解析，字典没有此键，主动报告 404 |

`@app.get(…)` 把处理函数登记到指定的 GET 路径。字符串里的 `{book_id}` 表示这一段是可变部分。参数名 book_id 正好和它对应，所以是路径参数。extra 没出现在路径里，本例又是普通整数，就从问号后的查询参数读取。`extra: int = 0` 分三部分，名字、类型标注、缺省值。普通 Python 调用不会自动按类型标注转换，FastAPI 在处理网络输入时会专门使用这些信息。

把终端里的「进入 show」次数和表格比较。验证失败时请读响应的 detail，找到 loc 数组里的 path 或 query 和字段名。raise 是主动抛出异常，FastAPI 能把 HTTPException 变成指定的错误响应。

## POST，正文怎样变成一个带属性的对象

停止服务器。在 tiny.py 后面追加以下内容，再运行启动命令。为方便观察，下面只验证借阅方案，不实际扣书。

```python
from pydantic import BaseModel, Field

class Order(BaseModel):
    count: int = Field(strict=True, ge=1, le=3)

@app.post("/books/{book_id}/preview")
def preview(book_id: int, order: Order):
    if book_id not in books:
        raise HTTPException(404, "没有这本书")
    if books[book_id] < order.count:
        raise HTTPException(409, "库存不足")
    return {"before": books[book_id], "after": books[book_id] - order.count}
```

Pydantic 是用于描述和验证数据结构的库。class 定义一类数据，括号里的 BaseModel 赋予它解析和检查字段的能力。Order 定义了必填字段 count。`Field(…)` 指定限制。strict=True 要求严格的整数，ge 是大于等于，le 是小于等于。这里没有提供默认本数。

`order: Order` 的左边是函数里使用的名字，右边是刚才定义的模型。FastAPI 在本例中把 JSON 正文交给 Order 解析，传入的是对象，因此用 `order.count` 读取。正文直接写 `{"count": 1}`，不用额外包一层 order。

## 用自动生成的界面自己发请求

访问 `http://127.0.0.1:8385/docs`。展开 POST 对应的行，点 Try it out，填 book_id 为 1，编辑 Request body，点 Execute。区分页面列举的可能响应和本次 Server response 里的实际结果。这个交互界面首次加载通常需要联网获取静态资源。不方便联网时，服务本身仍可以工作，用下面的本地测试代替界面。

新建 `check_preview.py`，执行 `python check_preview.py`。这个客户端直接调用导入的应用，测试本身不用保持服务器运行。

```python
from fastapi.testclient import TestClient
from tiny import app

with TestClient(app) as client:
    for data in [{}, {"count": "1"}, {"count": True}, {"count": 0},
                 {"count": 1}, {"count": 2}, {"count": 3}, {"count": 4}]:
        answer = client.post("/books/1/preview", json=data)
        print(data, answer.status_code, answer.json())
```

前四次都是 422，依次因为缺值、文字、布尔值、低于下限。接着两个 200，分别预览剩 1 本和 0 本。提交 3 合乎数量规则，业务库存不够，409。最后 4 超过上限，422。这里的 `answer.json()` 是方法，要带圆括号。Python 字典里真值写 True，发送时库会编码成 JSON 的 true。

## 从预览切换到真的写入

停掉 tiny，按配套步骤改为 `python -m uvicorn main:app --host 127.0.0.1 --port 8385`。打开 main.py 从最底下一行开始看。

1. `app = create_app()` 调用工厂，构造并返回一个应用。默认使用 books.db 文件。新练习库从 2 本开始。
2. `lifespan` 管理应用启动与停止。`@asynccontextmanager` 让这个异步函数可用作进入和离开的上下文。yield 前准备数据库引擎，保存到 app.state.engine，运行期间供处理函数取用。停止时会运行 finally 中的释放操作。
3. POST 路径现在是 `/books/1/loans`，成功返回 201。写操作把扣减和新增 Loan 放进同一个事务。使用同步数据库的这一版处理函数写成 def。async def 本身不会让耗时的同步操作自动变成异步。
4. 浏览器首页读真实库存。提交 2 之后重新打开网页，应显示 0。重启后仍使用同一数据库文件，所以不能依靠重启补满。

<details>
<summary>独立修正　GET 的 extra 传 -2 也被接受，怎样限制为非负且不影响默认值？</summary>

在 tiny.py 顶部加 `from fastapi import Query`。将参数写为 `extra: int = Query(default=0, ge=0)`。重新启动 tiny，依次试省略参数、?extra=0、?extra=-2，预期 200、200、422。查询字符串本来是文字，需要能把 "0" 解析为整数，不能简单照搬 JSON 正文里的严格整数要求。

</details>

[路径参数](https://fastapi.tiangolo.com/tutorial/path-params/)　·　[查询参数的校验](https://fastapi.tiangolo.com/tutorial/query-params-str-validations/)　·　[请求体模型](https://fastapi.tiangolo.com/tutorial/body/)　·　[字段约束](https://docs.pydantic.dev/latest/concepts/fields/)　·　[应用生命周期](https://fastapi.tiangolo.com/advanced/events/)

## 换个情况，自己判断

FastAPI 路由是 /books/{book&#95;id}。book&#95;id 标注为 int，详情开关 full 是普通布尔查询参数。请求 /books/7?full=true，函数通常得到什么？

- **A**　整数 7 和布尔值 True
- **B**　字符串 "7?full=true" 作为完整书号
- **C**　必须先在请求正文里再传一次书号

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 路径段提供书号，问号后提供查询参数。框架依据声明做相应解析和校验。

**如果你选了 B**　查询部分和路径分开，书号不会把问号后的内容一起收进来。

**如果你选了 C**　这个签名已在路径声明书号，GET 的这两个输入来自路径与查询。

</details>

---

**继续动手**　[FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](../practice/05-fastapi/README.md)　·　[独立完成一道变式](../practice/05-fastapi/README.md#try-b0504)

**原始资料**　[fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/)

[← SQLAlchemy](sqlalchemy.md)　·　[专题目录](README.md)　·　[集成测试 →](integration-testing.md)
