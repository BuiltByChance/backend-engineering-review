# PHP 怎样把网址里的书号换成浏览器看得见的标题

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0109)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[标签、样式、DOM 和点击事件](basics/page.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[Web 技术栈](web-stack.md)　·　[HTTP](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/http.md)　·　[HTML](https://github.com/BuiltByChance/browser-dom-practice/blob/main/learn/html.md)

输入 `/?id=1`，想看到书名和库存。输入 `/?id=2`，可能有这本书却已经借完。输入 `/?id=9`，根本找不到它。先别连数据库，让 PHP 直接使用两行数据。等会看分支和返回值，再把存储位置换成 MySQL。

PHP 是一种可以在服务器执行的编程语言。它能接收请求、计算结果、输出 HTML 或 JSON。浏览器只需要接收输出，通常无需理解 PHP 源代码。

## 第一步，先用终端跑六行

装好 PHP 8.3 或更新的 PHP 8，打开终端运行 `php -v` 确认可用。在空练习目录新建 `price.php`，保存为 UTF-8 无 BOM，执行 `php price.php`。建议用编辑器的编码选项检查文件开头没有多余字符。

```php
<?php
$price = 12;
$qty = 2;
$total = $price * $qty;
echo '合计 ' . $total . ' 元';
echo "\n";
```

`<?php` 标出 PHP 代码从这里开始。纯脚本文件结尾可以省略结束标记。`$price` 是名为 price 的变量，美元符号属于 PHP 的变量写法。单等号把右边的结果交给左边，星号做乘法。echo 输出内容。点号用于连接文字，这里先算 24，再拼成「合计 24 元」。双引号里的 `\n` 表示换行。

## 第二步，让网址决定读哪一条

在练习目录里另建 public 文件夹，里面新建 index.php。把下面内容全部放进去。先读完运行步骤，确认出现结果以后再逐行理解。

```php
<?php
declare(strict_types=1);
header('Content-Type: text/html; charset=UTF-8');

$books = [
    1 => ['title' => 'Web & 数据', 'stock' => 2],
    2 => ['title' => 'Go 入门', 'stock' => 0],
];

$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT,
                   ['options' => ['min_range' => 1]]);
if ($id === false || $id === null) {
    http_response_code(400);
    exit('请输入正整数书号');
}

$book = $books[$id] ?? null;
if ($book === null) {
    http_response_code(404);
    exit('没有这本书');
}
?>
<!doctype html>
<meta charset="utf-8">
<h1><?= htmlspecialchars($book['title'], ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></h1>
<p>可借 <?= (int) $book['stock'] ?> 本</p>
```

回到 public 的上一级运行 `php -S 127.0.0.1:8380 -t public`。大写 S 请求启动 PHP 的开发服务器，-t 选择对外提供的站点目录。只用于这个本机小实验。不要用普通静态文件服务器替你运行 PHP，前者可能把源码直接当文件发出去。

在浏览器中依次打开这些地址，查看 Network 中对应文档的状态。

| 地址 | 结果 |
| --- | --- |
| `http://127.0.0.1:8380/?id=1` | 200，Web & 数据，可借 2 本 |
| `http://127.0.0.1:8380/?id=2` | 200，Go 入门，可借 0 本 |
| `http://127.0.0.1:8380/?id=9` | 404，没有这本书 |
| `http://127.0.0.1:8380/?id=0` | 400，要求正整数 |
| `http://127.0.0.1:8380/` | 400，要求正整数 |

## 第三步，跟一次 id=2 的请求

1. declare 这行在本文件中启用严格标量类型模式。来自网址的文本仍然需要显式验证。header 指定响应是用 UTF-8 表示的 HTML。状态与响应头要在输出正文之前设置。
2. `[ … ]` 定义数组。PHP 的数组也能按键找值，`1 => …` 表示键 1 对应右侧那一项。每本书又有 title 和 stock 两个键。这里的 `=>` 在安排键值关系。
3. `filter_input` 从 GET 的查询参数读取 id，要求按整数验证，最小值 1。传入 2 得到整数 2。缺少值通常得到 null，验证不通过得到 false。`===` 同时比较类型和值，`||` 表示其中一项成立就进入分支。`exit(…)` 输出提示并结束本次处理。
4. `$books[$id] ?? null` 尝试按编号取记录，键不存在或值为 null 时使用备用值 null。书号 2 找到的是有两个字段的整条记录。里面的 stock 为 0，整条记录仍然存在。
5. `?>` 后开始输出普通 HTML。`<?= 表达式 ?>` 是把表达式结果输出到当前位置的简写。`(int)` 将值按整数表示。先在逻辑中选择数据，再在模板里输出。

## 为什么源代码显示 `&amp;`，读者却看到一个 &

查看 id=1 的文档响应。标题中的 & 在 HTML 里有特殊用途。`htmlspecialchars` 将普通文字中可能被当作标记的字符转换成合适的 HTML 实体。`ENT_QUOTES | ENT_SUBSTITUTE` 用一条竖线组合两个处理选项，分别涉及引号与无效字符。浏览器按 HTML 解析时又会显示为普通文字。你看到的是 Web & 数据。

原始数据应该保持可复用。需要返回 JSON 时直接让 JSON 编码器处理原始值。配套真实工程用 PDO 从 MySQL 取得书目，`prepare` 准备带占位符的查询，`execute([$id])` 将书号作为值交进去，`fetch` 读取一行。数据库参数和 HTML 输出位于不同环节。

<details>
<summary>自己改　让 0 本显示「暂时借完」，同时保持这本书的页面仍为 200。</summary>

保留检查整条记录是否存在的逻辑。将最后一段换成以下写法。

```php
<p><?= $book['stock'] === 0 ? '暂时借完' : '可借 ' . $book['stock'] . ' 本' ?></p>
```

本例数组保存的是整数，严格比较适用。若换成数据库返回的值，先核对字段类型，必要时转换成整数后再比较。依次验证 2、9、0 这三个书号，分别应该是借完、没有这本书、输入不符合要求。

</details>

[PHP 变量](https://www.php.net/manual/en/language.variables.basics.php)　·　[数组与键](https://www.php.net/manual/en/language.types.array.php)　·　[筛选输入](https://www.php.net/manual/en/function.filter-input.php)　·　[内置开发服务器](https://www.php.net/manual/en/features.commandline.webserver.php)

## 换个情况，自己判断

访问 /index.php?id=7，代码用 $&#95;GET&#91;"book"&#93; ?? "1" 选择书号。为什么读到了 1？

- **A**　PHP 只能接收数字 1 作为查询值
- **B**　参数名不一致，缺少 book 时用备用值
- **C**　浏览器把第一条查询参数的值统一改成了 1

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 问号后面的名字是 id。代码查找 book，不存在就由 ?? 采用右边的字符串。

**如果你选了 A**　查询可以传来其他数字形式的文本，问题在查找的键不同。

**如果你选了 C**　发来的值仍为 7。1 来自程序自己设定的备用值。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0109)

**原始资料**　[php.net · 1](https://www.php.net/manual/en/language.basic-syntax.phpmode.php)　·　[php.net · 2](https://www.php.net/manual/en/function.htmlspecialchars.php)

[← Windows](windows.md)　·　[专题目录](README.md)　·　[Apache HTTP Server →](apache-httpd.md)
