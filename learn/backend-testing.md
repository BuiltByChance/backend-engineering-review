# 后端测试要回答“收到拒绝后，库存还对吗”

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-flask/README.md)　·　[独立练习](../practice/04-flask/README.md#try-b0801)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)

**需要时回看**　[Flask](flask.md)

假设你写好了借阅接口。用浏览器借 1 本得到成功，够了吗？还可能有三类错误。程序允许借 0 本，明明借到了却返回「失败」，或提示超出库存却把剩余库存清空了。要验证这些情况，需要知道每一步前后**应该**发生什么。

## 先不用测试工具，在纸上列出预期

后端接收数据、检查规则、保存状态并给出答复。对这段程序，观察目标包含外面看见的结果、内部状态的变化。这里用 app.py 的约定。每一行都从 2 本开始。

| 本次输入 | 应收到 | 再读 1 号书 | 为什么 |
| --- | --- | ---: | --- |
| 数字 1 | 201 | 1 | 允许且够借 |
| 数字 2 | 201 | 0 | 恰好借完也合法 |
| 数字 3 | 409 | 2 | 数量合法，当前库存不足 |
| 数字 4 | 400 | 2 | 数量超出每次 1 到 3 的规定 |
| 文字 "1" | 400 | 2 | 这里明确要求整数 |
| 缺少 JSON 类型声明，直接发文字 | 415 | 2 | 服务器不按 JSON 处理这一类正文 |

先写表再运行，因为代码里已有的错也能稳定重现。把实际输出原样填为预期就会连错误也保留下来。

## 让计算机检查最容易漏的一行

进入 `practice/04-flask` 的副本，启用虚拟环境，执行 `python -m pip install -r requirements.txt`。旁边新建 `verify.py`，执行 `python verify.py`，不用先启动服务。

```python
from app import create_app
app = create_app(start=2)
client = app.test_client()

before = client.get("/books/1").json["stock"]
answer = client.post("/books/1/loans", json={"count": 3})
after = client.get("/books/1").json["stock"]

print(before, answer.status_code, after)
assert before == 2
assert answer.status_code == 409
assert after == before
```

client 是测试时使用的请求发送工具。它能把数据直接交给同一进程里的 Flask 应用，经过路由和处理函数。`.json` 在这个测试客户端上是解析好的结果，`["stock"]` 选取字段。发送时 `json=` 是命名参数，客户端帮忙编码并设置类型。`.status_code` 读取状态码。

输出应为 `2 409 2`。assert 叫断言，后面的条件为假时会报 AssertionError。在这里它把人的预期变成程序可检查的条件。普通模式下运行，别用 Python 的 -O 优化开关省略断言，也别用测试断言替业务程序做输入校验。

## 刻意把程序改坏一次

仅在副本 app.py 的 `if books[book_id] < data["count"]:` 下面、返回 409 的上一行，加一条同样缩进的 `books[book_id] = 0`。再运行 verify。仍收到 409，最后一条断言却会失败。这就是只看状态码会漏掉的故障。删掉加上的那一行，重跑确认恢复。

要定位失败，可先用一个只检查数字范围的**单元测试**，接着测试一组模块配合的**集成测试**，例如接口与数据库，然后选少量关键流程让真正的浏览器贯通前后端。这里验证到了 Flask 逻辑和内存状态，网络监听、数据库落盘、浏览器按钮还需要各自的证据。

<details>
<summary>独立改写　怎样确认拒绝后下一位读者还能把两本借走？</summary>

在最后追加 `ok = client.post("/books/1/loans", json={"count": 2})`，断言 `ok.status_code == 201`，再断言读到的 stock 为 0。使用同一个 client 和同一个应用。中途重新创建应用会把错误地清空的库存也重置为 2，测试便无法发现问题。

</details>

[Flask 测试客户端](https://flask.palletsprojects.com/en/stable/testing/)　·　[Python 断言语法](https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement)

## 换个情况，自己判断

库存为 1，却申请借 2 本，接口按约定返回拒绝。要进一步证明这次拒绝没有留下错误副作用，还应核对什么？

- **A**　只检查错误消息里有几个汉字
- **B**　只确认接口进程还在运行
- **C**　核对库存与借阅记录

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 状态码表达对调用者的答复，存储中的事实需要另外观察。拒绝后不能遗留半次扣减。

**如果你选了 A**　提示可以完全正确，底层仍可能已修改库存。

**如果你选了 B**　进程存活不能证明这一笔操作没有发生意外写入。

</details>

---

**继续动手**　[Flask 与 pytest 把借阅规则写成可以重复验证的 API](../practice/04-flask/README.md)　·　[独立完成一道变式](../practice/04-flask/README.md#try-b0801)

**原始资料**　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/testing.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html)

[← Flask](flask.md)　·　[专题目录](README.md)　·　[单元测试 →](unit-testing.md)
