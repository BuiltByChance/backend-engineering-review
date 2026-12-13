# Flask 从一个能打开的网址，写到能拒绝超借的接口

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-flask/README.md)　·　[独立练习](../practice/04-flask/README.md#try-b0503)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

[先猜结果，再一步步核对](walk.md#walk-flask)

**需要时回看**　[Python Web 框架](python-web.md)　·　[Python](python.md)

先做图书馆的两个动作。浏览器读 1 号书还有几本，借阅程序申请取走一本。第一次点开页面只读，不能在刷新时又借出一本。我们需要区分「读」和「改变」，把相同资源上的不同动作交给不同函数。

## 把第一个地址连到函数

把 `practice/04-flask` 复制到学习目录。在副本里新建并启用虚拟环境，命令可回看基础课「类、对象、虚拟环境」。执行 `python -m pip install -r requirements.txt`。旁边新建 `small.py`。文件不要起名 flask.py，否则导入时可能找到自己的文件。

```python
from flask import Flask

app = Flask(__name__)
books = {1: 2, 2: 0}

@app.get("/books/<int:book_id>")
def show(book_id):
    if book_id not in books:
        return {"error": "找不到这本书"}, 404
    return {"id": book_id, "stock": books[book_id]}
```

在同一目录运行下列命令。只监听自己的电脑，使用一个线程来演示先后两次修改。

```sh
python -m flask --app small:app run --host 127.0.0.1 --port 8384 --without-threads
```

`-m flask` 让当前 Python 运行 Flask 提供的命令行程序。`small:app` 的前一半是文件 small.py 对应的模块名，后一半是文件里的应用对象名。保持它运行，浏览器访问 `http://127.0.0.1:8384/books/1`。会看到 id 为 1，stock 为 2 的 JSON 数据。它是按约定格式传递的文字，浏览器可能缩进显示。

## 函数上面那行 @ 究竟何时执行

第一行导入 Flask 类。小写 app 是用它创建的一个具体对象。`__name__` 是 Python 给当前模块准备的名字，Flask 可以用它定位该应用相关的资源。books 是字典，冒号左边是书号，右边是库存。

`@app.get(…)` 是**装饰器**的写法。执行模块时，Python 创建 show 函数，把它交给上面那条规则登记。等收到匹配的 GET 请求，Flask 才调用 show。可以在 show 第一行缩进加入 `print("查书", book_id)`，保存并重启，观察启动时和访问时终端有什么不同。

| 输入路径 | Flask 处理 | 函数看见什么 | 结果 |
| --- | --- | --- | --- |
| /books/1 | int 转换器把文字 1 变成整数 | 1 在字典里 | 200，剩 2 |
| /books/2 | 同样转换 | 2 在字典里，值为 0 | 200，剩 0 |
| /books/9 | 路径形状正确 | 9 不在字典里 | 404，自定义 JSON |
| /books/abc | 无法按这条规则匹配 | 根本没调用 show | 404，默认错误页 |

`<int:book_id>` 里面的尖括号在字符串中，属于 Flask 的路径写法。冒号左边指定如何转换，右边给参数命名。`book_id not in books` 判断字典中是否缺这个键。若写成 `if not books.get(book_id)`，数字 0 也能令条件成立，2 号书就被误报为找不到。

最后一行只返回 Python 字典，Flask 会构造 JSON 响应，成功时默认状态是 200。上一个 return 用逗号把字典和 404 组成一对，后者用来指定状态。

## 加上借阅动作，先拒绝再扣减

按 Ctrl+C 停掉应用。把以下内容追加在 small.py 末尾，最左边的 @ 与上一个 @ 对齐，重新执行刚才的启动命令。

```python
@app.post("/books/<int:book_id>/loans")
def lend_one(book_id):
    if book_id not in books:
        return {"error": "没有这本书"}, 404
    if books[book_id] < 1:
        return {"error": "库存不足"}, 409
    books[book_id] -= 1
    return {"stock": books[book_id]}, 201
```

这里约定每次借一本。`< 1` 表示剩余不足一本，直接结束。这非常关键，return 下面的扣减不会运行。`-= 1` 取当前值减一，再写回原来位置。201 表示本示例认可一次新借阅，409 表示请求和当前库存冲突。小版本仅记录余量，下一步会保存每笔借阅。

地址栏直接访问会发 GET，在只有 POST 的地址看到 405 很正常。再开一个终端，在同一目录新建 `borrow.py`，执行 `python borrow.py`。

```python
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json

url = "http://127.0.0.1:8384/books/1/loans"
for attempt in range(3):
    req = Request(url, data=b"", method="POST")
    try:
        response = urlopen(req, timeout=3)
    except HTTPError as problem:
        response = problem
    with response:
        print(attempt + 1, response.status, json.load(response))
```

`range(3)` 依次给出 0、1、2。`b""` 表示空字节串，因每次固定借一本，无须额外正文。urlopen 发送请求。遇到 409 时库会抛出 HTTPError，它也可以读出服务器返回的正文，所以统一交给 json.load 解码。with 确保读完关闭响应。应得到 201 余 1、201 余 0、409 库存不足。回到浏览器重新读书号 1，余量仍为 0。若从第一笔就冲突，检查是否已经运行过脚本。

## 读懂正式练习 app.py 的三个升级

1. `create_app(start=2)` 变成一个创建应用的函数，默认起始库存 2，每调用一次创建各自的 books 和 loans。内部的两个函数仍然能访问包围它们的这些变量，这种联系叫闭包。
2. `request` 指向当前请求。先看 `request.is_json`，再从 `request.get_json(silent=True)` 获取解析结果，解析失败会得到 None。判断它是字典再取 count。`type(value) is int` 把布尔值 True 排除在整数之外。验证完成后才用提交的本数扣减。
3. `loans.append((book_id, data["count"]))` 把一对数字加到列表末尾。`jsonify(loan=len(loans), …)` 把按名字给出的字段转成 JSON 响应。列表长度暂作记录编号。停止服务后内存数据丢失，多进程也不能共享这本账。

现在停掉 small，按配套实作中的命令启动 app:create_app，执行 trial.py。这个版本要发带 count 的 JSON。旧的 borrow.py 发送空正文会收到 415，正好可以验证协议已经改变。

<details>
<summary>独立加一条规则　保留最后一本供馆内阅读，不能外借。怎样让读者看见余量仍是 1？</summary>

对固定借一本的版本，把第二个条件改为 `if books[book_id] <= 1:`，同时改提示。重启再执行 borrow.py，预期 201、409、409，随后 GET 仍为 1。可提交多本时要判断 `books[book_id] - data["count"] < 1`，否则库存 2、请求 2 仍会把最后一本借走。

</details>

[Flask 请求的处理次序](https://flask.palletsprojects.com/en/stable/lifecycle/)　·　[应用工厂](https://flask.palletsprojects.com/en/stable/patterns/appfactories/)

## 换个情况，自己判断

Flask 书表是 {1: 2, 2: 0}。GET /books/2 应显示零库存，GET /books/9 才显示没有这本书。怎样写存在性判断？

- **A**　if book&#95;id &gt; 0
- **B**　if book&#95;id not in books
- **C**　if not books.get(book&#95;id)

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** in 直接检查键。书号 2 存在，随后读取它的值才得到零。

**如果你选了 A**　是否合法的正整数与是否存在这本书并不是同一件事，2 和 9 都满足大于零。

**如果你选了 C**　0 和查不到时默认得到的 None 都会被当作假，容易把已借完误作不存在。

</details>

---

**继续动手**　[Flask 与 pytest 把借阅规则写成可以重复验证的 API](../practice/04-flask/README.md)　·　[独立完成一道变式](../practice/04-flask/README.md#try-b0503)

**原始资料**　[flask.palletsprojects.com](https://flask.palletsprojects.com/en/stable/quickstart/)

[← Python Web 框架](python-web.md)　·　[专题目录](README.md)　·　[后端测试 →](backend-testing.md)
