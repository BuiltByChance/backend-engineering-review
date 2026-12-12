# 后端框架与服务设计复习笔记

**8 章 · 66 个复习条目 · 66 道自测题 · 1 个可运行实验**

两位读者同时借最后一本书。把入口路由、业务规则、事务、异常处理和自动化测试串起来，看看每一层应该保证什么。

[下载单文件离线手册](https://github.com/BuiltByChance/backend-engineering-review/raw/refs/heads/main/review.html)　·　[按词查找](index.md)　·　[闭卷自测](quiz.md)　·　[动手实验](lab/README.md)　·　[下载全卷 ZIP](https://github.com/BuiltByChance/backend-engineering-review/archive/refs/heads/main.zip)

## 按问题选章

| 章节 | 先试着回答 | 条目 |
| --- | --- | ---: |
| [01　单体应用与经典 Web 技术栈](notes/01-stack.md) | 读者打开图书详情时，谁接收请求，谁读取库存，谁决定返回哪些文字？ | 11 |
| [02　从 Java 源码到服务端生成的 HTML](notes/02-java-web.md) | 部署一个 Java 网站时，哪些文件随应用发布，哪些内容会真正传到浏览器？ | 6 |
| [03　Spring 如何把对象连成一个应用](notes/03-spring.md) | 一次借阅请求经过哪些对象？哪些对象在启动时创建，哪些行为等到请求到来才执行？ | 8 |
| [04　Node.js Web 框架与实时事件](notes/04-node.md) | 一个 Node.js 应用收到 HTTP 请求后，哪些步骤由运行时处理，哪些由框架和业务代码处理？ | 9 |
| [05　用 Python 与 Go 编写图书接口](notes/05-python-go.md) | 收到格式有误的图书编号时，哪一步会终止处理，数据库还会被查询吗？ | 5 |
| [06　微服务、远程调用与局部故障](notes/06-services.md) | 借阅服务请求库存服务后超时，究竟是扣减失败、响应丢失，还是处理仍在进行？ | 11 |
| [07　对象、SQL 与事务边界](notes/07-orm.md) | 把图书对象的库存改成零之后，其他数据库连接能立刻看到这个变化吗？ | 7 |
| [08　从借阅规则到完整流程的测试](notes/08-tests.md) | 一次“借书成功”需要哪些证据，才能说明库存、借阅记录和页面状态相互一致？ | 9 |

## 动手验证 · [最后一本书与重复申请](lab/README.md)

并发申请、回滚和重复请求都可在临时数据库里复现。下载仓库并解压，在仓库根目录运行 `python lab/demo.py`。只用 Python 3 标准库，建议使用 Python 3.10 或更高版本。

## 分三轮复习

1. **第一次阅读**　从目录中选一个不会回答的问题。读完一章，借助章末场景，把每个名词放回实际流程。
2. **隔天复述**　做对应章节的[折叠自测](quiz.md)。从 HTTP 路由画到事务提交。给校验、并发控制、失败重试、日志和通知标注职责，并分别列出单元与集成测试。
3. **一周后检验**　先做下方综合题，再运行实验。改一个输入，解释输出为何改变。

### 通知服务失联时，能否把已经成功提交的借阅单也当作失败？

<details>
<summary>查看一种可行的回答</summary>

先明确借阅提交与通知的边界。借阅结果以已提交的记录为准，通知可通过可靠事件异步重试，并单独提示状态。对通知依赖可限时、熔断；对库存和借阅写入仍须保持事务和幂等。

</details>

## 离线与来源

把 `review.html` 下载到本地，用浏览器打开即可搜索、切换自测、标记掌握程度。进度仅保存在当前浏览器可用的本地存储中，换设备或移动文件后可能无法沿用。打开外部资料需要联网。

每个条目都附有项目文档、标准、原始论文或维护团队的技术资料。示例用于说明工作机制，具体参数与默认行为请按使用版本核对。

## Web 开发复习系列

- [Web 基础与通信](https://github.com/BuiltByChance/web-protocols-review)　从点击收藏到服务器确认
- [前端工程与渲染](https://github.com/BuiltByChance/frontend-engineering-review)　从源代码到一次界面更新
- **后端框架与服务设计（本卷）**　一本书只能借给一个人
- [数据库、消息与数据处理](https://github.com/BuiltByChance/data-systems-review)　数据库价格改了，页面怎么还没变
- [云原生、运维与工程协作](https://github.com/BuiltByChance/cloud-native-devops-review)　一次提交怎样变成可恢复的服务
