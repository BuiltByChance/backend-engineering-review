# 单元测试怎样把“每次能借几本”单独拿出来验证

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-flask/README.md)　·　[独立练习](../practice/04-flask/README.md#try-b0802)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)

**需要时回看**　[后端测试](backend-testing.md)　·　[Python](python.md)

收到 409 可能意味着库存不足。可现在只想知道程序是否允许申请 3 本。给定一条规则「数量必须是 1 到 3 的整数」，答案跟书号、服务器和库存没关系。将这段逻辑提成一个只根据参数返回结果的函数，就可以快速检查。这里把这个函数当作测试单元。

## 先看一个会犯错的版本

新建 `rule.py`，输入以下内容，运行 `python rule.py`。

```python
def allowed(value):
    return isinstance(value, int) and 1 <= value <= 3

assert allowed(1) is True
assert allowed(3) is True
assert allowed(0) is False
assert allowed(4) is False
assert allowed(True) is False
```

`isinstance(value, int)` 问这个值是否属于整数类型或其子类。and 要求两边都满足。左边已经为假时右边就不再求值，这叫短路。因此传入文字时不会继续做整数和文字之间的大小比较。`1 <= value <= 3` 表示 1 小于等于输入且输入小于等于 3。

`assert allowed(1) is True` 先调用函数，再检查得到的是否就是布尔值 True。is 这里检查的是对象身份，普通数字和字符串的值是否相等要用 ==。前四条应该通过，第五条出错。为什么？Python 的 bool 是 int 的子类，True 参与数值比较时相当于 1。对 JSON 请求来说，读者给的 true 和数字 1 在这条业务规则中含义不同。

将函数替换为下面版本，保留五条断言。

```python
def allowed(value):
    return type(value) is int and 1 <= value <= 3
```

type 得到值的实际类型。严格要求它是 int 后，重复运行应正常结束，没有任何错误信息。再加 `assert allowed("2") is False` 和 `assert allowed(2.0) is False`，思考为什么这两种表示都被拒绝。允许它们也可以是另一种产品规定，测试必须据此调整。

## 什么样的例子能区分正确和错误

只试 2，以下四种实现都会告诉你「能借」。用一个值跨过可能写错的边界，区别才会显现。

| 意外改动 | 哪个输入能揭露它 | 期待 |
| --- | --- | --- |
| 下界从 >= 1 写成 > 1 | 1 | 允许 |
| 下界漏掉 | 0 | 拒绝 |
| 上界从 <= 3 写成 < 3 | 3 | 允许 |
| 上界漏掉 | 4 | 拒绝 |

这叫边界值测试。除了上下界，还要考虑值的种类。None 代表没有提供有效值，True 是真假，"1" 是文字。在配套的 app.py 找到 validate_count，与刚才的 allowed 比较。把针对 allowed 的断言换成导入的 validate_count，就能检查应用真正使用的函数，避免练习版修好、实际版仍错。

<details>
<summary>练习　如果规则允许取消借阅，用 0 表示取消，最少要调整哪些例子？</summary>

把下界改成 0，断言 allowed(0) 为 True，新增 -1 应拒绝。False 在数值比较中类似 0，也要单独断言 False 被拒绝。原先 1、3、4 的预期不变。单元测试能确认新规则，取消是否恢复库存则要在包含真实借阅状态的测试里验证。

</details>

[Python 内置类型中的布尔值](https://docs.python.org/3/library/stdtypes.html#boolean-type-bool)　·　[Python 测试用例的基本结构](https://docs.python.org/3/library/unittest.html#basic-example)

## 换个情况，自己判断

要单元测试“库存为 2 时最多借 2 本”的函数，不想让网络与数据库改变结果。怎样准备输入？

- **A**　必须先用浏览器登录并手动提交表单
- **B**　用明确的库存和申请量直接调用规则函数
- **C**　先连远端共享库存，再让其他人同时修改

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 准备固定输入，分别测试刚好够、差一本与超过上限。失败能定位到规则本身。

**如果你选了 A**　那会引入许多无关步骤，无法单独判断这个函数的结果。

**如果你选了 C**　共享数据会变化，出现错误时难以确认是不是业务规则导致。

</details>

---

**继续动手**　[Flask 与 pytest 把借阅规则写成可以重复验证的 API](../practice/04-flask/README.md)　·　[独立完成一道变式](../practice/04-flask/README.md#try-b0802)

**原始资料**　[Spring 文档](https://docs.spring.io/spring-framework/reference/testing/unit.html)

[← 后端测试](backend-testing.md)　·　[专题目录](README.md)　·　[pytest →](pytest.md)
