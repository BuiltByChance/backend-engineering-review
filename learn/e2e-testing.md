# 端到端测试从“借一本”按钮出发，为什么还要刷新一次

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-fastapi/README.md)　·　[独立练习](../practice/05-fastapi/README.md#try-b0806)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[标签、样式、DOM 和点击事件](basics/page.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[集成测试](integration-testing.md)　·　[FastAPI](fastapi.md)

有一种错误，网页点击后在本地把 2 改成 1，根本没把请求发出去。页面看上去很顺，单独测后端也没问题。刷新后又是 2。要发现这种问题，可以像真实读者一样打开页面、点击、看见变化，再重新读取。本课把浏览器到本机数据库这条完整路径当作要验证的两端。

## 先亲手走一遍，再读自动操作

在 `practice/05-fastapi` 的全新副本使用该章虚拟环境，执行 `python -m pip install -r requirements.txt`，再按实作命令启动 main:app。打开本机 8385 端口的根地址，页面初始应为「可借 2 本」。点击两次，分次等待 1 和 0 出现。刷新仍为 0，再点一次显示「库存不足」。

打开 index.html。`button.onclick` 登记点击时要运行的函数，`fetch` 发起 HTTP 请求。POST 用于提交借一本，完成后调用 load 再发 GET 读取库存。`await` 让函数等结果到了再继续执行。读取成功后通过 textContent 更新页面。只点了一次，在浏览器开发者工具的 Network 面板里可能看见两条请求，正是先写再读。

## 从配套 e2e.py 中取出浏览器部分来看

停止手动服务，运行以下命令。第一次安装浏览器需要网络和磁盘空间。已有兼容 Chrome 时也可按实作说明设置 CHROME_BIN。

```sh
python -m pip install playwright
python -m playwright install chromium
python e2e.py
```

Playwright 是让程序操作真实浏览器的工具。这里的脚本会自己创建临时数据库、启动本机服务和无界面的浏览器，成功时终端显示 `2 -> 1 -> 0 -> reload -> 409 UI OK`。每次运行独立，手工练习用过的数据库不会影响它。

下面是文件中最关键的操作，交给已经准备好网页的 page 对象执行。它们依赖前面的初始化，单独复制到空文件会缺少 page、url 和 expect。

```python
page.goto(url)
expect(page.locator("#stock")).to_have_text("可借 2 本")
for n in (1, 0):
    page.get_by_role("button", name="借一本").click()
    expect(page.locator("#stock")).to_have_text(f"可借 {n} 本")
page.reload()
expect(page.locator("#stock")).to_have_text("可借 0 本")
page.get_by_role("button").click()
expect(page.locator("output")).to_have_text("库存不足")
```

- goto 打开地址。locator 描述如何寻找元素。`#stock` 中的井号表示按 HTML 的 id 找，`output` 表示按标签名找。`get_by_role` 按页面上控件的角色和可访问名称找按钮。
- `expect(…).to_have_text(…)` 反复检查指定元素的文字是否符合预期，超过等待上限仍不对就失败。这里关心的是结果到位，写死睡两秒可能在快机器浪费时间，在慢机器偶尔失败。
- `(1, 0)` 是两次点击后的预计库存。f 字符串在两轮中分别产生「可借 1 本」和「可借 0 本」。reload 会丢掉当前页面在内存里的临时显示，再向应用读取。
- 最后检查用户看见的是库存不足。脚本输出中的 409 表达这条提示对应的分支，原版真正断言的是页面文字。若还想直接核对网络状态，可换成以下写法。

```python
with page.expect_response(
    lambda r: r.url.endswith("/books/1/loans") and r.request.method == "POST"
) as event:
    page.get_by_role("button").click()
assert event.value.status == 409
expect(page.locator("output")).to_have_text("库存不足")
```

用这段替换原文件中最后一次 click 和紧随的文字断言，保持与原来相同的外层缩进。lambda 是临时小函数，输入每个响应 r，筛选地址结尾和方法。先开始等待，再点击，就不会因为响应很快而错过。event.value 取得匹配的那一次响应。

<details>
<summary>失败以后　点完第二次一直是 1，该先查哪边？</summary>

先看第二次 POST 有没有发出、方法和正文是否正确、状态码是什么。若成功再看随后的 GET 返回 0 还是 1。GET 已为 0 而页面显示 1，重点查元素选择和渲染。GET 仍是 1，重点查提交是否完成、是否访问同一份数据库。若根本没点到，检查按钮名称、禁用状态和定位器。不要只调大超时时间。

</details>

[Playwright Python 定位器](https://playwright.dev/python/docs/locators)　·　[页面断言](https://playwright.dev/python/docs/test-assertions)　·　[等候响应](https://playwright.dev/python/docs/network#network-events)

## 换个情况，自己判断

端到端测试点完借阅按钮，屏幕库存从 2 变成 1。为什么还要重新加载页面再核对？

- **A**　刷新能代替所有底层规则和并发测试
- **B**　对照临时显示与重新读取的库存
- **C**　刷新能自动把所有未发送的请求补交成功

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 页面可能先乐观修改显示。重新从可靠数据源取得结果，能发现请求失败或没有保存等问题。

**如果你选了 A**　这一条用户路径只能覆盖这次输入和当前时序。其他边界还需要单独验证。

**如果你选了 C**　普通刷新没有这种承诺，还可能中断正在进行的操作。

</details>

---

**继续动手**　[FastAPI 和 SQLAlchemy 让库存扣减与借阅记录一起提交](../practice/05-fastapi/README.md)　·　[独立完成一道变式](../practice/05-fastapi/README.md#try-b0806)

**原始资料**　[playwright.dev · 1](https://playwright.dev/docs/writing-tests)　·　[playwright.dev · 2](https://playwright.dev/docs/best-practices)

[← 集成测试](integration-testing.md)　·　[专题目录](README.md)　·　[Go 语言 →](go.md)
