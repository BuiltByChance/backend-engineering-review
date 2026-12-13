# Go 从一份库存表写到能同时处理借书请求的服务器

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/06-go/README.md)　·　[独立练习](../practice/06-go/README.md#try-b0505)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[Python Web 框架](python-web.md)

第一次读 Go，先解决三个小问题。`:=` 为什么能创建变量？书号找不到为什么也会读出 0？两个人同时借最后一本，怎样保证只有一个人拿到？最后回到项目，看一条 HTTP 请求怎样进入同一套库存逻辑。

## 把读库存写成一个可执行文件

安装 Go 1.22 或更高版本，在终端检查 `go version`。新建一个空目录，里面新建 `main.go`，保存为 UTF-8。运行 `go run main.go`，Go 会编译这份源代码并运行产生的程序。首次编译标准库可能需要稍等。

```go
package main

import "fmt"

func main() {
    books := map[string]int{"1": 2, "2": 0}
    for _, id := range []string{"1", "2", "9"} {
        n, found := books[id]
        fmt.Println(id, n, found)
    }
}
```

输出应该依次是 `1 2 true`、`2 0 true`、`9 0 false`。先按顺序读一遍语法。

1. package 指定当前文件属于哪个包。可以把包理解为组织一组相关代码的单位。名为 main 的包加上里面的 main 函数，组成这里的可执行程序入口。
2. import 导入名为 fmt 的标准库包。`fmt.Println(…)` 调用该包里可以从外部使用的打印函数。Go 的名字以大写字母开头时可从其他包访问，具体还要看它声明的位置。
3. func 开始定义函数，圆括号放参数，大括号包括这个函数要执行的语句。`:=` 在函数内声明并设置变量，编译器根据右边推断类型。以后单纯给同一变量重新赋值用 `=`。
4. `map[string]int` 表示用字符串作键、整数作值的映射。后面的花括号提供初始内容。`"1": 2` 表示书号是文字 1，库存是整数 2。`[]string{…}` 是按顺序放着三个字符串的切片。
5. range 在这里逐个给出位置和书号。下划线表示不需要位置，id 接住书号。`n, found := books[id]` 一次接两个结果，第一项是库存，第二项说明这个键是否存在。数字类型的零值是 0，所以光看 n 没法分清「借完」和「从未收录」。

尝试把 `"2"` 替换成数字 `2` 作为查询键会得到类型错误。Go 编译时检查键的类型。保存后运行 `go fmt main.go`，还可以让工具统一代码排版。

## 把库存和能做的操作放在一起

将 main.go 全部替换为下方代码，重新运行。现在同一本书被连续借三次，每次固定借 1 本。

```go
package main

import (
    "fmt"
    "sync"
)

type Shelf struct {
    mu    sync.Mutex
    stock map[string]int
}

func (s *Shelf) borrow(id string) (int, string) {
    s.mu.Lock()
    defer s.mu.Unlock()
    n, ok := s.stock[id]
    if !ok {
        return 0, "找不到"
    }
    if n == 0 {
        return 0, "已借完"
    }
    n--
    s.stock[id] = n
    return n, "成功"
}

func main() {
    shelf := &Shelf{stock: map[string]int{"1": 2}}
    for i := 0; i < 3; i++ {
        left, result := shelf.borrow("1")
        fmt.Println(i+1, left, result)
    }
}
```

`type Shelf struct` 定义一种结构体，把一组有关的字段放在一起。Go 里名字在类型前面。`mu sync.Mutex` 读作「字段 mu，类型是 sync 包里的互斥锁 Mutex」。stock 的类型就是刚才那张映射。创建 Shelf 时只填写了 stock，互斥锁初始的零值就能使用。

`&Shelf{…}` 创建这个结构体并取得指向它的指针。`func (s *Shelf) borrow` 的第一对括号称为接收者，表示这是属于 *Shelf 的方法。调用 `shelf.borrow("1")` 时，s 指向刚才创建的那一份书架。星号在这里说明类型是指针。这样能让操作共用一把锁，不把已经使用过的锁按值复制。第二对括号声明书号参数，最后一对说明传回一个整数和一个字符串。

`!ok` 表示把真假反过来。`==` 比较相等。`n--` 让局部整数少 1，接着必须执行 `s.stock[id] = n`，才能把这个新值写回库存表。最后那个循环由初值、继续条件和每轮结束的动作组成，i 分别为 0、1、2。输出为第 1 次余 1 成功，第 2 次余 0 成功，第 3 次余 0 已借完。

**先做一次故障实验。** 临时去掉写回 s.stock 的一行。三次都会从 2 开始计算，三次都打印成功且余 1。恢复这一行。这个实验说明计算结果和保存结果是两步。

## 为什么需要锁住一整段

假设开始只剩一本，两次请求的步骤可能交错。A 读 1，B 读 1，A 算出 0 并写入，B 也写入 0。最后库存看似对了，却同时发出去两本。若只保护最后写回那一行，第二次读取仍有机会提前拿到旧数。

`Lock()` 取得互斥锁。所有遵守同一把锁的调用必须排队进入这一段。`defer s.mu.Unlock()` 表示在这个函数返回时执行解锁，包括中途 return 的分支。读、判断和写回共同受到保护。上一段循环本身按顺序运行。真正的并发来自下面的服务和测试。

## 从 main.go 接到浏览器

进入配套 `practice/06-go`。这里已有 go.mod 和完整 main.go，无须复制上面的程序进来。运行 `go test -count=10 ./...` 后再执行 `go run .`。前者从当前模块所选包运行测试十遍，后者启动当前目录的程序。浏览器访问 `http://127.0.0.1:8386/books/1`，能看到库存为 2。

用另一个终端运行 `curl -i -X POST http://127.0.0.1:8386/books/1/borrow` 三次。Windows PowerShell 可明确写 curl.exe。-i 要求显示响应头，-X POST 指定请求方法。预期分别为 200 余 1、200 余 0、409 余 0。

按下列次序读项目文件。

| 位置 | 这一站负责什么 |
| --- | --- |
| main | http.Server 保存监听地址、请求处理器和超时限制，ListenAndServe 开始接收请求 |
| routes | 只创建一次书架。ServeMux 是按方法与路径分派请求的处理器，两个地址都用同一份书架 |
| handle | r 是进入的请求指针，`r.PathValue("id")` 取得路径中的书号，w 用来写出响应 |
| 解锁之前 | 通过一把锁保护读写，保存要回给这位读者的 n 和状态码 |
| 解锁之后 | 设置响应类型，写状态，再把一张小映射编码为 JSON。慢速网络发送不会一直占着库存锁 |

看 main_test.go。`go func() { … }()` 把一个立即调用的函数交给 Go 并发运行，这样的执行单位叫 goroutine。`make(chan int, 20)` 创建可缓冲 20 个整数的通道。每个请求用 `results <- w.Code` 发送结果，主测试用 `<-results` 逐个接收。它不假设谁先完成，只验证 20 次里正好 2 次成功、18 次冲突，最后读取为 0。httptest 在进程内模拟请求，真实端口的检查由前面的 curl 完成。

这个锁只能保护同一进程中共享它的代码。如果启动两份相互独立的程序，每份都有库存 2 和自己的锁，总共仍可能同意四次借阅。

<details>
<summary>改写练习　把起始值改成 3，20 次各借一本，测试里哪几处要变？</summary>

在 routes 里改书号 "1" 的初值，测试里把 `counts[200] != 2` 改为 `counts[200] != 3`，把 `counts[409] != 18` 改为 `counts[409] != 17`。`!=` 表示不等，`||` 表示任一项为真就报告失败。总请求数和最终余量不变。先只改实现、看旧测试怎样失败，再调整预期，运行 `go test -count=10 ./...`。

</details>

[Go 安装与第一个程序](https://go.dev/doc/tutorial/getting-started)　·　[映射与第二个返回值](https://go.dev/tour/moretypes/22)　·　[指针接收者](https://go.dev/tour/methods/4)　·　[Mutex](https://pkg.go.dev/sync#Mutex)　·　[httptest](https://pkg.go.dev/net/http/httptest)

## 换个情况，自己判断

Go 服务剩最后一本书，两次请求同时到达。只分别给“读取库存”和“写回库存”加锁，中间松开，会有什么风险？

- **A**　读写各锁一次就一定能保证完整业务不超借
- **B**　两边都可能先读到 1，随后都答复借阅成功
- **C**　只要最终库存数字是 0，就证明只借出了一本

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 判断和扣减需要作为共同的临界操作协调。单独保护读写还会留下两次操作中间的空隙。

**如果你选了 A**　每次访问都互斥，不等于整个检查和改动过程不可交错。

**如果你选了 C**　两个请求可能都把 1 改成 0。还要核对成功记录总数。

</details>

---

**继续动手**　[Go 用标准库写服务，验证 20 次并发借阅](../practice/06-go/README.md)　·　[独立完成一道变式](../practice/06-go/README.md#try-b0505)

**原始资料**　[pkg.go.dev](https://pkg.go.dev/net/http)　·　[go.dev](https://go.dev/doc/articles/race_detector)

[← 端到端测试](e2e-testing.md)　·　[专题目录](README.md)
