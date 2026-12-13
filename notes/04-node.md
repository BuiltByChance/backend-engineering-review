# 04　Node.js Web 框架与实时事件

[← 上一章](03-spring.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-04)　·　[下一章 →](05-python-go.md)

> 一个 Node.js 应用收到 HTTP 请求后，哪些步骤由运行时处理，哪些由框架和业务代码处理？

<a id="term-01"></a>

## Node.js Web 框架（Nodejs Web Framework）

**第一次学**　[Node.js Web 框架把普通函数接到了哪里](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/node-web.md)

**边做边看**　[10.01　Express、Koa 与 hapi 共用一份 HTTP 契约](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#learn-b0401)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#try-b0401)

Node.js 的 `node:http` 提供请求、响应和流等底层能力。框架在其上组织路由、中间件、参数解析、错误处理等重复工作。

**例子**　对 `GET /books/42`，框架可将路径匹配到查书函数并提取编号，函数再调用仓库，决定返回图书或缺失提示。

**辨析**　运行时、HTTP 框架、实时通信库解决的问题不同。需要接收普通请求时先看路由，持续推送则另看连接与事件语义。

**合上笔记想一想**　把 Express 换成 Koa 后，哪些基础能力依然由 Node.js 提供？

原始资料　[nodejs.org](https://nodejs.org/api/http.html) · [expressjs.com](https://expressjs.com/en/guide/using-middleware.html)

<a id="term-02"></a>

## Express.js

**第一次学**　[Express 一条请求怎样依次经过 use、get 和 json](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/express.md)

**边做边看**　[10.01　Express、Koa 与 hapi 共用一份 HTTP 契约](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#learn-b0402)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#try-b0402)

按注册顺序组织中间件和路由。匹配的处理函数可以修改请求、结束响应，或调用 `next()` 把控制权交给后面的处理逻辑。

**例子**　把日志中间件注册在图书路由之前。它写完请求记录后调用 `next()`，后面的路由再用 `res.json(book)` 返回结果。

**辨析**　没有发送响应也没有继续传递的分支会让请求挂起。发送响应后仍继续进入其他写响应的处理器，又可能造成重复写入。

**合上笔记想一想**　服务端打印了请求日志，后续路由却没有执行，首先要检查日志中间件的哪个分支？

原始资料　[expressjs.com](https://expressjs.com/en/guide/using-middleware.html)

<a id="term-03"></a>

## Koa.js

**第一次学**　[Koa 的 await next() 为什么能让外层代码最后执行](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/koa.md)

**边做边看**　[10.01　Express、Koa 与 hapi 共用一份 HTTP 契约](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#learn-b0403)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#try-b0403)

中间件通过 `ctx` 访问请求与响应。外层执行 `await next()` 把控制权交给内层，待下游完成后从等待点继续执行。

**例子**　外层先记录起点，内层查询书目并赋值给 `ctx.body`，随后外层计算耗时。正常顺序为外层进入、内层完成、外层退出。

**辨析**　漏掉 `await` 或等价的等待逻辑，外层就可能在数据库返回前计算耗时。还需考虑异常路径，可用 `finally` 记录。

**合上笔记想一想**　为什么把 `await next()` 换成直接调用 `next()`，计时结果可能突然变短？

原始资料　[koajs.com](https://koajs.com/)

<a id="term-04"></a>

## Meteor.js

**第一次学**　[Meteor 为什么另一个窗口没点按钮，库存文字却自动变了](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/meteor.md)

**边做边看**　[10.06　Meteor 由服务器发布数据，让两个客户端自动同步](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/06-meteor/README.md#learn-b0404)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/06-meteor/README.md#try-b0404)

全栈 JavaScript 框架。服务端可发布满足条件的一组文档，客户端订阅后通过本地集合读取数据，响应式视图可随数据变化而更新。

**例子**　发布函数只返回当前读者的有效借阅记录。另一终端办理归还后，已订阅页面中的有效借阅列表可随之变化。

**辨析**　界面隐藏字段时，数据可能已经传到客户端。发布端应先校验访问范围，并只发送需要的记录和字段。

**合上笔记想一想**　为什么不能先向所有客户端发布完整借阅表，再靠界面筛选个人记录？

原始资料　[docs.meteor.com](https://docs.meteor.com/tutorials/data-loading/data-loading)

<a id="term-05"></a>

## Socket.IO

**第一次学**　[Socket.IO 用两个窗口分清“这次借成了吗”和“现在还有几本”](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/socketio.md)

**边做边看**　[10.05　Socket.IO 两个窗口共享一本书的库存变化](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/05-socket/README.md#learn-b0405)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/05-socket/README.md#try-b0405)

在客户端和服务端之间提供双向事件通信，可使用 WebSocket 等传输方式，另有事件封装和重连逻辑。可与普通 HTTP 路由配合使用。

**例子**　服务端发出 `bookReturned` 事件，在线客户端更新可借数量。断线重连后再查询一次库存，校正断线期间遗漏的变化。

**辨析**　原生 WebSocket 客户端无法直接理解 Socket.IO 协议。默认投递语义也不保证所有错过的事件都会补发。

**合上笔记想一想**　页面显示已重新连接，为什么仍需主动核对当前库存？

原始资料　[socket.io · 1](https://socket.io/docs/v4/) · [socket.io · 2](https://socket.io/docs/v4/delivery-guarantees/)

<a id="term-06"></a>

## NestJS（Nest.js）

**第一次学**　[NestJS 从一条 GET 路由拆出控制器、提供者和模块](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/nestjs.md)

**边做边看**　[10.02　NestJS 把路径、数据转换与库存服务放进模块](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/02-nest/README.md#learn-b0406)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/02-nest/README.md#try-b0406)

通过模块组织控制器与提供者。控制器处理路由，服务和仓库等对象作为提供者注册，依赖注入机制负责把它们传给使用方。

**例子**　将 `LoansService` 加入模块的 `providers`，控制器通过构造器接收服务。测试时可以给同一依赖标识提供一个替代实现。

**辨析**　加上 `@Injectable()` 后仍需正确注册提供者。跨模块使用时，还要检查所属模块是否导出、消费模块是否导入。

**合上笔记想一想**　服务类已标注可注入，为什么另一个模块的控制器仍可能无法得到它？

原始资料　[docs.nestjs.com · 1](https://docs.nestjs.com/providers) · [docs.nestjs.com · 2](https://docs.nestjs.com/modules)

<a id="term-07"></a>

## Sails.js

**第一次学**　[Sails.js 从 config 路由追到对应文件，自己再添一个动作](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/sails.md)

**边做边看**　[10.03　Sails 用显式路由把请求送入独立 Action](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/03-sails/README.md#learn-b0407)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/03-sails/README.md#try-b0407)

面向 Node.js 的 MVC 框架。蓝图机制能根据模型、控制器及配置提供常见资源操作的路由与处理逻辑，适合快速验证数据接口。

**例子**　按默认命名建立 `Book` 模型及对应控制器并启用 REST 蓝图后，`GET /book/42` 可调用内置的单条查询操作。

**辨析**　通用查询只了解模型和标识符。借阅资格、库存扣减与记录写入的先后关系需要专门实现，并检查哪些自动路由确实应开放。

**合上笔记想一想**　为何能自动生成图书查询接口，仍需手写“借出一本书”的处理逻辑？

原始资料　[sailsjs.com · 1](https://sailsjs.com/documentation/concepts/blueprints) · [sailsjs.com · 2](https://sailsjs.com/documentation/reference/blueprint-api/find-one)

<a id="term-08"></a>

## Total.js

**第一次学**　[Total.js 5 中的 install 和 show 分别什么时候运行](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/totaljs.md)

**边做边看**　[10.04　Total.js 在启动期安装路由，在请求期返回数据](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/04-total/README.md#learn-b0408)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/04-total/README.md#try-b0408)

基于 Node.js 的 JavaScript 框架，可组织 Web 服务并发起对外 HTTP 请求。第 5 版的 `RESTBuilder` 可以把取消信号传给正在执行的请求。

**例子**　查书时还要向外部服务读取封面简介。将同一任务的 `AbortSignal` 传给请求构建器，取消任务后就能停止本地等待并处理取消结果。

**辨析**　取消本地请求不保证远端没有收到请求。涉及写入时仍需明确远端结果，且旧版本示例应与所用框架版本核对。

**合上笔记想一想**　用户离开页面后取消了网络请求，能否据此推断远端一定没有处理它？

原始资料　[totaljs/framework5](https://github.com/totaljs/framework5)

<a id="term-09"></a>

## hapi（Hapi.js）

**第一次学**　[hapi 把一条路由写成对象，先不开端口也能测试](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/hapi.md)

**边做边看**　[10.01　Express、Koa 与 hapi 共用一份 HTTP 契约](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#learn-b0409)　·　[独立练习与参考解法](https://github.com/BuiltByChance/node-web-practice/blob/main/practice/01-handlers/README.md#try-b0409)

Node.js 服务框架，用包含 HTTP 方法、路径和处理函数的配置对象注册路由。路径参数、输入验证等选项可以和路由一起声明。

**例子**　注册 `GET /books/{id}` 后访问 `/books/42`，处理函数通过 `request.params.id` 取得路径参数，未转换时是字符串 `"42"`。

**辨析**　路径占位符只负责匹配。若业务只接受正整数，应增加明确的验证与转换规则，再去查询数据库。

**合上笔记想一想**　为什么路由能成功匹配 `/books/abc` 却不能说明这是有效的数字编号？

原始资料　[hapijs/hapi](https://github.com/hapijs/hapi/blob/master/API.md)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

给查询图书的处理器加一层计时。进入时记下时刻，完成后记录耗时。用 Koa 画出外层进入、查询执行、外层返回的顺序，再解释 Express 中间件若既不返回响应也不继续传递，为什么浏览器会持续等待。

</details>

[← 上一章](03-spring.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-04)　·　[下一章 →](05-python-go.md)
