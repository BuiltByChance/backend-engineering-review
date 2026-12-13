# 06　微服务、远程调用与局部故障

[← 上一章](05-python-go.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-06)　·　[下一章 →](07-orm.md)

> 借阅服务请求库存服务后超时，究竟是扣减失败、响应丢失，还是处理仍在进行？

<a id="term-01"></a>

## 微服务架构（Microservices）

**第一次学**　[微服务从一个查书函数拆成两个独立程序，会多出哪些事](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/microservices.md)

**边做边看**　[11.01　把目录和库存拆成两个进程，亲手触发一次熔断](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#learn-b0601)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#try-b0601)

围绕业务能力拆分能独立开发和部署的服务。各服务管理自己的数据和内部实现，借助明确的接口或事件对外协作。

**例子**　目录服务可独立发布检索改进。借阅服务通过目录接口取书目信息，不必同时部署新版检索代码。

**辨析**　服务拆分会引入网络故障和数据一致性成本。若每次改动都要求多个服务按顺序同步上线，应重新检查业务边界。

**合上笔记想一想**　目录与借阅已经运行在两个进程中，为什么仍可能无法独立演进？

原始资料　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

<a id="term-02"></a>

## 分布式系统（Distributed Systems）

**第一次学**　[分布式系统里的超时为什么不能当作“对方没有执行”](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/distributed-systems.md)

**边做边看**　[11.01　把目录和库存拆成两个进程，亲手触发一次熔断](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#learn-b0602)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#try-b0602)

多个节点通过消息协作，节点与网络可能独立发生故障。调用方在期限内没有收到响应，只能确定自己没拿到结果。

**例子**　库存服务已扣减并提交，回程响应却丢失。重试时沿用同一个借阅请求标识，由接收方识别重复操作并返回相应结果。

**辨析**　重试会增加负载，还可能造成重复写入。接收端应让去重记录与业务修改保持一致，同一个标识也不能复用于另一笔借阅。

**合上笔记想一想**　库存请求已经超时，为什么换一个新请求标识重试可能多扣一本书？

原始资料　[AWS · 1](https://aws.amazon.com/builders-library/challenges-with-distributed-systems/) · [AWS · 2](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

<a id="term-03"></a>

## 技术异构性（Polyglot Programming）

**第一次学**　[技术异构性，为什么 Python 能读 Node.js 返回的对象](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/polyglot.md)

**边做边看**　[11.01　把目录和库存拆成两个进程，亲手触发一次熔断](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#learn-b0603)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#try-b0603)

不同服务可根据负载、工具和团队经验选择语言、框架与数据存储。稳定的外部契约允许实现细节各自变化。

**例子**　Java 服务记录借阅事件，Python 服务生成推荐。双方约定图书编号是字符串，避免 `"0042"` 被某一端转成整数后丢失前导零。

**辨析**　语言越多，构建、依赖升级、日志规范与排障成本越高。只有能明确说明收益时，才值得额外维护另一套运行环境。

**合上笔记想一想**　两种语言都能解析 JSON，为什么仍要专门约定图书编号的类型？

原始资料　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

<a id="term-04"></a>

## 熔断（Circuit Breaker）

**第一次学**　[熔断怎样决定下一次请求还要不要发](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/circuit-breaker.md)

**边做边看**　[11.01　把目录和库存拆成两个进程，亲手触发一次熔断](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#learn-b0604)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#try-b0604)

关闭时放行远程调用。失败达到阈值后打开，快速拒绝一段时间。随后进入半开状态，放行少量探测请求，再据结果恢复或重新打开。

**例子**　推荐服务持续超时，熔断器打开后新请求不再排队等待它。冷却期过后先试少量请求，恢复稳定再放行正常流量。

**辨析**　熔断决定是否发起调用，重试决定失败后是否再发，降级决定给用户什么结果。三种措施可以搭配，但要分别设计。

**合上笔记想一想**　为什么熔断冷却期结束后要先放行少量请求？

原始资料　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)

<a id="term-05"></a>

## 服务降级（Graceful Degradation）

**第一次学**　[服务降级为什么要区分“库存 0”和“不知道库存”](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/degradation.md)

**边做边看**　[11.01　把目录和库存拆成两个进程，亲手触发一次熔断](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#learn-b0605)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/01-stock/README.md#try-b0605)

资源紧张或依赖不可用时，减少返回的数据、改用成本更低的计算，或暂时关闭次要功能，优先维持核心流程。

**例子**　个性化推荐超时，可展示带更新时间的热门书单。若扣减库存的结果未知，则显示“正在确认”并提供结果查询。

**辨析**　备选结果必须符合业务含义。推荐可以采用旧结果，借阅成功却必须有可靠凭据。还要观察降级比例，以免长期掩盖故障。

**合上笔记想一想**　为什么推荐栏可用缓存兜底，确认借阅时却不能用上次库存直接承诺成功？

原始资料　[sre.google](https://sre.google/sre-book/handling-overload/)

<a id="term-06"></a>

## Java 微服务框架

**第一次学**　[Java 微服务框架替一次远程查询准备了什么](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/java-microservices.md)

**边做边看**　[11.02　Spring Cloud 按服务名找到两个库存副本](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#learn-b0606)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#try-b0606)

为 Java 服务提供启动、HTTP 接口、配置和管理等运行能力，通常借助配套组件处理跨进程通信、服务定位和故障隔离。

**例子**　可以先用 Spring Boot 做一个单独运行的书目查询服务，新增第二个服务后，再根据访问方式决定是否需要服务发现或统一网关。

**辨析**　是否属于微服务取决于业务和发布边界。仅添加一套依赖，仍可能得到一个集中发布的单体应用。

**合上笔记想一想**　一个 Spring Boot 工程包含全部借阅和目录业务，凭依赖能判断它是微服务吗？

原始资料　[spring.io](https://spring.io/microservices/) · [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

<a id="term-07"></a>

## Spring Cloud

**第一次学**　[Spring Cloud 把目录应用接到两个库存副本，先读懂一份启动配置](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/spring-cloud.md)

**边做边看**　[11.02　Spring Cloud 按服务名找到两个库存副本](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#learn-b0607)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#try-b0607)

一组建立在 Spring 生态之上的项目，为分布式应用提供配置管理、服务发现、路由等常见能力。可根据需求选择具体组件。

**例子**　已有两个 Spring Boot 服务只想共享外部配置时，可先引入 Config。以后需要统一入口时，再评估 Gateway。

**辨析**　需要核对 Spring Boot 与 Spring Cloud 发布系列的兼容关系，并用依赖管理清单统一组件版本，避免逐个猜版本。

**合上笔记想一想**　两个服务只需要集中读取配置，是否必须同时引入网关与注册中心？

原始资料　[spring.io](https://spring.io/projects/spring-cloud)

<a id="term-08"></a>

## 服务发现（Service Discovery）

**第一次学**　[服务发现给了两个地址，为什么关掉 B 它还在清单中](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/service-discovery.md)

**边做边看**　[11.02　Spring Cloud 按服务名找到两个库存副本](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#learn-b0608)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#try-b0608)

把逻辑服务名解析为当前可用的候选实例地址。应用可通过服务注册表或平台提供的发现机制获取实例列表，再由负载均衡策略选择目标。

**例子**　调用方查找 `inventory` 得到两个地址。扩容后列表可能出现第三个实例，调用方不必为每次扩容修改固定地址。

**辨析**　发现结果可能有缓存或传播延迟。已选中的实例也可能临时失效，客户端仍需设置超时并处理失败。

**合上笔记想一想**　拿到一个实例地址后，为什么还要单独设计超时和故障处理？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/common-abstractions.html) · [Spring 文档 · 2](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html)

<a id="term-09"></a>

## API 网关（API Gateway）

**第一次学**　[API 网关从 /api/catalog/1 去掉一段路径，为什么有两种 404](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/api-gateway.md)

**边做边看**　[11.03　Spring Cloud Gateway 只开放一条只读目录路径](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/03-gateway/README.md#learn-b0609)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/03-gateway/README.md#try-b0609)

网关作为访问多个后端的统一入口，根据路径等条件匹配路由。过滤器可在转发前处理请求，也可在后端返回后处理响应。

**例子**　把 `/api/books/**` 转到目录服务，`/api/loans/**` 转到借阅服务。网关可在两类请求前后统一记录处理时间。

**辨析**　借阅资格和库存规则应由对应业务服务负责。将这些规则集中到网关会让它和每个服务的发布紧密耦合。

**合上笔记想一想**　记录请求耗时与判断是否允许续借，分别适合放在哪一层？

原始资料　[Spring 文档](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/how-it-works.html)

<a id="term-10"></a>

## 声明式 HTTP 客户端（Declarative HTTP Client）

**第一次学**　[声明式 HTTP 客户端怎样把 stock.find(2) 变成一次远程 GET](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/declarative-client.md)

**边做边看**　[11.02　Spring Cloud 按服务名找到两个库存副本](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#learn-b0610)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/02-client/README.md#try-b0610)

用接口和注解描述 HTTP 方法、路径、参数与返回类型，框架生成客户端代理，把方法调用转换为网络交互。

**例子**　Spring HTTP Service Clients 可以在接口方法上标记 `@GetExchange("/books/{id}")`。调用代理时将编号填入路径，再把响应转换为对象。

**辨析**　本地方法外观容易隐藏超时等远程故障。Spring Cloud OpenFeign 已进入功能完备维护阶段，官方建议考虑迁移到 Spring HTTP Service Clients。

**合上笔记想一想**　查书方法看起来和本地调用相同，为什么仍需专门处理超时？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html) · [Spring 文档 · 2](https://docs.spring.io/spring-cloud-openfeign/reference/)

<a id="term-11"></a>

## 分布式配置中心（Distributed Config Center）

**第一次学**　[配置中心已经写了 ocean，运行中的程序为什么仍显示 blue](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/config-server.md)

**边做边看**　[11.04　Spring Cloud Config 给同一个 JAR 选择不同环境值](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/04-config/README.md#learn-b0611)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/04-config/README.md#try-b0611)

集中维护多个应用的外部配置。Spring Cloud Config 可按应用名、运行环境和版本标签选取配置，客户端在启动等阶段读取并应用。

**例子**　给 `loans` 的测试环境设置较短的借阅期限，生产环境保留正常期限。两者可使用同一构建产物，启动时读取不同配置。

**辨析**　配置仓库中的修改何时生效取决于客户端的读取、刷新和重启策略。变更后要核实各实例实际使用的值。

**合上笔记想一想**　为什么配置已提交，运行中的两个借阅实例仍可能使用不同期限？

原始资料　[Spring 文档 · 1](https://docs.spring.io/spring-cloud-config/reference/server/environment-repository.html) · [Spring 文档 · 2](https://docs.spring.io/spring-cloud-config/reference/client.html)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

设定两个故障并分别处理。推荐服务过载时，暂时关闭推荐栏并继续显示借阅结果。库存扣减超时时，保留原请求标识，查询结果或按约定安全重试。预期同一次借阅只扣减一次，且未确认结果前页面不会显示借阅成功。

</details>

[← 上一章](05-python-go.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-06)　·　[下一章 →](07-orm.md)
