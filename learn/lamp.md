# LAMP 怎样把 Linux、Apache、MySQL 和 PHP 接成一个查书站

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0103)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[表、行、键、查询和聚合](basics/sql.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[Linux](linux.md)　·　[PHP](php.md)　·　[Apache HTTP Server](apache-httpd.md)　·　[MySQL](mysql.md)

在 Ubuntu 练习环境里，访问 `http://127.0.0.1:8381/?id=1`，希望看到「Web & 数据，可借 2 本」。把这句要求放到 LAMP 四个字母旁边，可以看清每个角色交给下一个角色的是什么。

| 字母 | 本次选择 | 它交给下一步什么 |
| --- | --- | --- |
| L | Linux | 文件、进程和网络环境，另外三个程序运行在上面 |
| A | Apache HTTP Server | 接收请求，选择对应站点与 PHP 入口 |
| M | MySQL | 按参数从 books 表取回一行或空结果 |
| P | PHP | 读取书号，请求数据库，决定回什么状态和 HTML |

字母顺序并不是调用顺序。实际请求先到 Apache，再由 PHP 调 MySQL，拿到结果后 PHP 产生 HTML，最后通过 Web 服务器返回。其他资料也会把 P 用于 Perl、Python 等语言，本章跟随配套项目使用 PHP。

## 先把依赖分成可以单独验收的三段

在一台独立的本机练习环境中使用 `practice/01-stack` 副本。这套练习需要兼容的 Apache 2.4、PHP 8.3 及以上版本的 PHP 8、pdo_mysql 和具备配套语法的 MySQL 8。以 Ubuntu 为例，常见软件包包括 apache2、php-cli、php-mysql、libapache2-mod-php 和 mysql-server。不同发行版包名和默认 PHP 处理模式会有差别。先查清自己的安装方式和当前版本。

```sh
apache2ctl -v
php -v
php -m | grep pdo_mysql
mysql --version
```

-v 或 --version 请求显示版本。`php -m` 列出当前命令行 PHP 的模块，竖线把输出送给 grep，只留下含 pdo_mysql 的行。PDO 是 PHP 访问数据库的一套统一接口，pdo_mysql 是其中连接 MySQL 的驱动。看到客户端版本并不能保证数据库服务已经启动。下面三次验证每次只多接一个环节。

## 第一段，只问 MySQL

先查看 schema.sql。它会新建一个练习库 books_lab_08，建立 books 表，写入两行，建立专用的只读账户。仅在全新练习实例中用拥有相应权限的初始化账户处理一次。不要在已有业务库执行。先从包含这份文件的目录启动 MySQL 客户端，再在 `mysql>` 提示符里运行 `SOURCE schema.sql;`。若已经做过配套初始化就不需要重复。

保存本次生成的练习账号口令，不要放进代码。退出初始化连接，改用下面的只读账户连接。

```sh
mysql -h localhost -u books_lab_reader -p books_lab_08
```

输入刚得到的口令。进入客户端运行以下查询。

```sql
SELECT id, title, stock FROM books WHERE id = 1;
SELECT id, title, stock FROM books WHERE id = 2;
SELECT id, title, stock FROM books WHERE id = 9;
```

结果依次是 Web & 数据和 2，Go 入门和 0，没有行。到这里数据库、表、只读权限和基本查询路径有了证据。用 `exit` 退出客户端回到 Bash。

## 第二段，让 PHP 自己回答

在同一个练习目录、同一个 Bash 终端准备以下设置。这里 MySQL 在本机，按客户端可连接的默认套接字方式示范。若练习实例使用其他位置，要让连接信息和实例匹配。

```bash
export BOOKS_DSN='mysql:host=localhost;dbname=books_lab_08;charset=utf8mb4'
export BOOKS_PUBLIC="$(pwd)/public"
read -r -s -p 'Local database password: ' BOOKS_PASSWORD
echo
export BOOKS_PASSWORD
php -S 127.0.0.1:8380 -t public
```

export 让之后启动的子进程也能得到这些环境变量。DSN 是如何找到数据库的连接说明，里面给出驱动、主机、数据库和字符集。`$(pwd)` 执行 pwd，取当前目录文字。后面加 /public 得到站点根目录的绝对路径。read 的 -s 在终端不回显输入，-r 让反斜线保持原意，-p 给出提示。这里输入的是刚才的只读口令。

最后一行启动 PHP 自带的本机开发服务器。先访问 `http://127.0.0.1:8380/?id=1`，再试 2、9、0。这样做时还没经过 Apache。若提示无法连接库，先查 pdo_mysql、DSN、口令与日志。若页面能工作，说明 PHP 这一层在当前命令行环境中可以通过。Ctrl+C 停止这份服务。

## 第三段，接到 Apache

配套 books.conf 让实验虚拟主机监听本机 8381，站点根指向 BOOKS_PUBLIC，目录入口是 index.php。按配套实作在自己的练习实例中准备 PHP 模块和相关环境，使用 Include 载入该配置。先以 `apache2ctl configtest`、`apache2ctl -S` 核对语法和站点，再通过该实例的启动方式加载配置。

现在请求端口改成 8381，书号保持不动。若 8380 正常而 8381 出问题，新增的因素是 Apache 指向的实际目录、它使用的 PHP 处理环境、可读取的配置和文件权限。系统管理器启动的服务未必继承你自己终端中的环境。不要在网页里打印完整环境变量来排错。

<details>
<summary>排查　两个端口请求 id=0 都得到 400，而只有 8381 请求 id=1 得到 503，能推断到哪一步？</summary>

400 的输入校验发生在连接数据库之前。它说明请求已进入能执行校验的程序，还没有证明数据库可用。8380 能查询同一书号，优先核对 8381 对应进程能否取得连接设置、其 PHP 环境是否装了相同驱动、它能否访问数据库套接字。再查日志中的错误类别。不要因两个端口都能返回 400 就提前排除数据库连接环节。

</details>

[Ubuntu 的 Apache 设置](https://documentation.ubuntu.com/server/how-to/web-services/install-apache2/)　·　[PDO MySQL 连接说明](https://www.php.net/manual/en/ref.pdo-mysql.connection.php)　·　[Apache 进程环境](https://httpd.apache.org/docs/2.4/mod/mod_env.html)

## 换个情况，自己判断

LAMP 里的 Linux 和 Apache 都正常，静态首页能读，简单 PHP 页面也会输出时间。只有数据库查书页报连接错误，应把检查重点放哪里？

- **A**　浏览器端的样式与字符编码
- **B**　PHP 到数据库的连接
- **C**　Apache 的首页文件选择顺序

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 已证实静态文件和简单脚本能运行。失败位置在 PHP 尝试和数据库建立联系的阶段。

**如果你选了 A**　显示样式无法建立数据库连接，也不解释服务端的连接错误。

**如果你选了 C**　静态首页与 PHP 入口均已能运行。默认首页次序无法解释查书页的连接错误。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0103)

**原始资料**　[AWS](https://aws.amazon.com/what-is/lamp-stack/)　·　[AWS 文档](https://docs.aws.amazon.com/linux/al2/ug/ec2-lamp-amazon-linux-2.html)

[← MySQL](mysql.md)　·　[专题目录](README.md)　·　[WAMP →](wamp.md)
