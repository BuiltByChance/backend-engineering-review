# 01　从浏览器请求到 MySQL，搭好第一套查询站

[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-cli/README.md)

**验收目标**　把 Web 根目录、PHP 处理器、数据库连接和读权限逐层接通，凭返回码定位故障。

**部分实测**　Linux 环境实际联通 Apache 2.4、PHP 8.3 和 MySQL 8。Windows 使用 PHP 8.4 和 MySQL 8.4 验证同一入口，Apache 模块配置为操作指引

<details>
<summary>本章文件 · 3 份</summary>

- [books.conf](books.conf)
- [public/index.php](public/index.php)
- [schema.sql](schema.sql)

</details>

<a id="learn-b0101"></a><a id="learn-b0102"></a><a id="learn-b0103"></a><a id="learn-b0104"></a>

**先读懂这一步**　[单体架构](../../learn/monolith.md)　·　[Web 技术栈](../../learn/web-stack.md)　·　[LAMP](../../learn/lamp.md)　·　[WAMP](../../learn/wamp.md)

<details>
<summary>先修回顾与原始资料 · 单体架构 / Web 技术栈 / LAMP / WAMP</summary>

**单体架构（Monolithic Architecture）**　把多个业务模块放在同一个应用中，作为一个整体构建和发布。模块之间可以通过进程内函数调用协作，代码仍然可以分层。

[Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures)　·　[独立练习](#try-b0101)

**Web 技术栈（Technology Stack）**　技术栈指实现和运行一套应用所组合的技术。可以沿请求依次标出操作系统、Web 服务器、应用语言或运行环境、数据存储的职责。

[AWS](https://aws.amazon.com/what-is/lamp-stack/)　·　[独立练习](#try-b0102)

**LAMP**　经典组合由 Linux、Apache、MySQL 和 PHP 构成。Apache 接入 HTTP，PHP 执行业务逻辑，MySQL 保存结构化数据，Linux 提供运行环境。

[AWS](https://aws.amazon.com/what-is/lamp-stack/)　·　[AWS 文档](https://docs.aws.amazon.com/linux/al2/ug/ec2-lamp-amazon-linux-2.html)　·　[独立练习](#try-b0103)

**WAMP**　把 Windows 用作主机操作系统，搭配 Apache、MySQL 和 PHP。Wampserver 是把这些组件及其管理工具集成在一起的一种发行包。

[wampserver.aviatechno.net](https://wampserver.aviatechno.net/)　·　[独立练习](#try-b0104)

</details>

用户请求 `/?id=1`，Web 服务器把请求交给 PHP。PHP 校验书号、用数据库连接查询一行、把结果转成 HTML。查询、业务规则和页面随同一应用发布，属于单体。数据库即使是单独的进程也不会自动让业务变成微服务。Linux 与 Windows 两条路线可复用同一份 SQL 和入口，操作系统、路径及服务管理不同。

在**全新的本机练习环境**进行。不要在已有业务库执行初始化。需要 MySQL 8.0.18 或更新版、PHP 8.3 以上（pdo_mysql）、Apache 2.4（第二轮接入）。先跑 PHP 内置服务器排除 Web 配置干扰。所有命令以本章目录为起点。

## 先独立验证数据

<a id="learn-b0108"></a>

**先读懂这一步**　[MySQL](../../learn/mysql.md)

<details>
<summary>先修回顾与原始资料 · MySQL</summary>

**MySQL**　关系数据库通过 SQL 操作表。使用 InnoDB 时，可把多条数据修改放进同一个显式事务，再选择整体提交或回滚。

[docs.oracle.com](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/commit.html)　·　[独立练习](#try-b0108)

</details>

**[schema.sql](schema.sql)**

```sql
CREATE DATABASE books_lab_08 CHARACTER SET utf8mb4;
USE books_lab_08;
CREATE TABLE books (
  id INT PRIMARY KEY,
  title VARCHAR(120) NOT NULL,
  stock INT NOT NULL CHECK (stock >= 0)
);
INSERT INTO books VALUES (1, 'Web & 数据', 2), (2, 'Go 入门', 0);
CREATE USER 'books_lab_reader'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT ON books_lab_08.books TO 'books_lab_reader'@'localhost';
SELECT id, title, stock FROM books ORDER BY id;
```

以能建库和建练习用户的管理员通过 MySQL 客户端登录，在客户端运行 `SOURCE schema.sql;`。输出会显示一次临时练习用户的随机口令，妥善保管，仅在本机输入。初始化有意不覆盖已存在的同名库或用户。这个只读账号只能查 books。用另一个终端执行以下命令，按提示输入它的口令。

```sh
mysql -h localhost -u books_lab_reader -p books_lab_08
```

进入后先运行 `SELECT title,stock FROM books WHERE id=1;`。应有《Web & 数据》与数字 2。再查 id=9，结果为空。若无法连库，先核对服务、套接字或端口、账号允许的来源和授权，再看应用。MySQL 的 localhost 在 Unix 客户端上常走本地套接字，非默认端口时注意明确主机或 socket。使用独立练习用户处理浏览器请求，管理员账号只负责一次性设置。

## Linux 与 Windows 分别准备入口

<a id="learn-b0105"></a><a id="learn-b0106"></a>

**先读懂这一步**　[Linux](../../learn/linux.md)　·　[Windows](../../learn/windows.md)

<details>
<summary>先修回顾与原始资料 · Linux / Windows</summary>

**Linux**　Linux 内核管理进程、内存和设备。服务器发行版在此基础上提供用户空间工具，应用和数据库进程共同使用主机资源。

[docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html)　·　[独立练习](#try-b0105)

**Windows**　Windows 可以通过服务控制管理器管理后台程序。服务可配置为随系统启动，并在指定账户下运行，无须保持交互式桌面会话。

[Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/services/services)　·　[httpd.apache.org](https://httpd.apache.org/docs/2.4/platform/windows.html)　·　[独立练习](#try-b0106)

</details>

**Linux**　Ubuntu 可选 `apache2`、`libapache2-mod-php`、`php-cli`、`php-mysql`、`mysql-server`。在隔离的练习环境安装它们，确认监听范围仅本机。`systemctl status mysql apache2` 看服务状态，`ss -ltn` 看端口。没有 systemd 的容器使用前台进程和日志。执行 `php -m | grep pdo_mysql`。在 Bash 中运行以下命令。

```bash
export BOOKS_DSN='mysql:host=localhost;dbname=books_lab_08;charset=utf8mb4'
export BOOKS_PUBLIC="$(pwd)/public"
read -r -s -p 'Local database password: ' BOOKS_PASSWORD
echo
export BOOKS_PASSWORD
php -S 127.0.0.1:8380 -t public
```

**Windows**　用本机独立练习栈，`Get-Service -Name '*mysql*','*apache*'` 看注册的服务，未注册的前台进程用 `Get-NetTCPConnection -State Listen` 核对。`php --ini` 看 CLI 实际载入的配置文件，`php -m` 要包含 pdo_mysql。若缺失，检查 extension_dir、php.ini 中的 `extension=pdo_mysql` 和 PHP 架构。PowerShell 7 中运行以下命令。

```powershell
$env:BOOKS_DSN='mysql:host=localhost;port=3306;dbname=books_lab_08;charset=utf8mb4'
$env:BOOKS_PUBLIC=(Resolve-Path -LiteralPath ./public).Path.Replace('\','/')
$env:BOOKS_PASSWORD=Read-Host -MaskInput 'Local database password'
php -S 127.0.0.1:8380 -t public
```

命令把设置交给当前会话中的子进程。练习结束后关闭这个终端，不要把真实口令写进脚本、版本库、截图或公开页面。内置服务器只用于本机开发。端口已占用时改用另一个空闲端口，保留原有服务。

## 入口文件逐段阅读

<a id="learn-b0109"></a>

**先读懂这一步**　[PHP](../../learn/php.md)

<details>
<summary>先修回顾与原始资料 · PHP</summary>

**PHP**　PHP 可在服务器端执行嵌入模板的代码，将表达式结果与模板文本组合成响应。配置正确时，浏览器收到的是输出内容。

[php.net · 1](https://www.php.net/manual/en/language.basic-syntax.phpmode.php)　·　[php.net · 2](https://www.php.net/manual/en/function.htmlspecialchars.php)　·　[独立练习](#try-b0109)

</details>

**[public/index.php](public/index.php)**

```php
<?php
declare(strict_types=1);
header('Content-Type: text/html; charset=UTF-8');
$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT,
                   ['options' => ['min_range' => 1]]);
if ($id === false || $id === null) {
    http_response_code(400);
    exit('请输入正整数书号');
}
try {
    $dsn = getenv('BOOKS_DSN') ?: 'mysql:host=localhost;dbname=books_lab_08;charset=utf8mb4';
    $password = getenv('BOOKS_PASSWORD');
    if ($password === false || $password === '') {
        throw new RuntimeException('Missing local setting');
    }
    $db = new PDO($dsn, 'books_lab_reader', $password, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_EMULATE_PREPARES => false
    ]);
    $query = $db->prepare('SELECT title, stock FROM books WHERE id = ?');
    $query->execute([$id]);
    $book = $query->fetch(PDO::FETCH_ASSOC);
} catch (Throwable $e) {
    error_log('Book query failed: ' . get_class($e));
    http_response_code(503);
    exit('暂时无法查询');
}
if (!$book) {
    http_response_code(404);
    exit('没有这本书');
}
?>
<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><title>借阅查询</title>
<h1><?= htmlspecialchars($book['title'], ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></h1>
<p>可借 <?= (int) $book['stock'] ?> 本</p>
</html>
```

先用浏览器打开 `http://127.0.0.1:8380/?id=1`。同时在终端执行 `curl -i "http://127.0.0.1:8380/?id=1"`。浏览器显示 &，响应源码出现 `&amp;`。准备语句负责把参数当作值传入 SQL，HTML 转义负责文字在 HTML 中的表现，两者解决的边界不同。注意用严格比较处理无输入和验证失败。库存 0 是有效记录，不能当作没有查到。

## 换成 Apache

<a id="learn-b0107"></a>

**先读懂这一步**　[Apache HTTP Server](../../learn/apache-httpd.md)

<details>
<summary>先修回顾与原始资料 · Apache HTTP Server</summary>

**Apache HTTP Server（Apache Web Server）**　Web 服务器先按地址和端口确定一组候选虚拟主机，再根据请求主机名匹配站点。站点可以配置不同的文档根目录或处理程序。

[httpd.apache.org](https://httpd.apache.org/docs/2.4/vhosts/name-based.html)　·　[独立练习](#try-b0107)

</details>

**[books.conf](books.conf)**

```nginx
Listen 127.0.0.1:8381
<VirtualHost 127.0.0.1:8381>
    ServerName localhost
    DocumentRoot "${BOOKS_PUBLIC}"
    DirectoryIndex index.php
    PassEnv BOOKS_PASSWORD BOOKS_DSN
    <Directory "${BOOKS_PUBLIC}">
        Options -Indexes
        AllowOverride None
        Require local
    </Directory>
</VirtualHost>
```

在自己的**练习实例**启用 dir、env、authz_core、authz_host 与 PHP 模块，再通过 Include 引入本章配置的绝对路径。BOOKS_PUBLIC 必须由启动进程的环境提前提供，配置解析时会用它替换目录变量。确保只有 public 对外，Apache 进程能读取该目录及逐级进入父目录。Linux 的发行版可以用 `apache2ctl -M` 检查 php_module 和兼容的 MPM。Windows 的 Apache 模块方式需要匹配位数的线程安全版 PHP 与对应 DLL，按官方说明配置 LoadModule、PHPIniDir 和 .php 的处理器。已有集成栈不要重复加载模块。

示例在 8381 新增一个仅本机监听的虚拟主机，不会移除其他 Listen 配置。启动前确认练习实例没有不需要的公网监听。Linux 使用 `apache2ctl configtest`、`apache2ctl -S`，Windows 在实例 bin 目录运行 `.\httpd.exe -t`、`.\httpd.exe -S`。从带有上述三个变量的会话启动自己的前台实例，Linux 可使用 `apache2ctl -DFOREGROUND`，Windows 用 `.\httpd.exe`。以服务方式运行的实例可能看不到终端变量，应通过服务的受控配置注入。不要将口令写在公开的配置文件里。

先用一个只返回固定短文字的 PHP 页确认解释器正常工作。如看到 PHP 源文本，应立即停止该练习实例，修正处理器再继续。将下面的检查分别对 8380 和 8381 做一次。

| 输入 | 预期 | 定位点 |
| --- | --- | --- |
| `?id=1` | 200，可借 2 本 | PHP、连接和 SELECT 都成功 |
| `?id=2` | 200，可借 0 本 | 记录存在，库存为零 |
| `?id=9` | 404，没有这本书 | 查询成功但未命中 |
| `?id=0` 或缺失 | 400 | 参数校验先返回 |
| 仅在本机测试进程中去掉口令后重启 | 503 | 查服务器错误日志，不将内部错误给浏览器 |

## 离开范例再做

加一个 `?id=1&format=json` 分支，返回书号、书名和整型库存。两种表示共享一条查询。如何避免把 HTML 转义后的书名又当成 JSON 数据？

<details>
<summary>关键修改</summary>

查到记录后、输出 HTML 之前判断格式。设置 `Content-Type: application/json; charset=utf-8`，用 `json_encode(['id'=>$id,'title'=>$book['title'],'stock'=>(int)$book['stock']], JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR)` 输出并 exit。保持原始数据直到选择输出格式，错误分支也应遵循同一响应约定。核对浏览器文本为 &，JSON 解码得到的值也是 &，只有 HTML 源码需要实体形式。

</details>

[MySQL 建用户](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/create-user.html) · [授权](https://docs.oracle.com/cd/E17952_01/mysql-8.4-en/grant.html) · [PDO 参数](https://www.php.net/manual/en/pdo.prepared-statements.php) · [PDO MySQL DSN](https://www.php.net/manual/en/ref.pdo-mysql.connection.php) · [Apache 环境变量](https://httpd.apache.org/docs/2.4/mod/mod_env.html) · [Ubuntu 的 Apache](https://documentation.ubuntu.com/server/how-to/web-services/install-apache2/) · [PHP 与 Windows Apache](https://www.php.net/manual/en/install.windows.apache2.php)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0101"></a>

### 单体架构（Monolithic Architecture）

在借阅单体中增加一个只读详情页。怎样在同一部署包内保持业务规则可测试？

<details>
<summary>核对做法与结果</summary>

把请求解析、数据读取、可借判断与模板拆成函数或模块。业务判断用内存样本单测，数据库适配另做集成验证。交付时仍作为一个应用版本发布。

[回看讲解](#learn-b0101)

</details>

<a id="try-b0102"></a>

### Web 技术栈（Technology Stack）

用四层图解释一次 /?id=1 的处理过程。分别给出连接失败、脚本未执行、数据库不可用时的证据。

<details>
<summary>核对做法与结果</summary>

从操作系统监听端口到 HTTP 服务、PHP 运行时再到 MySQL。对照监听列表、服务器日志、PHP 模块和应用响应。看到源码外泄的风险时停止该练习入口，先修复处理器配置。

[回看讲解](#learn-b0102)

</details>

<a id="try-b0103"></a>

### LAMP

在临时 Linux 环境中分别证明数据库、PHP 和 Apache 能完成各自职责。

<details>
<summary>核对做法与结果</summary>

先用练习账号读一行，再通过本机 PHP 入口查询，最后由 Apache 提供同一目录。比较三个结果并检查访问日志。确认 Web 根仅指向 public。

[回看讲解](#learn-b0103)

</details>

<a id="try-b0104"></a>

### WAMP

把同一个 PHP 项目迁到 Windows，写出最少需要改动和重新核对的配置。

<details>
<summary>核对做法与结果</summary>

列出 Apache 模块加载、Windows 路径、php.ini、PDO 扩展、MySQL 服务端口和应用运行身份。命令行与 Web 服务可能使用不同配置。用相同 200、400、404 样本复核。

[回看讲解](#learn-b0104)

</details>

<a id="try-b0108"></a>

### MySQL

让页面只需要读一本书的标题和库存。用专门的读取账号完成验证。

<details>
<summary>核对做法与结果</summary>

在练习库核对表结构、主键和查询结果，用 SHOW GRANTS 检查账号只具有所需读取权限。改变样本库存再刷新，确认访问的是同一库，应用无需建表或管理用户权限。

[回看讲解](#learn-b0108)

</details>

<a id="try-b0105"></a>

### Linux

Linux 上本机访问不到练习服务，按顺序区分进程未启动、端口不对和目录访问失败。

<details>
<summary>核对做法与结果</summary>

用 systemctl status 或对应启动日志确认进程，ss -ltn 查回环监听，核对 DocumentRoot 和运行用户能否读取静态页。以响应和错误日志为依据，避免扩大目录权限。

[回看讲解](#learn-b0105)

</details>

<a id="try-b0106"></a>

### Windows

在 Windows 上区分命令行能执行 PHP 与 Apache 实际能处理 PHP 请求。

<details>
<summary>核对做法与结果</summary>

用 Get-Service、Get-NetTCPConnection 记录服务与监听，再用 php --ini 和 php -m 查命令行配置。对照 Apache 启动日志与实际测试响应，确认其 PHP 配置也有 pdo_mysql。

[回看讲解](#learn-b0106)

</details>

<a id="try-b0109"></a>

### PHP

分别提交缺少 id、id=0、不存在的正整数、存在且标题含尖括号的记录。

<details>
<summary>核对做法与结果</summary>

filter_input 校验失败应 400，不存在应 404，正常为 200。用 PDO 参数绑定查询，HTML 文本处用 htmlspecialchars，检查页面显示原字符且不会多出元素。

[回看讲解](#learn-b0109)

</details>

<a id="try-b0107"></a>

### Apache HTTP Server（Apache Web Server）

给 Apache 指定练习的 public 目录，比较首页、一个静态文件和未知路径的结果。

<details>
<summary>核对做法与结果</summary>

先做配置语法检查和虚拟主机匹配检查，核对监听地址、端口、Directory 权限和默认入口。静态页工作而 PHP 返回 503 时转查运行时与数据连接，别先改路由。

[回看讲解](#learn-b0107)

</details>

---

[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-cli/README.md)
