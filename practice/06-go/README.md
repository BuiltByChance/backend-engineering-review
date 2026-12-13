# 06　Go 用标准库写服务，验证 20 次并发借阅

[← 上一章](../05-fastapi/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-06)

**验收目标**　从模块、结构体和 Handler 写到并发验证，保证单进程内两本库存只会发放两次。

**实测**　Go 1.27，运行 httptest 并发用例和本机 HTTP 请求。竞态检测命令供具备工具链的环境使用

<details>
<summary>本章文件 · 3 份</summary>

- [go.mod](go.mod)
- [main.go](main.go)
- [main_test.go](main_test.go)

</details>

<a id="learn-b0505"></a>

**先读懂这一步**　[Go 语言](../../learn/go.md)

<details>
<summary>先修回顾与原始资料 · Go 语言</summary>

**Go 语言（Golang）**　静态类型的编译型语言。标准库 `net/http` 定义了处理器接口，函数可以接收响应写入器与请求对象，完成路由处理和响应输出。

[pkg.go.dev](https://pkg.go.dev/net/http)　·　[go.dev](https://go.dev/doc/articles/race_detector)　·　[独立练习](#try-b0505)

</details>

使用 Go 1.22 以上，示例仅依赖标准库。`go.mod` 指定模块路径和语言版本，main 包中的 main 函数是程序入口。在本目录执行下列命令，前两个应成功，最后一个会保持运行。

```sh
go test -count=10 ./...
go vet ./...
go run .
```

另开终端执行下列请求。POST 每次固定借 1 本，无请求体。连续发送三次，前两次响应 200，stock 为 1、0，第三次 409，stock 仍为 0。书号 9 返回 404。

```sh
curl -i http://127.0.0.1:8386/books/1
curl -i -X POST http://127.0.0.1:8386/books/1/borrow
curl -i http://127.0.0.1:8386/books/9
```

**[main.go](main.go)**

```go
package main

import (
	"encoding/json"
	"log"
	"net/http"
	"sync"
	"time"
)

type Shelf struct {
	mu    sync.Mutex
	stock map[string]int
}

func (s *Shelf) handle(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	s.mu.Lock()
	n, found := s.stock[id]
	status := http.StatusOK
	if !found {
		status = http.StatusNotFound
	} else if r.Method == http.MethodPost {
		if n == 0 {
			status = http.StatusConflict
		} else {
			n--
			s.stock[id] = n
		}
	}
	s.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	if !found {
		_ = json.NewEncoder(w).Encode(map[string]string{"error": "unknown book"})
		return
	}
	_ = json.NewEncoder(w).Encode(map[string]int{"stock": n})
}

func routes() http.Handler {
	s := &Shelf{stock: map[string]int{"1": 2, "2": 0}}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /books/{id}", s.handle)
	mux.HandleFunc("POST /books/{id}/borrow", s.handle)
	return mux
}

func main() {
	server := http.Server{
		Addr:              "127.0.0.1:8386",
		Handler:           routes(),
		ReadHeaderTimeout: 4 * time.Second,
		WriteTimeout:      5 * time.Second,
	}
	log.Fatal(server.ListenAndServe())
}
```

## 顺着一条请求读 Go

- Shelf 把互斥锁和 map 放在一起。方法接收者是 *Shelf 指针，所有请求共享一个实例，避免复制已使用的锁。大写开头的标识符可从其他包访问，小写字段留在包内。
- ServeMux 在 1.22 起支持这里使用的方法与路径模式。URL 中的 id 通过 PathValue 读为字符串。map 的第二个返回值区分「没有这本」和「这本还剩 0」。
- net/http 可同时处理请求。读取、判断、扣减和取得响应快照都在一次临界区内。复制 n 后解锁再写响应，避免把慢客户端的网络等待算进持锁时间。响应头必须在 WriteHeader 前写入。示例省略了网络写失败的日志，真实服务还应处理取消、关闭和连接超时。
- 这里只有一个进程一份 map。多个副本各有锁和库存。若需要跨进程保证，就要把校验与扣减移到共享的原子写入处。

## 并发结果怎样收集

**[main_test.go](main_test.go)**

```go
package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestBorrow(t *testing.T) {
	h := routes()
	results := make(chan int, 20)
	for i := 0; i < 20; i++ {
		go func() {
			w := httptest.NewRecorder()
			h.ServeHTTP(w, httptest.NewRequest(http.MethodPost, "/books/1/borrow", nil))
			results <- w.Code
		}()
	}
	counts := map[int]int{}
	for i := 0; i < 20; i++ {
		counts[<-results]++
	}
	if counts[200] != 2 || counts[409] != 18 {
		t.Fatal(counts)
	}
	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/books/1", nil))
	if w.Code != 200 || strings.TrimSpace(w.Body.String()) != `{"stock":0}` {
		t.Fatalf("status=%d body=%s", w.Code, w.Body.String())
	}
}

func TestMissing(t *testing.T) {
	w := httptest.NewRecorder()
	routes().ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/books/99", nil))
	if w.Code != 404 {
		t.Fatal(w.Code)
	}
}
```

NewRequest 创建模拟服务端请求，Recorder 记录响应，ServeHTTP 让路由与方法匹配也参与测试。每个 goroutine 拥有自己的 Recorder，只通过 channel 交回状态码。主测试收到 20 条结果再汇总，不依赖谁先完成。启用支持平台的 cgo 与编译器后可另跑 `go test -race ./...`。一次通过只覆盖执行到的路径。

## 自己改

把每次借阅从固定 1 本改为显式数量 1 至 3 本。20 个请求每次都借 2 本时应该出现几次成功？

<details>
<summary>验收</summary>

从请求体解码结构体并在拿锁前验证类型、范围与额外内容。把判断改成 n 小于 count 时冲突，否则一次扣减 count。初始 2 本时恰有 1 次成功、19 次 409，库存为 0。增加混合数量后，不应写死先后顺序，检查成功借出总和加最终库存等于初始库存，且没有负值。

</details>

[模块入门](https://go.dev/doc/tutorial/create-module) · [net/http](https://pkg.go.dev/net/http) · [httptest](https://pkg.go.dev/net/http/httptest) · [互斥锁](https://pkg.go.dev/sync#Mutex) · [竞态检测](https://go.dev/doc/articles/race_detector)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0505"></a>

### Go 语言（Golang）

把 Go 的并发测试从 20 个请求改成 50 个，库存仍是两本。

<details>
<summary>核对做法与结果</summary>

同步调整启动数量与结果接收数量，汇总响应码。期望 2 次 200、48 次 409，最终 GET 为 0。运行 go test，在支持竞态检测器的环境补跑 -race。互斥锁只覆盖同一进程。

[回看讲解](#learn-b0505)

</details>

---

[← 上一章](../05-fastapi/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-06)
