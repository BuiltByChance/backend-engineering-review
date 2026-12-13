# Linux 上怎样从一个目录启动服务，再确认哪个程序在回答

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0105)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)

**需要时回看**　[Web 技术栈](web-stack.md)

Linux 这个名字严格地说指内核。内核负责管理进程、内存、文件与设备。平时安装的 Ubuntu 等系统还把命令行工具、包管理器和其他程序组织在一起，称为发行版。Web 开发新手先学会四件事，在目录里找到目标文件、运行程序、确认网络入口、读服务日志。

以下在有 Python 3 的 Linux 练习环境中进行，命令按 Bash 一类终端书写。没有要求更改系统服务或安装系统级软件。

## 确认自己在哪一层

在自己有写入权限的练习位置，逐行运行。目录名已存在时换一个新的练习名，避免覆盖原文件。

```sh
pwd
mkdir book-lab
cd book-lab
mkdir public
printf '%s\n' '<h1>Books</h1>' > public/index.html
ls -l public
cat public/index.html
```

pwd 打印当前工作目录。mkdir 创建目录，cd 改变接下来命令的起点。`public/index.html` 是相对路径，指当前位置里的 public 目录下那份文件。以 `/` 开头的路径从文件系统根部出发。`..` 表示父目录。

`printf` 按给定格式输出。`%s` 放一段文本，`\n` 表示换行。单引号使尖括号按普通文字交给程序。外面的 `>` 把输出写入右边的文件，若文件已存在会覆盖。ls 的 -l 要求显示更多信息，包括权限、所有者和名称。cat 把文件内容输出到终端。

## 运行一份只提供 public 的服务

保持当前目录是 book-lab。输入下面一行，让终端先不要关闭。

```sh
python3 -m http.server 8387 --bind 127.0.0.1 --directory public
```

此时终端里的程序叫前台进程。它接收请求、打印记录，直到你结束它。另开第二个终端。装有 curl 和 ss 的环境可以这样查看。

```sh
curl -i http://127.0.0.1:8387/
curl -i http://127.0.0.1:8387/missing
ss -ltnp 'sport = :8387'
```

第一项应返回 200 与 Books 标题。第二项应返回 404。第三项看本地 TCP 监听入口，能否看到进程名称与当前权限有关。再回到第一个终端找两次请求记录，按 Ctrl+C 停止。手动执行一次第一条 curl，这次通常连不上，因为监听进程已经结束。

## 为什么在终端可以读，换成 Web 服务器就不行

Linux 上很多文件系统区分大小写，Index.html 与 index.html 可能是两个文件。应用进程也可能用另一个系统账户运行。读取文件时，它要有权穿过父目录并读取目标文件。检查实际路径、文件所有者、运行账户和日志，避免为了省事给所有人开放写权限。

开发时可以在前台跑程序。某些机器在启动时由服务管理器拉起长期进程。在安装了对应服务并使用 systemd 的 Ubuntu 上，`systemctl status apache2` 查看管理器记录，`journalctl -u apache2 -n 20` 表示查看该单元最近 20 条可读取的日志。容器或极简环境里可能没有 systemd，服务名在不同发行版也可能不同。此时回到实际启动命令和应用自身日志。

配套 LAMP 实作中的 Apache 和 MySQL 是需要分别确认状态的两个服务。PHP 的模块能否在命令行加载，与 Apache 处理请求时使用的环境也要分开核对。

<details>
<summary>排查　执行 ls 能看到 public/index.html，访问 / 却显示目录列表，还列出了 public。应该先改什么？</summary>

先看启动命令中的 `--directory` 以及执行那一刻的工作目录。很可能提供了 book-lab 本身。站在 book-lab 下选择 public，或者进入 public 后再以当前目录启动。文件存在、服务进程存在、站点根目录选择正确，是三个不同条件。

</details>

[Ubuntu 命令行入门](https://ubuntu.com/tutorials/command-line-for-beginners)　·　[ss 的监听信息](https://man7.org/linux/man-pages/man8/ss.8.html)　·　[systemctl 手册](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

## 换个情况，自己判断

在 Linux 的练习目录启动本机文件服务，第一窗口一直没有新提示符。如何确认它是在等请求还是已经失败？

- **A**　只要没有新的提示符就算程序出错
- **B**　只看 index.html 的修改日期
- **C**　另开窗口请求服务并核对日志

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 前台进程正常运行时也会一直占用终端。请求、响应和同一时刻的访问记录能互相印证。

**如果你选了 A**　等下一条请求正是前台服务常见的运行状态。

**如果你选了 B**　文件存在并不证明现在有进程监听。日期也不能告诉你谁处理了请求。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0105)

**原始资料**　[docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html)

[← 单体架构](monolith.md)　·　[专题目录](README.md)　·　[Windows →](windows.md)
