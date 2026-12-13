# 03　Django 从模型和迁移生成可点击的图书目录

[← 上一章](../02-cli/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-flask/README.md)

**验收目标**　从空数据库建立列表和详情页，并确认命名路由、模板转义和 404 均按预期工作。

**实测**　Python 3.13、Django 5.2、SQLite。生成并应用迁移，加载样本，运行两个测试和浏览器往返检查

<details>
<summary>本章文件 · 11 份</summary>

- [catalogue/__init__.py](catalogue/__init__.py)
- [catalogue/fixtures/books.json](catalogue/fixtures/books.json)
- [catalogue/models.py](catalogue/models.py)
- [catalogue/templates/catalogue/index.html](catalogue/templates/catalogue/index.html)
- [catalogue/templates/catalogue/show.html](catalogue/templates/catalogue/show.html)
- [catalogue/tests.py](catalogue/tests.py)
- [catalogue/views.py](catalogue/views.py)
- [manage.py](manage.py)
- [requirements.txt](requirements.txt)
- [settings.py](settings.py)
- [urls.py](urls.py)

</details>

<a id="learn-b0501"></a><a id="learn-b0502"></a>

**先读懂这一步**　[Python Web 框架](../../learn/python-web.md)　·　[Django](../../learn/django.md)

<details>
<summary>先修回顾与原始资料 · Python Web 框架 / Django</summary>

**Python Web 框架**　把服务器收到的请求分派到 Python 函数或类，并用其返回值构造响应。WSGI 规定传统同步应用与服务器的接口，ASGI 用异步消息接口支持更丰富的连接类型。

