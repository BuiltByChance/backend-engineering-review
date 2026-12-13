# Windows 上让一份网页可访问，应该看文件、进程还是服务

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0106)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Web 技术栈](web-stack.md)

你在资源管理器里找到了 index.html，双击也能打开。换成 `http://127.0.0.1:8387/` 却访问失败。文件已经在磁盘上，为什么还需要启动另一个程序？

Windows 是管理文件、程序、用户权限和设备等资源的操作系统。资源管理器让人找到文件，PowerShell 让人用命令操作它们。一个正在运行的进程可以接收浏览器的网络请求。Windows 服务则是由系统的服务控制管理器管理的一种后台运行方式。下面先跑普通进程，再看它和服务的关系。

## 先确认目录与文件名

新建一个空的练习文件夹，从这里打开 PowerShell。确认 Python 3 已安装，`python --version` 能显示版本。以下是 PowerShell 语法，别把它直接粘进 cmd 窗口。

```powershell
Get-Location
New-Item -ItemType Directory -Path .\public
Set-Content -LiteralPath .\public\index.html -Value '<h1>Books</h1>' -Encoding utf8
Get-ChildItem -LiteralPath .\public
Get-Content -LiteralPath .\public\index.html
```

Get-Location 显示接下来命令的起点。New-Item 创建一项，-ItemType Directory 指明这里需要文件夹。`.\` 指当前目录。Set-Content 把 -Value 后给出的内容写到指定文件，会覆盖同名文件，所以在空的副本中做。单引号把里面的 HTML 当普通文字。Get-ChildItem 列出目录里的实际文件，可检查是否误成了 index.html.txt。Get-Content 读取文件。

## 同一个文件，两种访问方式

在当前窗口运行下面一行。这个窗口会一直等请求。

```powershell
python -m http.server 8387 --bind 127.0.0.1 --directory .\public
```

用浏览器访问 `http://127.0.0.1:8387/`，应看到 Books。另开 PowerShell 窗口执行下段。这里使用 curl.exe 明确调用命令行程序。

```powershell
curl.exe -i http://127.0.0.1:8387/
$listener = Get-NetTCPConnection -LocalPort 8387 -State Listen
$listener | Select-Object LocalAddress, LocalPort, OwningProcess
Get-Process -Id $listener.OwningProcess
```

`$listener` 是我们给结果起的变量名。等号把命令返回的对象存起来。竖线把对象交给下一步，只选出三个字段显示。`$listener.OwningProcess` 用点号取得监听者的进程编号。最后一行用编号查出进程名称，本例通常能看到 Python。

回到第一个窗口，按 Ctrl+C。双击本地文件仍能看到 Books，但从网络地址再请求新路径就无法连接了。这说明文件和运行中的程序各有自己的生命周期。

## 什么时候才去查 Windows 服务

WAMP 项目中的 Apache 或数据库可能注册成 Windows 服务。可以只读查看系统有哪些相关项。

```powershell
Get-Service | Where-Object { $_.Name -match 'mysql|apache|wamp' } |
  Select-Object Status, Name, DisplayName
```

Where-Object 会逐个检查传来的对象。`$_` 是正检查的那一项，.Name 取它的名字。`-match` 按模式匹配，引号中的竖线表示满足其中一种名称片段。外部的竖线仍然传递对象。没有结果可能仅仅是没有以这种名字注册的服务。刚才手工启动的 Python 也不会因为能对外回答就自动出现在服务列表。

服务可能使用不同账户、不同工作目录以及启动时读取的环境配置。在 PowerShell 里改了一个临时变量，不会自动传给此前已经运行的后台服务。排查 WAMP 要确认哪个可执行程序、哪份设置、哪个监听端口在处理当前请求。不要为做练习随意停止其他站点的进程。

<details>
<summary>自测　端口 8387 已被占用，怎样保留原来的程序，证明自己的文件也能正常提供？</summary>

选择一个空闲端口，例如 8389。把启动命令、浏览器地址和 Get-NetTCPConnection 的端口一起换掉。在新窗口请求一个明确的路径，回原终端查看请求记录。确认文件正文和监听进程都对得上。完成后只停止自己启动的服务。

</details>

[PowerShell 端口信息](https://learn.microsoft.com/en-us/powershell/module/nettcpip/get-nettcpconnection)　·　[查看服务](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-service)

## 换个情况，自己判断

Windows 上双击 index.html 能显示标题。随后停止本机练习服务器，直接打开文件仍能看到标题。哪项判断成立？

- **A**　标题能出现就证明对应端口还在监听
- **B**　本地文件和 HTTP 是两条读取路径
- **C**　停止服务器会自动移除原来的 HTML 文件

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** file 地址从磁盘读取，HTTP 地址需要进程来处理请求。两条路径应分别测试。

**如果你选了 A**　打开磁盘文件没有经过那个端口。

**如果你选了 C**　进程退出和磁盘文件的寿命分开，停止本例不删除网页。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0106)

**原始资料**　[Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/services/services)　·　[httpd.apache.org](https://httpd.apache.org/docs/2.4/platform/windows.html)

[← Linux](linux.md)　·　[专题目录](README.md)　·　[PHP →](php.md)
