# Web 技术栈里的每一层在一次查书时做了什么

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0102)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[保存、修改和重新打开第一个网页](basics/files.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)

**需要时回看**　[HTTP](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/http.md)

在地址栏输入一个网址，页面写着「可借 2 本」。这句话是从哪儿来的？可能是网页里本来就写好了，也可能是收到请求后才查出来的。只看最后的屏幕，分不清两者。要理解技术栈，先追踪一份内容从谁手里交到了谁手里。

技术栈指为了完成一项应用而配合使用的一组技术。像「运行在哪个系统上」「谁接收网络连接」「谁判断书号」「书目长期放在哪」「读者看到什么」都是要回答的问题。有些小程序让同一个工具承担几项工作，有些系统为一项工作准备了多个服务。

## 先只用文件就让浏览器拿到一本书

新建空目录，里面仅放一份名为 book.json 的文件，写下这一行。

```json
{"id": 1, "title": "Web", "stock": 2}
```

双引号里是字段名，冒号后面是对应的值。id 是书号，title 是书名，stock 是库存。1 与 2 是数字。JSON 是适合在程序间传输数据的文字格式。

在该目录打开终端，用 Python 3 执行下面这行。

```sh
python -m http.server 8388 --bind 127.0.0.1
```

在浏览器访问 `http://127.0.0.1:8388/book.json`。看到的可能是一行文字，也可能是浏览器帮你排好的字段。看第一个终端的记录，应该有 GET /book.json 和 200。把 stock 改成 0，保存后停用浏览器缓存再刷新。没有写一条数据库查询，也能看到结果变化。这次是自己编辑了磁盘上的文件。

## 现在请浏览器把数据说成一句人能读的话

在同一个目录新增 index.html，保持刚才的程序运行。打开 `http://127.0.0.1:8388/`。

```html
<!doctype html>
<meta charset="utf-8">
<p id="result">正在查书</p>
<script type="module">
  const result = document.querySelector('#result');
  const response = await fetch('./book.json');
  if (response.ok) {
    const book = await response.json();
    result.textContent = book.title + '，可借 ' + book.stock + ' 本';
  } else {
    result.textContent = '没有取得书目';
  }
</script>
```

`p` 是放提示的段落。`document.querySelector('#result')` 按 id 找它。`fetch` 向当前地址同一层的 book.json 发请求，await 表示等到相应的异步操作完成再继续。`response.ok` 在成功范围内为真。`response.json()` 把 JSON 文本读成 JavaScript 对象。点号取出 title、stock，文字和数字用加号连起来，写回段落。

现在刷新首页，在浏览器 Network 里找到两项。先拿 HTML，里面的脚本执行后才来拿 JSON。浏览器里得到「Web，可借 0 本」。0 本表示有这本书，只是暂时借不到。将请求路径临时改为 `./missing.json` 再试，拿到 404 后走另一条分支。恢复文件，按 Ctrl+C 停止这次静态服务。

## 继续追踪配套的真实查询站

配套工程用 Apache、PHP 和 MySQL。读者打开 `/?id=1` 时，这一轮改由服务端把查询结果拼成 HTML。

| 角色 | 本例中的工具 | 在请求中做什么 |
| --- | --- | --- |
| 操作系统 | Linux 或 Windows | 启动程序、管理文件、内存与网络入口 |
| Web 服务器 | Apache HTTP Server | 接收 HTTP 请求，按配置找到站点和入口 |
| 应用代码 | PHP | 判断 id 是否合法，发出查询，再根据结果决定回应 |
| 数据库 | MySQL | 按编号查书目表，交回书名和库存 |
| 客户端 | 浏览器 | 接收 HTML，生成可以阅读的画面 |

逐段检查会比反复改所有配置更快。连接不上，先看入口是否有人监听。固定 HTML 能打开而 PHP 没运行，先看处理 PHP 的配置。id=0 得到 400，说明应用在拒绝不合条件的输入。查到的库存值一直为零，再核对具体读的是哪一行。

<details>
<summary>迁移题　从 Windows 搬到 Linux，哪些东西比较可能保留，哪些要重新核对？</summary>

书号的约定、SQL 查询的含义、HTTP 响应内容可以保持相同。安装包、路径、大小写、进程账户、服务管理方式和数据库连接位置要重新核对。先让两个环境用相同的 1、2、9、0 四个输入返回相同结果，再讨论迁移是否完成。

</details>

[服务端编程入门](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/First_steps/Introduction)　·　[本机文件服务](https://docs.python.org/3/library/http.server.html)

## 换个情况，自己判断

浏览器收到了应用返回的正常书名，但显示的数量和数据库原始记录不一样。想找到数字在哪一步变了，应收集哪组证据？

- **A**　同一书号的数据库行、响应和页面
- **B**　三本不同书各查一次，分别记录各自价格
- **C**　只记页面的背景色和浏览器名称

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 把同一条数据经过各层时的值排在一起，就能找出首次出现差异的地方。

**如果你选了 B**　书号和字段都变了，差异可能只是输入不同，不能定位跨层转换。

**如果你选了 C**　这些信息无法回答服务端究竟交出了哪个数量。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0102)

**原始资料**　[AWS](https://aws.amazon.com/what-is/lamp-stack/)

[专题目录](README.md)　·　[单体架构 →](monolith.md)