[docs.python.org](https://docs.python.org/3/library/wsgiref.html)　·　[asgi.readthedocs.io](https://asgi.readthedocs.io/en/latest/introduction.html)　·　[独立练习](#try-b0501)

**Django**　整合 URL 分派、视图、模板、模型和管理后台。URL 配置按声明顺序尝试匹配，命中后把请求及捕获的参数交给对应视图。

[docs.djangoproject.com · 1](https://docs.djangoproject.com/en/stable/intro/overview/)　·　[docs.djangoproject.com · 2](https://docs.djangoproject.com/en/stable/topics/http/urls/)　·　[独立练习](#try-b0502)

</details>

Python Web 框架把请求对象、URL 匹配、视图和响应组合起来。这里让 Django 同时管理模型、数据库版本与模板。同步应用常用 WSGI 接口，异步服务器可通过 ASGI 收发事件。面向客户端仍是 HTTP。框架的开发服务器只做本机实验。

按专题首页准备虚拟环境，每章独立安装。此目录已提供 [manage.py](manage.py)、[settings.py](settings.py) 与 catalogue 应用。设置仅适合没有登录和会话的本机读操作，随机密钥随进程变化。部署时需要持久、安全注入的密钥及完整的主机、中间件、表单防护和日志配置。

```sh
python -m pip install -r requirements.txt
python manage.py check
python manage.py makemigrations catalogue
python manage.py sqlmigrate catalogue 0001
python manage.py migrate
python manage.py loaddata books
python manage.py test catalogue
python manage.py runserver 127.0.0.1:8383
```

## 为什么改了模型还没有表

**[catalogue/models.py](catalogue/models.py)**

```python
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=120)
    stock = models.PositiveIntegerField(default=0)
```

注册应用后，makemigrations 比较模型状态与迁移记录，生成 catalogue/migrations/0001_initial.py。sqlmigrate 允许先看数据库将执行的 SQL，migrate 才把变化应用到指定数据库。使用 `python manage.py showmigrations catalogue` 查看 [X]。loaddata 载入 [两条样本](catalogue/fixtures/books.json)，会写入固定主键，只在练习库使用。实际开发把迁移文件随代码提交，数据文件单独管理。

## 路由、视图和模板怎样接起来

**[urls.py](urls.py)**

```python
from django.urls import path
from catalogue import views

urlpatterns = [
    path("", views.index, name="home"),
    path("books/<int:pk>/", views.show, name="book"),
]
```
**[catalogue/views.py](catalogue/views.py)**

```python
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET
from .models import Book

@require_GET
def index(request):
    items = Book.objects.order_by("pk")
    return render(request, "catalogue/index.html", {"items": items})

@require_GET
def show(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "catalogue/show.html", {"book": book})
```

打开 `http://127.0.0.1:8383/`。点击「Web & 数据」，路径成为 `/books/1/`。路径转换器把数字变成整数传给 show。get_object_or_404 通过模型查询主键，没有记录直接抛出 HTTP 404。访问 `/books/abc/` 也会 404，但这一次是 URL 根本没有匹配。require_GET 把不允许的方法拒绝为 405。

**[catalogue/templates/catalogue/index.html](catalogue/templates/catalogue/index.html)**

```html
<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>目录</title>
<h1>图书目录</h1>
<ul>{% for item in items %}
<li><a href="{% url 'book' item.pk %}">{{ item.title }}</a></li>
{% empty %}<li>暂无图书</li>{% endfor %}</ul></html>
```
**[catalogue/templates/catalogue/show.html](catalogue/templates/catalogue/show.html)**

```html
<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>库存</title>
<h1>{{ book.title }}</h1><p>可借 {{ book.stock }} 本</p>
<a href="{% url 'home' %}">返回目录</a></html>
```

列表通过带名字的 url 标签生成详情链接。将 URL 前缀从 books 改为 items 时，保留路由名，模板无需逐处拼接新地址。模板默认转义普通变量。数据是 Web & 数据，HTML 源应包含 &amp;。模板找不到时先看 APP_DIRS、应用是否注册、模板的相对路径和大小写。

## 测试请使用独立数据

**[catalogue/tests.py](catalogue/tests.py)**

```python
from django.test import TestCase
from django.urls import reverse
from .models import Book

class CatalogTest(TestCase):
    def test_empty_and_missing(self):
        self.assertContains(self.client.get("/"), "暂无图书")
        self.assertEqual(self.client.get("/books/9/").status_code, 404)

    def test_detail(self):
        item = Book.objects.create(title="Web & 数据", stock=0)
        url = reverse("book", args=[item.pk])
        self.assertContains(self.client.get("/"), url)
        self.assertContains(self.client.get(url), "Web &amp; 数据")
        self.assertContains(self.client.get(url), "可借 0 本")
        self.assertEqual(self.client.post(url).status_code, 405)
```

TestCase 使用测试数据库，手工导入开发库的两本书不会自动成为测试前提。先检查空状态，再在测试里显式建立库存为零的书。命名路由也能通过 reverse 在 Python 中解析。测试失败时先分清是路径匹配、数据库状态还是模板内容不符。

## 扩展练习

新增 `/?available=1` 只显示可借图书。没有参数时显示全部，库存 0 的书仍能直接打开详情页。

<details>
<summary>验收与提示</summary>

在 index 中判断 `request.GET.get("available") == "1"`，仅在该分支令 `items = items.filter(stock__gt=0)`。查询集可以继续组合，迭代时才通常触发取数。测试中各造一条零库存和正库存记录，比较带参和无参响应，并断言零库存详情仍为 200。别直接用布尔转换判断字符串 "0"。

</details>

[第一个视图](https://docs.djangoproject.com/en/5.2/intro/tutorial01/) · [模型与迁移](https://docs.djangoproject.com/en/5.2/intro/tutorial02/) · [Django 测试](https://docs.djangoproject.com/en/5.2/topics/testing/overview/)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0501"></a>

### Python Web 框架

同一请求要经过 URL 匹配、输入校验、业务处理与响应生成。分别在 Django、Flask 和 FastAPI 找到对应位置。

<details>
<summary>核对做法与结果</summary>

列一行代码或文件定位每一步。Django 查 URLconf 与视图，Flask 查路由装饰器与 request，FastAPI 查路径参数和 Pydantic 模型。用相同缺失编号比较状态码。

[回看讲解](#learn-b0501)

</details>

<a id="try-b0502"></a>

### Django

给 Django 列表新增只看可借选项，确保过滤不会让真实的详情链接失效。

<details>
<summary>核对做法与结果</summary>

读取 request.GET，在 QuerySet 上加 stock__gt=0。使用命名 URL 与模板生成链接。测试有货与无货两条数据，过滤后列表只显示前者，合法详情仍能单独访问。

[回看讲解](#learn-b0502)

</details>

---

[← 上一章](../02-cli/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-flask/README.md)
