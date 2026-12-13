# Django 怎样把数据库中的两本书变成能点击的目录

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-django/README.md)　·　[独立练习](../practice/03-django/README.md#try-b0502)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[表、行、键、查询和聚合](basics/sql.md)　·　[标签、样式、DOM 和点击事件](basics/page.md)

**需要时回看**　[Python Web 框架](python-web.md)　·　[Python](python.md)　·　[Flask](flask.md)

最终效果是浏览器列出「Web & 数据」和「Go 入门」。点第一本，地址变成 /books/1/，页面显示「可借 2 本」。难点在于一个页面分散在好几个文件里。先让一个简单函数返回一行文字，接着把书交给数据库，最后让 HTML 决定怎样显示。

## 准备一个可随时重来的项目

本课在 `practice/03-django` 的新副本中操作，使用 Python 3.13，在该目录下新建并启用虚拟环境。这里提供了一个只有目录功能的最小项目。**项目**指整套站点配置，**应用**指其中一个功能模块，这里的应用名叫 catalogue。

先运行 `python -m pip install -r requirements.txt` 和 `python manage.py check`。manage.py 是这个项目的命令入口，帮 Django 找到 settings.py。打开后先认三行。

- `INSTALLED_APPS = ["catalogue"]` 把目录应用登记进项目，这样模型和模板才能被发现。
- `ROOT_URLCONF = "urls"` 指定最先去哪个模块查找路径规则。这里对应同级的 urls.py。
- `DATABASES` 选择 SQLite。`BASE_DIR / "books.sqlite3"` 用路径对象和文件名拼出位置。斜线在这里是路径拼接操作，数据会存进本地文件。

## 第一站，只验证路径和函数

在 catalogue/views.py 末尾加上以下代码。

```python
from django.http import HttpResponse

def hello(request, pk):
    return HttpResponse(f"收到的书号是 {pk}，下一个是 {pk + 1}")
```

打开 urls.py，找到 `urlpatterns = [`，在它下一行放进下面这一项。末尾逗号让这项和下一项分开。

```python
    path("hello/<int:pk>/", views.hello, name="hello"),
```

运行 `python manage.py runserver 127.0.0.1:8383`。浏览器打开 `http://127.0.0.1:8383/hello/7/`，看到「收到的书号是 7，下一个是 8」。这时可以还没有书表。停止请按 Ctrl+C。

这里 path 接收三个信息。第一个是匹配的路径，最前面不写 /，尾部 / 则是规则的一部分。`<int:pk>` 取一段十进制数字，转换成整数并叫它 pk，所以函数里能直接算 7 + 1。第二个 `views.hello` 指向要调用的函数，没有圆括号。最后给路由取名 hello，以后可以通过名字生成网址。

Django 把这种收到请求并产生响应的处理函数叫**视图**。第一个参数 request 是本次请求对象。pk 是这里从路径中拿到的另一个参数。f 字符串中的花括号先计算，再插入结果。HttpResponse 把内容包装成能送回浏览器的响应。现在去掉临时的 hello 函数、导入和路由，回到原项目。

## 第二站，用 Python 描述一张表

打开 catalogue/models.py。模型是 Django 用来描述一类数据以及如何存取它的 Python 类。

```python
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=120)
    stock = models.PositiveIntegerField(default=0)
```

class 给一类对象取名 Book。括号表示从 Django 的 Model 继承基础能力。每个字段描述一列。title 是长度上限 120 的文字字段，stock 使用非负整数字段，没提供库存时默认 0。没有显式指定主键时 Django 添加标识每一行的主键。pk 是 primary key 的缩写，通过它可找到特定的一行。

写下类只描述了希望拥有的结构，数据库还需要真正建表。在项目目录依次执行以下命令。

```sh
python manage.py makemigrations catalogue
python manage.py sqlmigrate catalogue 0001
python manage.py migrate
python manage.py showmigrations catalogue
python manage.py loaddata books
```

第一步在 migrations 目录生成记录结构变更的文件，叫**迁移**。第二步只展示它将执行的 SQL，找一找 CREATE TABLE。第三步把尚未应用的迁移真正执行。第四步的 [X] 表示已应用。第五步从 catalogue/fixtures/books.json 读入两条样本，只在本次练习库运行。若报 no such table，检查是否在同一项目用同一份设置执行了 migrate。

执行 `python manage.py shell` 进入已装好项目配置的 Python 交互环境。以下语句逐行输入。结束时输入 `exit()`。

```python
from catalogue.models import Book
first = Book.objects.get(pk=1)
print(first.title, first.stock)
print(list(Book.objects.filter(stock__gt=0).values_list("title", flat=True)))
```

`Book.objects` 提供数据库访问入口。get 要求找到恰好一行，取回可用点号读字段的对象。第一行输出应为「Web & 数据 2」。filter 返回可以继续组合的查询集。stock 后面的双下划线把字段与比较方式分开，gt 是大于。values_list 只取指定列，flat=True 把单个值取出来，外面的 list 让查询实际执行，结果只有第一本的标题。

## 第三站，跟着浏览器走两次

重新启动服务访问根地址。第一次请求 `/`，urls.py 中空路径匹配 index。`Book.objects.order_by("pk")` 按主键从小到大排。`render(request, "catalogue/index.html", {"items": items})` 将数据交给模板，生成 HTML 响应。字典左边 "items" 是模板用的名字，右边 items 是 Python 已取得的查询集。

模板是一份允许在固定位置放入数据的文本。读 catalogue/templates/catalogue/index.html 时先圈出下面三个部分。

| 片段 | 当模板轮到第一本时 |
| --- | --- |
| `{% for item in items %}` | 从查询集按顺序拿出一本，用 item 表示 |
| `{% url 'book' item.pk %}` | 通过路由名 book 和数字 1 生成 /books/1/ |
| `{{ item.title }}` | 输出标题，HTML 源码中的 & 会写成 &amp;，浏览器显示为 & |

`{% … %}` 用于模板指令，`{{ … }}` 把值显示出来，`{% empty %}` 指定没有数据时显示的分支。浏览器实际收到的是替换后的 HTML。点链接会发第二次请求，路径这次命中 show。`get_object_or_404(Book, pk=pk)` 中，左侧 pk 是要查的字段，右侧 pk 是函数收到的整数。不存在就返回 404。找到时把对象传给 show.html，再显示标题和库存。

试打开 /books/9/ 和 /books/xyz/。前者能进入视图但查无此书，后者不满足路径的数字规则。临时在 show 里打印 pk，能直接看出区别。`@require_GET` 又给视图加了请求方法限制。完成后运行 `python manage.py test catalogue` 使用独立测试数据库，确认两个原有测试仍然通过。

## 独立做一个只显示有库存图书的入口

访问 / 时保留原来的两本，访问 /?available=1 时只看可借书，/?available=0 时继续看全部。零库存的详情页必须还能打开。先确定要修改的是列表查询还是详情查询。

<details>
<summary>逐步对照</summary>

替换 views.py 中原本的 index 以及它上面的装饰器，保留已有导入和 show。

```python
@require_GET
def index(request):
    items = Book.objects.order_by("pk")
    if request.GET.get("available") == "1":
        items = items.filter(stock__gt=0)
    return render(request, "catalogue/index.html", {"items": items})
```

request.GET 存放问号后解析到的参数。拿到的 1 是文字，所以和 `"1"` 比较。没有这个键时 get 取得 None。字符串 "0" 非空，直接当作真假条件会误选。比较三个地址的链接数应为 2、1、2。再访问 /books/2/，仍显示「可借 0 本」。模板和详情函数不必修改。

</details>

[路径与视图](https://docs.djangoproject.com/en/5.2/intro/tutorial01/)　·　[数据模型与交互查询](https://docs.djangoproject.com/en/5.2/intro/tutorial02/)　·　[模板与快捷函数](https://docs.djangoproject.com/en/5.2/intro/tutorial03/)　·　[查询集](https://docs.djangoproject.com/en/5.2/topics/db/queries/)

## 换个情况，自己判断

Django 模型增加了一个字段，代码检查通过。访问页面却报数据库缺列。哪条路径能让新字段真正进入目标库？

- **A**　只在模板中把字段名从小写换成大写
- **B**　检查生成的迁移，并确认已对这个练习库应用迁移
- **C**　只让 Python 解释器重新加载 models.py

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 模型声明描述想要的结构。迁移文件记录怎样改变结构，应用后目标数据库才得到相应列。

**如果你选了 A**　模板负责显示数据，不会自动修改数据库表。

**如果你选了 C**　重新读源码让程序知道了新字段，目标数据库仍要完成相应的结构变更。

</details>

---

**继续动手**　[Django 从模型和迁移生成可点击的图书目录](../practice/03-django/README.md)　·　[独立完成一道变式](../practice/03-django/README.md#try-b0502)

**原始资料**　[docs.djangoproject.com · 1](https://docs.djangoproject.com/en/stable/intro/overview/)　·　[docs.djangoproject.com · 2](https://docs.djangoproject.com/en/stable/topics/http/urls/)

[← pytest](pytest.md)　·　[专题目录](README.md)　·　[SQLAlchemy →](sqlalchemy.md)
