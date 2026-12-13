# 02　Perl 与 Python 核对借阅流水

[← 上一章](../01-stack/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-django/README.md)

**验收目标**　从参数取得文件，逐行解析、按书号聚合，在格式错误时拒绝给出不完整的统计。

**实测**　Perl 5 和 Python 3。比较两个脚本的标准输出、数值排序、坏行位置与错误退出

<details>
<summary>本章文件 · 3 份</summary>

- [loans.tsv](loans.tsv)
- [report.pl](report.pl)
- [report.py](report.py)

</details>

<a id="learn-b0110"></a><a id="learn-b0111"></a>

**先读懂这一步**　[Perl](../../learn/perl.md)　·　[Python](../../learn/python.md)

<details>
<summary>先修回顾与原始资料 · Perl / Python</summary>

**Perl**　Perl 是通用脚本语言，常用于处理文本和维护早期 Web 应用。命令行选项 `-n` 可以为输入逐行建立循环，`-e` 指定待执行的代码。

[perldoc.perl.org](https://perldoc.perl.org/perlrun)　·　[独立练习](#try-b0110)

**Python**　Python 用模块组织可复用函数和类型。把业务计算写进独立模块，可供 Web 请求处理器和定时任务共同调用。

[docs.python.org](https://docs.python.org/3/tutorial/modules.html)　·　[独立练习](#try-b0111)

</details>

一条借阅包含正整数书号和非负数量，用一个制表符分隔。练习文件使用 UTF-8 无 BOM，数量最多 6 位，书号最多 8 位。每条记录都计数，真实系统还要确认重放记录是否需要去重。

**[loans.tsv](loans.tsv)**

```tsv
book_id	quantity
101	2
102	1
101	3
102	0
```

```sh
perl -v
python --version
perl report.pl loans.tsv
python report.py loans.tsv
```

应有两行。书号 101 共 5 本，102 共 1 本。0 表示合法的零次变化。两个实现都先验证输入全部有效，再输出，避免错误发生在末尾时，前面部分统计已经被下游当作完整结果消费。

## 从 Perl 理解上下文、引用与排序

**[report.pl](report.pl)**

```pl
use strict;
use warnings;
my $filename = shift @ARGV or die "usage: perl report.pl FILE\n";
open my $input, '<:encoding(UTF-8)', $filename or die "open: $!\n";
my $header = <$input>;
die "header\n" unless defined $header && $header =~ /^book_id\tquantity\r?\n?$/;
my %totals;
while (my $line = <$input>) {
    $line =~ s/\r?\n$//;
    my ($id, $qty) = $line =~ /\A([1-9][0-9]{0,7})\t([0-9]{1,6})\z/;
    die "bad row $.\n" unless defined $qty;
    $totals{$id} += $qty;
}
close $input or die "close: $!\n";
for my $id (sort { $a <=> $b } keys %totals) {
    print "$id\t$totals{$id}\n";
}
```

shift 从 @ARGV 中取一个参数，三参数 open 把文件模式和路径分开。`<$input>` 在这里每次读取一行。正则用两个捕获组取得字段。在列表上下文中把结果赋给两个标量。`defined $qty` 允许字符串 0。%totals 是哈希，访问单个值用 `$totals{$id}`。排序块中的数值比较运算符让 9 排在 101 之前。die 让进程以错误状态结束，并报告出错行号。

## 把同一输入变成可导入的 Python 函数

**[report.py](report.py)**

```python
import re
import sys
from collections import defaultdict
from pathlib import Path

def report(path):
    totals = defaultdict(int)
    with Path(path).open(encoding="utf-8") as source:
        if source.readline().rstrip("\n") != "book_id\tquantity":
            raise ValueError("header")
        for number, line in enumerate(source, 2):
            row = re.fullmatch(r"([1-9][0-9]{0,7})\t([0-9]{1,6})", line.rstrip("\n"))
            if not row:
                raise ValueError(f"bad row {number}")
            key, qty = map(int, row.groups())
            totals[key] += qty
    return totals

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python report.py FILE")
    for key, value in sorted(report(sys.argv[1]).items()):
        print(key, value, sep="\t")
```

with 管理文件生命周期，enumerate 从第 2 行开始保留文件位置。fullmatch 要求整行符合约定，避免忽略多余列。map 只在格式通过后转整数。defaultdict(int) 让首次出现的书号从 0 累加。`if __name__ == "__main__"` 隔开入口和函数，因此测试代码可以直接导入 report。

## 自己制造两个边界

给文件副本末尾加一行书号 9 和数量 0，确认它排在 101 前。再在第 3 行把数量改成 -1。比较两个程序的标准输出、标准错误和进程状态。Bash 用 `echo $?`，PowerShell 用 `$LASTEXITCODE`，紧跟在被测命令后执行。

<details>
<summary>判断标准和新需求</summary>

合法副本第一行应为 9、0。坏文件两个程序均非零退出，错误信息指向第 3 行，标准输出不应有统计。若要报告不止一个错误，可以把行号收集到列表，读完优先输出错误并退出。若允许退还负数，先改变数据契约并测试总数能否为负，不能只删掉验证。按行读取节省原始文件内存，但哈希仍随不同书号数量增长。

</details>

[Perl 入门](https://perldoc.perl.org/perlintro) · [Perl open](https://perldoc.perl.org/functions/open) · [Python 文件](https://docs.python.org/3/tutorial/inputoutput.html) · [defaultdict](https://docs.python.org/3/library/collections.html#collections.defaultdict)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0110"></a>

### Perl

向 loans.tsv 追加一条 102、数量 4 的有效记录，再添加一条缺少数量的记录。

<details>
<summary>核对做法与结果</summary>

第一轮按书号聚合得到 101 为 5、102 为 5。第二轮应以非零退出，不能输出半份汇总。用 defined 判断是否存在，数量为 0 仍是合法输入。

[回看讲解](#learn-b0110)

</details>

<a id="try-b0111"></a>

### Python

将 Python 汇总函数从另一个文件导入，分别给它空数据、重复书号和坏行。

<details>
<summary>核对做法与结果</summary>

导入不能自动处理命令行参数。让函数负责聚合，入口负责参数与退出状态。对有效输入和 Perl 的排序结果逐行比较，错误输入应能指出问题所在。

[回看讲解](#learn-b0111)

</details>

---

[← 上一章](../01-stack/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-django/README.md)
