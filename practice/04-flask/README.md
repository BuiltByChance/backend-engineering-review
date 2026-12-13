# 04　Flask 与 pytest 把借阅规则写成可以重复验证的 API

[← 上一章](../03-django/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-fastapi/README.md)

**验收目标**　编写 GET 与 POST 视图，隔离每条测试的库存，验证失败请求不会意外扣减。

**实测**　Flask 3.1、pytest 9。八项测试，另用真实 HTTP 请求验证借完后冲突

<details>
<summary>本章文件 · 4 份</summary>

- [app.py](app.py)
- [requirements.txt](requirements.txt)
- [test_app.py](test_app.py)
- [trial.py](trial.py)

</details>

<a id="learn-b0503"></a>

**先读懂这一步**　[Flask](../../learn/flask.md)

<details>
<summary>先修回顾与原始资料 · Flask</summary>

**Flask**　轻量 WSGI 框架。用装饰器把 URL 规则绑定给 Python 视图函数，再由框架把函数返回值变成 HTTP 响应。数据库访问方式可自行选择。

[flask.palletsprojects.com](https://flask.palletsprojects.com/en/stable/quickstart/)　·　[独立练习](#try-b0503)

</details>

进入本目录并启用独立虚拟环境，依次执行以下命令。

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m flask --app app:create_app run --host 127.0.0.1 --port 8384 --without-threads
```

另开一个终端在同一目录执行 `python trial.py`。第一次请求借 2 本，应为 201，剩余 0。第二次请求借 1 本，返回 409。打开 `http://127.0.0.1:8384/books/1` 再读一次。若重复试验，两次都会冲突，重启进程可重置本章样本。

**[app.py](app.py)**

```python
from flask import Flask, jsonify, request

def validate_count(value):
    return type(value) is int and 1 <= value <= 3

def create_app(start=2):
    app = Flask(__name__)
    books = {1: start, 2: 0}
    loans = []

    @app.get("/books/<int:book_id>")
    def show(book_id):
        if book_id not in books:
            return jsonify(error="not found"), 404
        return jsonify(id=book_id, stock=books[book_id])

    @app.post("/books/<int:book_id>/loans")
    def lend(book_id):
        if book_id not in books:
            return jsonify(error="not found"), 404
        if not request.is_json:
            return jsonify(error="send JSON"), 415
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not validate_count(data.get("count")):
            return jsonify(error="count must be 1..3"), 400
        if books[book_id] < data["count"]:
            return jsonify(error="not enough copies"), 409
        books[book_id] -= data["count"]
        loans.append((book_id, data["count"]))
        return jsonify(loan=len(loans), id=book_id, stock=books[book_id]), 201

    return app
```

## 先处理边界，再修改状态

工厂 create_app 在调用时创建应用和库存，便于分别给每个测试创建全新环境。路由装饰器把 HTTP 方法与 URL 绑定到视图。路径转换器已经把书号转换为整数，正文仍要单独验证。

1. 书号不存在返回 404。查到零库存的书仍可 GET。
2. Content-Type 不支持时返回 415，结构不符或本数非法返回 400。Python 的 bool 是 int 的子类，所以这里有意使用严格的类型判断，避免 true 变成 1 本。
3. 数量超过现有库存返回 409。只有前面的判断都通过才修改，再返回新库存。这里 201 表示已创建借阅记录，返回中的 loan 是本次运行内的临时编号。

**[trial.py](trial.py)**

```python
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json
for count in [2, 1]:
    request = Request("http://127.0.0.1:8384/books/1/loans",
                      json.dumps({"count": count}).encode(),
                      {"Content-Type": "application/json"})
    try:
        result = urlopen(request, timeout=4)
    except HTTPError as error:
        result = error
    print(result.status, json.load(result))
```

内存字典在重启时丢失，不同进程也各有副本。这段先读再减的逻辑仅用于串行演示。下一章会用数据库的条件更新保护同一库存。

## 用 pytest 分清单元和接口测试

<a id="learn-b0801"></a><a id="learn-b0802"></a><a id="learn-b0804"></a>

**先读懂这一步**　[后端测试](../../learn/backend-testing.md)　·　[单元测试](../../learn/unit-testing.md)　·　[pytest](../../learn/pytest.md)

<details>
<summary>先修回顾与原始资料 · 后端测试 / 单元测试 / pytest</summary>

**后端测试（Backend Testing）**　按风险和依赖范围组织验证。业务规则可在进程内快速检查，持久化与事务需要验证真实协作，关键用户流程还要确认对外可观察的结果。

[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/testing.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html)　·　[独立练习](#try-b0801)

**单元测试（Unit Testing）**　隔离一个函数或对象，在可控输入下检查输出和必要的副作用。用测试替身代替外部依赖，使失败能指向具体业务规则。

[Spring 文档](https://docs.spring.io/spring-framework/reference/testing/unit.html)　·　[独立练习](#try-b0802)

**pytest（PyTest，Python）**　测试函数可按参数名请求 fixture，由 pytest 准备数据或资源。使用 `yield` 的 fixture 可把清理逻辑安排在测试结束后执行。

[docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)　·　[独立练习](#try-b0804)

</details>

**[test_app.py](test_app.py)**

```python
import pytest
from app import create_app, validate_count

@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()

@pytest.mark.parametrize("value,allowed", [
    (0, False), (True, False), ("1", False),
    (1, True), (3, True), (4, False)
])
def test_range(value, allowed):
    assert validate_count(value) is allowed

def test_loan(client):
    assert client.get("/books/1").json["stock"] == 2
    assert client.post("/books/1/loans", json={"count": 2}).status_code == 201
    assert client.post("/books/1/loans", json={"count": 1}).status_code == 409
    assert client.get("/books/1").json["stock"] == 0

def test_invalid(client):
    path = "/books/1/loans"
    assert client.post(path, data="1").status_code == 415
    assert client.post(path, json={"count": True}).status_code == 400
    assert client.post(path, json=[]).status_code == 400
    assert client.get("/books/99").status_code == 404
    assert client.get("/books/1").json["stock"] == 2
```

运行 `python -m pytest -v` 看具体用例，`python -m pytest -q -k range` 只看参数化的规则测试。test_range 没有网络、时钟与数据源，失败集中在单个函数。fixture 默认按测试函数构造，每个 client 绑定不同应用。test_loan 经过 Flask 路由、请求体解析、状态修改与响应序列化，却没有开真实端口。trial.py 另外验证一次进程与 HTTP 边界。分别看到这三层才能准确描述测试覆盖。

## 改写题

增加「每次最多 2 本」规则，不允许先扣后报错。请先写失败测试，再修实现。怎样证明拒绝请求确实没有副作用？

<details>
<summary>参考验收</summary>

把参数化输入 3 的预期改为 False，并在初始库存大于 3 的应用中测试，以排除库存不足造成的假通过。向借阅接口发 count 3，断言 400，随后 GET 确认库存等于修改前的值。修改 validate_count 上限和错误文案，重新跑全套。补充精确上限 2、缺字段、null 与非 JSON 的场景。

</details>

[应用工厂](https://flask.palletsprojects.com/en/stable/patterns/appfactories/) · [Flask 测试客户端](https://flask.palletsprojects.com/en/stable/testing/) · [pytest 参数化](https://docs.pytest.org/en/stable/how-to/parametrize.html) · [fixture](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0503"></a>

### Flask

对 Flask 借阅入口分别发送非 JSON、布尔数量、超库存和合法数量。

<details>
<summary>核对做法与结果</summary>

按处理顺序核对 415、400、409、201。每次失败后读取库存应不变。通过 create_app 建干净实例，避免前一轮成功借阅污染后续测试。

[回看讲解](#learn-b0503)

</details>

<a id="try-b0801"></a>

### 后端测试（Backend Testing）

为借阅规则写一张测试表，同时覆盖业务返回、状态变更与恢复。

<details>
<summary>核对做法与结果</summary>

至少有合法扣减、非法数据、书号不存在、库存不足四行。每行写请求前库存、返回码与请求后库存。模拟异常时加入事务回滚或不产生借阅记录的证明。

[回看讲解](#learn-b0801)

</details>

<a id="try-b0802"></a>

### 单元测试（Unit Testing）

不启动 Flask，单独检验 validate_count 对 True、1、3、4 和字符串 2 的处理。

<details>
<summary>核对做法与结果</summary>

预期依次为假、真、真、假、假。Python 布尔值是整数的子类，此处用精确类型检查排除它。该测试只证明数值规则，路由和 JSON 解析需要额外验证。

[回看讲解](#learn-b0802)

</details>

<a id="try-b0804"></a>

### pytest（PyTest，Python）

把五组数量边界写成 pytest 参数化用例，让库存测试各自有干净应用。

<details>
<summary>核对做法与结果</summary>

用 mark.parametrize 给出输入与预期，fixture 每次创建新应用与测试客户端。用 -k 筛选一轮再全量运行。交换用例顺序后结果不变，失败时能定位具体参数。

[回看讲解](#learn-b0804)

</details>

---

[← 上一章](../03-django/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-fastapi/README.md)
