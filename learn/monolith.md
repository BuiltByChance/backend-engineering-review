# 单体架构里把代码拆成多个文件，为什么还是一个应用

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0101)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)

**需要时回看**　[Web 技术栈](web-stack.md)

图书馆起初只有查库存和借书两项功能。查库存要找到书，借书也要找到书并扣数量。把所有判断塞进一个长函数很难维护，想把两件事分开写。分开放以后，要不要给每件事各配一个服务器？

单体架构通常把核心应用功能放在**同一套可以整体启动和发布的应用**里。它仍然可以有清晰的内部模块、统一测试以及独立的数据库。本篇先用一个不依赖网页的例子观察函数之间怎么交接数据。

## 两个文件，启动一次

新建空目录。第一个文件名叫 `shelf.py`，负责书目的业务规则。

```python
def find(books, book_id):
    return books.get(book_id)

def borrow(books, book_id):
    left = find(books, book_id)
    if left is None:
        return "没有这本书"
    if left == 0:
        return "库存不足"
    books[book_id] = left - 1
    return "借阅成功"
```

第二个叫 `app.py`，负责安排这次操作及打印结果。

```python
from shelf import find, borrow

books = {1: 2, 2: 0}
print("起初", find(books, 1))
print(borrow(books, 1))
print("现在", find(books, 1))
print(borrow(books, 2))
print(borrow(books, 9))
```

在同一目录执行 `python app.py`。不需要先开个终端运行 shelf.py。第一句 from … import … 会把另一个文件提供的函数引进来。运行结果依次为起初 2、借阅成功、现在 1、库存不足、没有这本书。

## 沿着一次调用找边界

`books = {1: 2, 2: 0}` 是一个字典。冒号左边是书号，右边是库存。`find(books, 1)` 把同一个字典交给 find。get 找到键 1 返回数字 2。查不到键 9 时，默认返回 None，表示没有这个值。库存 0 与根本没有书是两种情况。

`borrow` 先调用 find。两条 if 是在真正修改之前检查条件。`left is None` 检查缺失，`left == 0` 比较数量，return 会让不符合要求的调用提前结束。到了 `books[book_id] = left - 1`，这次调用才修改共享字典。回到 app.py 后再调用 find，就能读到 1。

两个函数之间没有通过网络发送 JSON，也不需要对方先开一个端口。它们是进程内的普通函数调用。按代码职责分文件叫模块化。这里部署时仍然要让同一份应用拿到这两个文件，并运行同一个入口。

## 对照实际站点

打开配套项目 `practice/01-stack/public/index.php`。本例把接收输入、查询数据和组织页面写在一个 PHP 入口。把它们抽成三个 PHP 文件可以改善阅读。若仍然一起测试、由同一个站点装载、作为一套应用发布，就仍可以是单体。MySQL 以自己的进程运行也不妨碍这个判断。

什么时候要重新考虑？假设库存规则和书目检索由不同团队维护，发布周期完全不同，检索还需要单独扩大资源。可以先观察独立部署能否解决实际问题。将一次本地函数调用改成跨服务请求，还会多出请求超时、一方先升级、失败重试和两边数据如何对应等问题。

本例字典只是为了说明调用方式。再启动一次 app.py，数量又从 2 开始。启动多份同样程序也可能各自持有一份字典。要让不同请求读到一致的长期数据，需要配合持久化和并发控制。把应用切成许多服务不会自动解决库存一致性。

<details>
<summary>判断题　一套借阅应用运行了三份副本，入口把请求分给其中一份，是否等于有三个微服务？</summary>

看每份承担的业务与发布方式。如果三份都包含整套相同的查书和借阅功能，共用同一版本，只是为了承接更多请求而增加实例，它们仍然可以是同一个单体应用的三个副本。机器数量、源文件数量和业务服务边界需要分开判断。

</details>

[Python 模块如何导入](https://docs.python.org/3/tutorial/modules.html)

## 换个情况，自己判断

借书业务分成路由、库存、通知三个目录，却作为同一个应用一起构建和发布。目录已经分开，可以据此认定有三个独立服务吗？

- **A**　可以，只要给三个目录分别写说明文件
- **B**　不可以，部署边界仍在一起
- **C**　可以，每个目录自然对应一台服务器

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 一个单体也能把职责组织得很清楚。还要看它们能否独立运行、发布以及怎样通信。

**如果你选了 A**　文档改善理解，无法把进程内调用变为可独立部署的三个服务。

**如果你选了 C**　文件目录是组织源码的方式，系统不会据此自动创建运行实例。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0101)

**原始资料**　[Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures)

[← Web 技术栈](web-stack.md)　·　[专题目录](README.md)　·　[Linux →](linux.md)
