# pytest 怎样找到测试、解释失败，并给每一条用例准备新库存

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-flask/README.md)　·　[独立练习](../practice/04-flask/README.md#try-b0804)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)

**需要时回看**　[单元测试](unit-testing.md)　·　[Flask](flask.md)

假设刚写了五条 assert，第三条失败，普通脚本会停在那里。希望其余例子也能运行，并能看出哪个输入坏了。pytest 是一个寻找、运行和报告测试结果的 Python 工具。可以从最小的一个函数用起。

## 亲眼看一次失败信息

在 `practice/04-flask` 的练习副本启用虚拟环境，运行 `python -m pip install -r requirements.txt`。新建 `test_first.py`。

```python
from app import validate_count

def test_upper_limit():
    assert validate_count(3) is False
```

执行 `python -m pytest -q test_first.py`。`-m` 让当前 Python 启动安装在同一环境的 pytest，`-q` 减少额外信息，最后指定本次只运行这个文件。默认规则会在 test_ 开头等匹配的文件里，收集名字以 test 开头的函数。这里不用自己写 `test_upper_limit()`。

会看到 1 failed、失败位置，以及类似 `assert True is False` 的内容。先核对约定，1 到 3 包含 3，所以错的是刚写的期望。把 False 改成 True，再运行看到 1 passed。若结果是 no tests ran，首先核对文件名、函数名、当前目录和命令中的筛选条件。

## 同一条断言怎样跑多次

把 test_first.py 的全部内容换成下面这一版。

```python
import pytest
from app import validate_count

@pytest.mark.parametrize("value,expected", [
    (0, False),
    (1, True),
    (3, True),
    (4, False),
    ("1", False),
])
def test_limit(value, expected):
    assert validate_count(value) is expected
```

第一行取得 pytest 模块。@ 这一组装饰器给函数登记了参数组合。字符串里的 value、expected 对应下面函数的两个形参名，方括号里有五组实参。第一轮相当于 `test_limit(0, False)`，第二轮是 `test_limit(1, True)`。每一轮独立报告结果。这种让同一套步骤在不同数据上运行的写法叫**参数化**。执行 `python -m pytest -v test_first.py`，应该看到五行测试结果。把第三对的 True 临时改成 False，确认仍有四次通过，再还原。

## fixture 怎样让两次借阅互不干扰

在文件后面追加下面这些行。fixture 可以理解成测试开头需要准备的材料。这里准备一个能发请求的客户端，背后绑定了一份新应用。

```python
from app import create_app

@pytest.fixture
def shelf():
    return create_app(start=2).test_client()

def test_take_all(shelf):
    result = shelf.post("/books/1/loans", json={"count": 2})
    assert result.status_code == 201
    assert shelf.get("/books/1").json["stock"] == 0

def test_fresh(shelf):
    assert shelf.get("/books/1").json["stock"] == 2
```

`@pytest.fixture` 登记提供者。pytest 看见测试需要名为 shelf 的参数，找到同名提供者，调用它，把返回的客户端交给测试函数。所以在函数体内用 `shelf.get`，无须自己调用 `shelf()`。默认每个测试分别准备，test_take_all 借光不会让 test_fresh 从 0 本开始。在同一个测试里连续读写，则使用同一份状态。

运行 `python -m pytest -q test_first.py`，现在应为 7 passed。只运行 `python -m pytest -q test_first.py -k fresh`，-k 按名字表达式筛选，应为 1 passed，另 6 条未选。配套的 `test_app.py` 是另一份独立的 8 条，若不指定文件，临时增加的 7 条也可能一起被收集。通过数量变了先核对范围。

<details>
<summary>独立设计　要证明提交 3 本违反新规定“最多 2 本”，为何准备 2 本库存不够好？</summary>

现有规则下借 3 也会因库存不足被拒绝。只断言请求不成功会让旧代码通过。给专用 fixture 用 `create_app(start=5)`，要求提交 3 后得到 400 且余量仍为 5。先运行看到旧代码给 201，再改校验和错误提示。也要改参数表中 3 的期望，补上恰好 2 本通过的例子。

</details>

[第一次运行 pytest](https://docs.pytest.org/en/stable/getting-started.html)　·　[参数化](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## 换个情况，自己判断

两条 pytest 测试单独运行都通过，合起来第二条看到第一条扣过的库存。怎样避免顺序影响？

- **A**　每个用例都用独立的初始库存
- **B**　让整个测试会话共用一份可变字典并且不重置
- **C**　让两条测试永远按同一顺序运行

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 每次准备一份新的可变数据，两个用例可以按任意次序执行。

**如果你选了 B**　共用对象正是当前污染来源，仍然会把修改带到下一条用例。

**如果你选了 C**　固定顺序只是掩盖共享状态，没恢复第二条假设的初始库存。

</details>

---

**继续动手**　[Flask 与 pytest 把借阅规则写成可以重复验证的 API](../practice/04-flask/README.md)　·　[独立完成一道变式](../practice/04-flask/README.md#try-b0804)

**原始资料**　[docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

[← 单元测试](unit-testing.md)　·　[专题目录](README.md)　·　[Django →](django.md)
