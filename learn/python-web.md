# Python Web 框架怎样把浏览器的一次访问交给你的函数

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-django/README.md)　·　[独立练习](../practice/03-django/README.md#try-b0501)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)

**需要时回看**　[Python](python.md)　·　[HTTP](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/http.md)

能运行 `print(2)`，为什么浏览器还看不到库存？终端接收 print 显示的文字。浏览器需要通过网络给指定地址发送请求，接着收到一份带有状态、说明和内容的 HTTP 响应。先用 Python 自带的工具把这条路走一遍，再判断哪些事情可以交给框架。

## 从能自己调用的函数开始

新建一个空练习目录。新建 `shelf.py`，在同一目录下用 `python shelf.py` 运行。

```python
def lookup(path):
    if path == "/books/1":
        return "200 OK", "还有 2 本"
    return "404 Not Found", "没找到"

if __name__ == "__main__":
    status, text = lookup("/books/1")
    print(status, text)
```

路径 path 是地址里表示目标的一段文字。`==` 比较两段文字是否相等。第一条 return 送回两个值，函数随即结束。最后一行 return 在 if 外面，表示没匹配时走这里。`status, text = …` 把返回值按顺序拆给两个名字。因此这里会打印 200 OK 还有 2 本。

## 加上一个真正监听地址的程序

保持 shelf.py 不变。旁边新建 `serve.py`，运行 `python serve.py`，先别关终端。浏览器打开 `http://127.0.0.1:8380/books/1`，再把最后的 1 换成 9。

```python
from wsgiref.simple_server import make_server
from shelf import lookup

def app(environ, start_response):
    status, text = lookup(environ["PATH_INFO"])
    data = text.encode("utf-8")
    start_response(status, [
        ("Content-Type", "text/plain; charset=utf-8"),
        ("Content-Length", str(len(data))),
    ])
    return [data]

with make_server("127.0.0.1", 8380, app) as server:
    server.serve_forever()
```

导入 shelf 时，之前最后那段演示不会执行，因为这次入口是 serve.py。make_server 创建本机服务器，负责接收网络连接。这里第三个参数写 app，传的是可调用的函数。若写成 `app()`，Python 会在建服务器之前就尝试调用它，此时还没有两个参数。

服务器每次处理请求，替我们准备两样东西。

| 参数 | 谁提供 | 在请求 /books/1 时做了什么 |
| --- | --- | --- |
| environ | 服务器 | 字典中 PATH_INFO 对应文字 /books/1，还能读到 REQUEST_METHOD 等信息 |
| start_response | 服务器 | 可调用的函数，应用通过它交还状态行信息和一组响应头 |

第一行取路径，得到和手动运行相同的状态与文字。encode 把文字编码为字节。一个汉字可能占多个字节，Content-Length 计算的是字节长度，所以对 data 用 len。响应头的值要求用字符串表示，于是再用 str 转换。`[(…, …), (…, …)]` 是一个包含两对名字和值的列表。最后返回一个装着字节串的列表，服务器可以逐段取出并发送。浏览器根据 Content-Type 指定的 UTF-8 还原中文。

这一组关于如何调用、传什么、返回什么的约定叫 **WSGI**。本例中的应用没有亲自处理底层网络连接，服务器也不用知道书号和库存的意义。终端若多出一行 favicon.ico，那常常是浏览器另行请求网站图标。完成后在终端按 Ctrl+C 停止。

## 自己再加一个地址，就能看到框架的价值

在 lookup 开头增加分支，比较 `path == "/books/2"`，返回 200 和「还有 0 本」。重新启动。地址多了，每个地址还要区分 GET 和 POST、检查参数、捕捉错误和生成 JSON。框架把这些常见工作整理成可重复使用的程序，让你声明哪些地址与方法对应哪个处理函数。这种对应关系叫**路由**。

- Flask 里用 `@app.get("/books/<int:book_id>")` 登记规则，由它取出书号，你负责选择库存。
- Django 用一张路径表连接视图，还能配合数据模型和页面模板。
- FastAPI 可根据参数旁的类型说明做转换和校验，还能生成可试用的接口说明页。

另一个常见接口 **ASGI** 把连接信息和收发事件分开。异步应用接收 scope、receive、send。scope 描述当前连接或请求，等待 receive 能取得后续事件，用 send 交回响应事件。这使按阶段收发以及 WebSocket 这样的长连接也能表达。浏览器仍按对应的网络协议访问。选用哪种服务器要看应用支持的接口。这里的 wsgiref 示例只供本地学习，未实现方法限制、访问控制等正式服务功能。

<details>
<summary>看结果反推原因　访问 /books/1?theme=dark 和 /books/1/ 有何不同？</summary>

前者 PATH_INFO 仍为 /books/1，问号后的部分另在 QUERY_STRING，查到 2 本。后者多了尾斜杠，字符串比较失败，得到 404。框架可能配置了尾斜杠跳转，要看对应规则。先在 app 里打印 `repr(environ["PATH_INFO"])`，直接观察服务器交给你的字符串。

</details>

[WSGI 调用约定](https://peps.python.org/pep-3333/)　·　[ASGI 消息与生命周期](https://asgi.readthedocs.io/en/latest/specs/main.html)

## 换个情况，自己判断

定义了 Python 函数 show(book&#95;id)，直接调用能给出库存。访问 /books/1 仍返回路由未找到，最缺哪层联系？

- **A**　让所有函数都改名为 index
- **B**　把函数体移到文件最后一行就一定能匹配
- **C**　把请求方法和路径规则登记到对应处理函数

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 框架需要知道哪类请求交给哪个函数，以及书号从路径的哪一段取出。

**如果你选了 A**　同名无法描述多个路径所需的映射关系。

**如果你选了 B**　定义顺序可能影响程序，但函数能被 Python 调用不代表已有 Web 路由。

</details>

---

**继续动手**　[Django 从模型和迁移生成可点击的图书目录](../practice/03-django/README.md)　·　[独立完成一道变式](../practice/03-django/README.md#try-b0501)

**原始资料**　[docs.python.org](https://docs.python.org/3/library/wsgiref.html)　·　[asgi.readthedocs.io](https://asgi.readthedocs.io/en/latest/introduction.html)

[← Perl](perl.md)　·　[专题目录](README.md)　·　[Flask →](flask.md)
