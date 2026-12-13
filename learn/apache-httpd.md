# Apache HTTP Server 怎样从一个网址找到 index.php

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stack/README.md)　·　[独立练习](../practice/01-stack/README.md#try-b0107)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[标签、样式、DOM 和点击事件](basics/page.md)

**需要时回看**　[Web 技术栈](web-stack.md)　·　[PHP](php.md)

一个目录里有上百个文件。浏览器只发来 `GET /?id=1`。谁决定在哪台机器的哪个端口等、去哪一个目录找文件、没有文件名时先找谁、遇到 PHP 时该交给哪个程序？

Apache HTTP Server 是接收和处理 HTTP 请求的 Web 服务器，常叫 httpd。它可以直接提供静态文件，也可以通过配置把动态内容交给相应处理器。先把站点入口理顺，后面接入 PHP 和 MySQL 就能分开排查。

## 先把路径在纸上走一遍

复制 `practice/01-stack`，找到 public 目录和旁边的 books.conf。设想这份副本被配置成一个本机站点。在 public 下另建一份 `hello.html`，内容只有 `<h1>hello</h1>`。假定服务器以 public 为文档根目录。

| 请求地址中的路径 | 希望它查找什么 |
| --- | --- |
| `/hello.html` | public 里的 hello.html |
| `/` | 先到 public 目录，再按目录首页设置选 index.php |
| `/?id=1` | 同样选到 index.php，将查询参数作为请求的一部分交给它 |
| `/absent.html` | 这里没有对应文件，通常得到 404 |

问号后的部分没有变成名叫 `?id=1` 的文件。书号要等请求进入 PHP 代码才参与查询。

## 一次读懂配置的层级

下面是配套的 books.conf。它是需要由现有 Apache 练习实例加载的一段站点配置。引入前要先准备 PHP 处理支持和实际路径，别把它当成完整的 httpd.conf 去启动。

```apache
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

- Listen 让这份配置新增一个只在本机回环地址接收连接的入口。配置其他地方原有的监听不会自动消失。
- VirtualHost 给某组地址和端口定义站点。多个站点共用入口时，ServerName 等信息会参与按请求主机名挑选站点。本例用 `http://localhost:8381/hello.html`，若本机 localhost 解析到别的地址，可按实作使用 127.0.0.1 的唯一练习入口。
- DocumentRoot 指网站文件从哪里开始找。`${BOOKS_PUBLIC}` 是配置解析时要换成实际值的名字。指向本章 public 的绝对路径，保留外面的双引号，路径中可能有空格。
- DirectoryIndex 规定请求一个目录时优先尝试 index.php。这个指令只负责选文件。要真正执行 PHP，还得有相应处理器。
- PassEnv 将启动环境中相应名称交给支持该方式的处理环境。配置中只列名称。敏感值不写进公开文件。使用独立进程的 PHP-FPM 时还要看它自己的环境传递设置。
- Directory 这一段针对具体文件系统目录。-Indexes 关闭这里的自动目录列表，AllowOverride None 不让这个目录中的 .htaccess 改写配置，Require local 将练习限制在本机。每个开始区块都要有相应的结束标记。

## 先检验配置，再检验请求

在单独的本机开发实例中按配套实作让主配置 Include 这份副本，确保使用的模块和环境变量已准备好。Linux 上 Ubuntu 的常见命令如下。

```sh
apache2ctl configtest
apache2ctl -S
apache2ctl -M
```

Windows 则在这份 Apache 的 bin 目录使用如下命令。

```powershell
.\httpd.exe -t
.\httpd.exe -S
.\httpd.exe -M
```

先验证语法，再看实际识别的虚拟主机，最后核对加载了哪些模块。在相同实例中应用配置并启动。先请求 hello.html，能看到 hello 才继续。然后只用一份包含 `<?php echo 'php-ready';` 的练习文件验证动态处理。若浏览器收到 PHP 源码，先停止当前测试并修复处理器，不要继续放入有真实配置的应用。确认解释器输出后再连接配套书目。

若固定页面能打开，查书接口却收到应用自己的 503，就应当继续查看 PHP 与数据库连接日志。语法检查通过并不能证明数据库可用。只凭「网页打不开」四个字分辨不出这些不同阶段。

<details>
<summary>自测　直接访问 /index.php 成功，访问 / 却得不到同一页面。优先查数据库、端口还是哪条配置？</summary>

先确认两次使用同一个入口，接着核对该站点的 DirectoryIndex 是否包含 index.php，对应的目录模块是否加载，有没有其他首页文件先被选中。明确文件名已经能执行并查询时，数据库和主要监听入口通常不是首要疑点。

</details>

[Apache 的 URL 映射](https://httpd.apache.org/docs/2.4/urlmapping.html)　·　[命令行选项](https://httpd.apache.org/docs/2.4/programs/httpd.html)　·　[环境变量](https://httpd.apache.org/docs/2.4/mod/mod_env.html)

## 换个情况，自己判断

Apache 的站点根目录里有 index.php。直接访问 /index.php 能运行，但只访问 / 时没有选到它。哪一处与这两个请求的差异最有关？

- **A**　DirectoryIndex 的文件列表和生效范围
- **B**　只改 PHP 里用来查询库存的 SQL
- **C**　让客户端程序把数据库路径显示在页脚

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 请求目录时要决定使用哪个默认索引文件。显式指定文件时已经给出了文件名。

**如果你选了 B**　明确请求同一脚本可以运行，当前优先检查目录地址怎样选文件。

**如果你选了 C**　路径说明不会修改 Apache 对目录请求的默认文件选择。

</details>

---

**继续动手**　[从浏览器请求到 MySQL，搭好第一套查询站](../practice/01-stack/README.md)　·　[独立完成一道变式](../practice/01-stack/README.md#try-b0107)

**原始资料**　[httpd.apache.org](https://httpd.apache.org/docs/2.4/vhosts/name-based.html)

[← PHP](php.md)　·　[专题目录](README.md)　·　[MySQL →](mysql.md)
