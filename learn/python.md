# Python 从一行 print 写到能读文件的借阅统计

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-cli/README.md)　·　[独立练习](../practice/02-cli/README.md#try-b0111)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)

任务很小。书号 101 先借出 2 本，又借出 3 本。102 借出 1 本，随后还有一条数量 0 的记录。希望输出 101 共 5 本，102 共 1 本。要让 Python 完成它，先教程序怎么记数字、找同一本书、连续做四次相同的事。

Python 解释器是读取并运行 Python 代码的程序。先装好 Python 3，终端中运行 `python --version`。有的系统用 python3，Windows 也可能用 py -3。下面将在 `practice/02-cli` 的练习副本新建文件，保留原有 report.py 作为最后的完整对照。

## 第一个文件，一行一行运行

新建 `first.py`，输入下面内容，保存后在这个目录里运行 `python first.py`。

```python
book = 101
total = 0
total = total + 2
print(book, total)
total = total + 3
print(book, total)
```

book、total 都是自己取的名字。代码里的单等号表示赋值，先算右边，再让左边的名字指向这次结果。第三行右边的 total 还是 0，0 加 2，左边的 total 现在是 2。print 是显示结果的函数，小括号里用逗号隔开要交给它的两项。终端会分两行显示 101 2 和 101 5。

将第二行改成 `total = "0"`，试着运行。引号使它成为文字，文字和整数不能这样直接相加。读报错时先找最下面的 TypeError 以及指向自己文件的行号。改回数字 0。

## 多本书不能共用一个合计

另建 `many.py`。

```python
rows = [(101, 2), (102, 1), (101, 3), (102, 0)]
totals = {}

for book, qty in rows:
    before = totals.get(book, 0)
    totals[book] = before + qty
    print(book, before, qty, totals[book])

print(totals)
```

方括号把四条数据放进有顺序的列表。每对圆括号把书号和本数组织成一组，叫元组。`{}` 创建空字典。字典把一个键对应到一个值，本例用书号作为键，累计数量作为值。

for 从列表中取一项，把其中的两个数字依次交给 book 和 qty。行尾冒号表示后面有一组跟它一起工作的语句。向右缩进的三行在每一轮都执行。最后一个 print 退回原位，所以只在整个循环完成后执行一次。

| 本轮 | book | 原来记着几本 | 本次 qty | 执行后 totals |
| ---: | ---: | ---: | ---: | --- |
| 1 | 101 | 没出现过，用 0 | 2 | `{101: 2}` |
| 2 | 102 | 没出现过，用 0 | 1 | `{101: 2, 102: 1}` |
| 3 | 101 | 2 | 3 | `{101: 5, 102: 1}` |
| 4 | 102 | 1 | 0 | `{101: 5, 102: 1}` |

`totals.get(book, 0)` 读某本书当前的值，找不到时提供默认数字 0。`totals[book] = …` 向这本书对应的位置写入新值。试着把 `totals = {}` 挪进循环开头。每轮都清空记忆，最后只剩最后一本的这一次。把它移回循环外。

## 把来源换成文件，做成函数

打开原来的 loans.tsv。第一行是字段名，下面每行由一个 Tab 制表符分开。编辑器里看到一段空白，不一定是几个空格。新建 `summary.py`。

```python
def report(filename):
    totals = {}
    with open(filename, encoding="utf-8") as source:
        header = source.readline().rstrip("\n")
        if header != "book_id\tquantity":
            raise ValueError("表头不对")
        for number, line in enumerate(source, 2):
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 2:
                raise ValueError(f"第 {number} 行列数不对")
            book = int(fields[0])
            qty = int(fields[1])
            if book <= 0 or qty < 0:
                raise ValueError(f"第 {number} 行数值不对")
            totals[book] = totals.get(book, 0) + qty
    return totals

if __name__ == "__main__":
    result = report("loans.tsv")
    for book in sorted(result):
        print(book, result[book], sep="\t")
```

运行 `python summary.py`。先读末尾几行。`if __name__ == "__main__"` 表示把这份文件直接当作入口运行时才做后面的演示。如果别的测试文件写 `from summary import report`，它就能只取函数。双等号比较是否相等。

`def report(filename)` 把统计步骤定义成函数。传进来的文件名叫 filename。`with open(…) as source` 让 source 代表打开的文件，在缩进范围结束时自动关闭。readline 先取一行。`\n` 表示换行，`\t` 表示制表符。rstrip 去掉右边指定的换行，split 按制表符分成两项。列表从 0 开始编号，第一项是书号文本，第二项是数量文本，int 将它们换成整数。

`enumerate(source, 2)` 从文件剩下的第一条数据开始给行编号，因为表头已经读过，第一条数据位于文件第 2 行。!= 表示不相等。or 表示任一条件为真即可。raise 主动报告异常。f 前缀让字符串中的花括号可以插入行号。整份文件都处理完才 return 结果，最后按数字排序输出。sep 指定两项之间用一个制表符分开。

## 为什么配套的 report.py 还要多写几行

上面程序可以处理规整数据，int 也接受部分带空白、正负号或其他格式的输入。配套版要求列数、长度、允许的数字范围都符合指定格式。它先用 `re.fullmatch` 检查整行，再用 `map(int, …)` 统一转换。`defaultdict(int)` 为第一次访问的书号提供初始 0。`sys.argv[1]` 则让使用者通过命令行选择文件，所以要运行 `python report.py loans.tsv`。

<details>
<summary>自己改　想统计每本书发生了几笔记录，即使数量是 0 也算一笔，结果应是什么？</summary>

保留读取与验证，把更新行的末尾 `+ qty` 改成 `+ 1`。同一书号每出现一次就多一笔。101 和 102 都有两条记录，输出都是 2。要同时给出总本数和记录数，可以为两种含义分别保存字典，不要用同一个变量交替表达两件事。

</details>

[控制流程与函数](https://docs.python.org/3/tutorial/controlflow.html)　·　[列表与字典](https://docs.python.org/3/tutorial/datastructures.html)　·　[文件与输入输出](https://docs.python.org/3/tutorial/inputoutput.html)

## 换个情况，自己判断

Python 把文件中的 "2" 和 "3" 直接相加，为什么看不到预期的五本？

- **A**　把文件后缀从 txt 换成 csv 就会自动得到整数
- **B**　只需要在结果外再加一对双引号
- **C**　两项都是字符串，应验证内容并转成整数后再加

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 两个字符串的加法是连接，得到 "23"。先做 int 转换，再求和才是数量运算。

**如果你选了 A**　普通文本切分得到的字段仍可能是字符串，类型取决于读取和转换方式。

**如果你选了 B**　多一层文字表示不会把连接变成加法。

</details>

---

**继续动手**　[Perl 与 Python 核对借阅流水](../practice/02-cli/README.md)　·　[独立完成一道变式](../practice/02-cli/README.md#try-b0111)

**原始资料**　[docs.python.org](https://docs.python.org/3/tutorial/modules.html)

[← WAMP](wamp.md)　·　[专题目录](README.md)　·　[Perl →](perl.md)
