# Perl 变量前的 $、@、% 怎样带你读懂一份借阅报表

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-cli/README.md)　·　[独立练习](../practice/02-cli/README.md#try-b0110)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[保存、修改和重新打开第一个网页](basics/files.md)

**需要时回看**　[Python](python.md)

同样一份借阅文件里，编号 101 出现两次，数量是 2 和 3。想看到 `101 5`。Perl 很适合通过这类逐行处理的任务理解变量、文本和模式匹配。先不用网页，也不用数据库。这里使用 Perl 5。

在 `practice/02-cli` 的练习副本里打开终端，执行 `perl -v` 检查解释器。先找出 loans.tsv。它的第一行是列名，两个字段之间有一个真正的 Tab 制表符。

## 先从三个符号看数据形状

新建 `first.pl`，执行 `perl first.pl`。

```perl
use strict;
use warnings;
my $id = 101;
my @quantities = (2, 3);
my %totals;

for my $qty (@quantities) {
    $totals{$id} += $qty;
    print "$id $totals{$id}\n";
}
```

前两行让 Perl 帮忙检查一些容易写错的地方，并显示警告。`my` 声明只在相应范围内使用的变量。变量名前的符号告诉你这次要使用哪种形态。

| 写法 | 这次表示什么 | 在本例中 |
| --- | --- | --- |
| `$id` | 一个值，叫标量 | 书号 101 |
| `@quantities` | 有顺序的一组值，叫数组 | 2 和 3 |
| `%totals` | 按键找到对应值的集合，叫哈希 | 以书号为键，存累计数量 |
| `$totals{$id}` | 按键从哈希里取一个值 | 101 的合计 |
| `$quantities[0]` | 按位置从数组取一个值 | 第一笔的 2 |

注意最后两项都只取一个值，所以前缀变成美元符号。用于选择哈希键的是花括号，用于数组下标的是方括号。`+=` 表示把右边加到已有数字上。在这里首次累加时从 0 起算。结果先打印 101 2，再打印 101 5。双引号允许在字符串中放入变量和表示换行的 `\n`。

## 把两列从文件里拆出来

新建 `read.pl`，输入下方内容，执行 `perl read.pl loans.tsv`。

```perl
use strict;
use warnings;
my $file = shift @ARGV or die "need a file\n";
open my $in, '<:encoding(UTF-8)', $file or die "open: $!\n";
my $header = <$in>;
my %sum;

while (my $line = <$in>) {
    $line =~ s/\r?\n$//;
    my ($id, $qty) = split /\t/, $line, -1;
    die "missing field at $.\n" unless defined $qty;
    $sum{$id} += $qty;
}

close $in or die "close: $!\n";
for my $id (sort { $a <=> $b } keys %sum) {
    print "$id\t$sum{$id}\n";
}
```

`@ARGV` 按顺序装着脚本名后面的命令行参数。shift 取走第一项，此处得到 loans.tsv。`or die` 在前面没有得到期望的真值时报告错误并停止。open 打开文件，< 表示读，encoding 指出按 UTF-8 解码，`$in` 是接下来用于读该文件的句柄。$! 在这里能带出系统报告的文件错误。

第一次 `<$in>` 读取表头。while 的条件每次尝试读下一行，读到结尾时结束。`=~` 让右边的模式操作作用在左边的字符串上。`s/\r?\n$//` 的 s 表示替换。它找行末可能有的回车加换行，替换成空文字，便于兼容常见换行方式。这里末尾的 $ 在模式中表示行尾，和变量名前的美元符号位于不同语法位置。

`split /\t/, $line, -1` 按制表符拆分，最后的 -1 要求保留尾部空字段。左边小括号里的两个变量依次接收两项。`unless defined $qty` 在没有取得这个字段时才让前面的 die 生效。已定义的字符串 0 也应参与统计。这个入门版先假定输入基本规整，空字符串或多余列还没有被严格拒绝。

## 读懂配套版为什么换成一行模式

报告程序 report.pl 要先确认格式。关键两行如下。

```perl
my ($id, $qty) = $line =~ /\A([1-9][0-9]{0,7})\t([0-9]{1,6})\z/;
die "bad row $.\n" unless defined $qty;
```

`\A` 与 `\z` 把匹配限定在整段文字的开始和结束。第一对圆括号捕获书号，首位 1 到 9，后面再有 0 到 7 位数字。`\t` 要求真正的制表符。第二组捕获 1 到 6 位数字，允许 0。匹配成功时，两个捕获结果按顺序交给左侧变量。`$.` 是最近读取的输入行号。出错时可以定位到文件中的那一行。

输出时 `keys %sum` 取所有书号，`sort { $a <=> $b }` 用数值比较来排序。把 `9` 号书加到文件后面就能看出区别。数字 9 应排在 101 之前，按文字排序却可能得到完全不同的位置。

<details>
<summary>改错题　把判断写成 unless $qty，为什么合法的 0 本也会报错？</summary>

在这里，字符串 "0" 作为条件会被当作假。defined 关心变量是否有定义。只要前面的完整匹配已经确保数量由数字组成，使用 defined 可以把合法零和未匹配区分开。用原版运行 `perl report.pl loans.tsv` 应得到 101 对应 5、102 对应 1。再将一行的数量改成负数验证拒绝分支。

</details>

[Perl 入门](https://perldoc.perl.org/perlintro)　·　[循环和条件](https://perldoc.perl.org/perlsyn)　·　[split](https://perldoc.perl.org/functions/split)　·　[正则表达式](https://perldoc.perl.org/perlre)

## 换个情况，自己判断

Perl 已有 my @titles = ("Web", "Go")。只想打印第二个标题，表达式怎么写？

- **A**　$titles&#91;2&#93;
- **B**　$titles{"Go"}
- **C**　$titles&#91;1&#93;

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 位置从 0 开始。读取一个成员得到标量，所以在这一项前写美元符号。

**如果你选了 A**　这是第三个位置，当前数组只有两项。

**如果你选了 B**　花括号是按哈希键取值的读法，此处给出的是有序数组。

</details>

---

**继续动手**　[Perl 与 Python 核对借阅流水](../practice/02-cli/README.md)　·　[独立完成一道变式](../practice/02-cli/README.md#try-b0110)

**原始资料**　[perldoc.perl.org](https://perldoc.perl.org/perlrun)

[← Python](python.md)　·　[专题目录](README.md)　·　[Python Web 框架 →](python-web.md)
