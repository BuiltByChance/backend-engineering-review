# WAMP 在 Windows 上，为什么终端能查书，换成 Apache 就失败

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0104)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[表、行、键、查询和聚合](basics/sql.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[Windows](windows.md)　·　[PHP](php.md)　·　[Apache HTTP Server](apache-httpd.md)　·　[MySQL](mysql.md)

WAMP 取自 Windows、Apache、MySQL 和 PHP。它可以指这四类技术组成的环境。Wampserver 是帮助安装管理相关程序的一种集成工具。打开管理面板看见服务正在运行，距离「这次请求用了我刚刚编辑的 PHP 和数据库」还差几次核对。

目标是确认四件事。命令行选中了哪一份 PHP。数据库在哪个端口。本次站点的 public 目录究竟在哪。最后接收请求的 Apache 能不能用到同一套设置。

## 把当前环境写成一张小表

在 `practice/01-stack` 副本中打开 PowerShell。使用自己独立的本机练习环境。先查看现有工具位置，不需要停止或修改其他项目的服务。

```powershell
Get-Location
Get-Command php.exe,mysql.exe | Select-Object Name,Source
php -v
php --ini
php -m | Select-String 'pdo_mysql'
mysql --version
```

Get-Command 显示命令名实际解析到的程序位置。机器上可能同时装着多个版本。`php --ini` 给出命令行实际加载的配置。php.ini 是 PHP 的配置文件。`php -m` 列模块，Select-String 把含 pdo_mysql 的文字挑出来。若没有找到工具，先按安装位置确认正确路径。完整路径里有空格时，PowerShell 可以用调用运算符 `&` 接带引号的程序路径。

| 要记下的项目 | 本例假设 | 实际证据 |
| --- | --- | --- |
| PHP 解释器 | PHP 8.3 或更新的 PHP 8 | 程序位置、版本、加载的 ini |
| MySQL | 配套 MySQL 8 实例 | 客户端连上后查版本和端口 |
| 网站文件 | 当前目录里的 public | Resolve-Path 的结果 |
| Web 入口 | 8380 先测 PHP，8381 再测 Apache | 对应端口与进程 |

## 在连接浏览器之前，先确认数据来源

按配套实作在独立的新库完成一次 schema.sql 初始化。不要对正在使用的实例重复初始化。它会提供一个只读账户。用 `mysql -h 127.0.0.1 -P 3306 -u books_lab_reader -p books_lab_08` 连接。3306 是示例，实际端口不同就替换。进入 MySQL 提示符执行以下两句。

```sql
SELECT VERSION(), @@port, DATABASE();
SELECT title, stock FROM books WHERE id = 1;
```

`@@port` 是这台 MySQL 服务器的端口变量。DATABASE() 是当前选择的库。先看是否真是预期实例，再看书名和数字 2。终端中 mysql --version 只能告诉你客户端的版本，和这里查询到的服务器版本可能不同。退出 MySQL 后回到 PowerShell。

## 用独立的 PHP 入口做对照

下面使用 **PowerShell 7** 的 Read-Host -MaskInput。若是系统自带的旧版 Windows PowerShell，先用 `$PSVersionTable.PSVersion` 区分版本。不要把真实口令写入脚本代替提示输入。

```powershell
$env:BOOKS_DSN = 'mysql:host=127.0.0.1;port=3306;dbname=books_lab_08;charset=utf8mb4'
$env:BOOKS_PUBLIC = (Resolve-Path -LiteralPath .\public).Path.Replace('\','/')
$env:BOOKS_PASSWORD = Read-Host -MaskInput 'Local database password'
php -S 127.0.0.1:8380 -t public
```

`$env:` 指当前会话提供给后续子进程的环境变量。括号先取得 public 的绝对路径，.Path 读路径文本，Replace 把反斜线换成正斜线便于给 Apache 配置使用。第三行读取只读练习账号口令，屏幕遮蔽只保护本次显示，依然不要共享或记录整个进程环境。

打开 `http://127.0.0.1:8380/?id=1`。能看到书名和库存，说明这个命令行启动的 PHP 成功连到了目标库。再试 id=2，确认库存零可以正确显示。Ctrl+C 停止，保留当前窗口以便理解环境变量的范围。

## 为什么换一条入口后要重新验收

集成套件里的 Apache 可能加载另一份 PHP，使用另一个配置文件，甚至由 Windows 服务账户启动。若用 Apache 模块方式接入 PHP，要核对处理模块、PHP 线程安全构建和体系结构是否匹配。使用现有套件时先查看它已装配的处理器，不要再次加载同一模块。

在独立测试实例中按配套说明引入 books.conf，执行对应程序的 `httpd.exe -t` 与 `httpd.exe -S`，核对配置和虚拟主机。用 `http://127.0.0.1:8381/?id=1` 复测。8380 成功、8381 找不到文件时先检查 DocumentRoot。8381 能处理 PHP 却返回 503 时，查服务实际使用的 PDO 模块、连接信息与日志。终端后来设置的值通常不会自动进入已启动的系统服务。

本次可复现实作验证了 Windows 下独立 PHP 与 MySQL 的查询。Apache 与各集成套件的具体模块接法作为操作指引，匹配自己的实例验证。练习结束后关闭专用终端，不要把临时设置复制到公开仓库。

<details>
<summary>迁移题　3306 上是旧库，新的练习库在 3311，怎样证明页面确实切过去了？</summary>

先把客户端 -P 改成 3311，核对服务器返回的 @@port 和练习库名。再将 PHP 的连接说明改为 port=3311，重新启动这份练习进程。用只存在于练习库的书目核对标题和库存。切到 Apache 后再次独立核对，避免只改了命令行进程。无需停止占用 3306 的其他服务。

</details>

[Windows 上的 Apache](https://httpd.apache.org/docs/2.4/platform/windows.html)　·　[PHP 的 Windows Apache 指南](https://www.php.net/manual/en/install.windows.apache2.php)　·　[PowerShell 环境变量](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_environment_variables)

## 换个情况，自己判断

WAMP 的同一段 PHP 在命令行能使用数据库扩展，经 Apache 运行却报缺少驱动。应先对照什么？

- **A**　认为命令行安装了驱动就必定适用于所有进程
- **B**　只对照浏览器的两个标签页名称
- **C**　两个运行环境实际读取的配置和扩展清单

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 命令行与服务器可能加载不同的 PHP 配置或版本。要在各自环境中观察，诊断信息应留在本机。

**如果你选了 A**　机器上有文件不等于每个 PHP 实例都已载入这个扩展。

**如果你选了 B**　浏览器标签不决定后端启用了哪些扩展。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0104)

**原始资料**　[wampserver.aviatechno.net](https://wampserver.aviatechno.net/)

[← LAMP](lamp.md)　·　[专题目录](README.md)　·　[Python →](python.md)
