# Entity 业务入口

Skill 只通过 Entity 或已注册 Composite 调用计算和分析业务。`calc.*` 和 `analysis.*` 是内部实现，普通 CLI、Python call、HTTP 和 MCP 不接受直接执行；内部旧 ID 只保留实现兼容。遇到旧调用，按下面映射改用 Entity，不拼空字典或调用开发测试入口绕过检查。

| 业务 | Entity 入口 | 输入与结果 |
|---|---|---|
| 商品 COSMO、材质、复制难度 | `entity.product.cosmo` / `material` / `copyability` | ASIN + marketplace，自动准备依赖并缓存字段 |
| 商品 VOC | `entity.product.voc` 或 `strengths` / `weaknesses` / `use_insights` / `praise` / `wishlist` | 评论任务必须有有效评论；空评论不算分析成功 |
| Listing 改写、插词、局部改写、分配关键词 | `entity.product.listing_rewrite` / `listing_micro_insert` / `listing_part_rewrite` / `listing_allocate` | 自动取本品事实，另传关键词和编辑要求；草稿不覆盖原 Listing |
| 新品与真实竞品比较 | `entity.product.compare` | `benchmark_refs` 为 3–5 个同站点真实 Product 引用 |
| 单 ASIN 创新度判定 | `entity.product.novelty` | 输入美国站 ASIN 即可。用反查主词的搜索样本分组，比较本品与代表老品的主图和五点。老品 = 比本品上架早至少 6 个月的商品（本品缺上架日期时改用评估日往前 12 个月），晚于本品或同一波的新品不算老品；另用方案词召回低销量的早期同方案商品。输出 `existing`、匹配 ASIN、逐组证据、创新类型（`primary_innovation`、`innovations`：原理形态/功能/场景/人群/外观材质/情绪价值）、买家价值及 0–100 创新分。分数用于筛值得跟进的创新：按最强创新类型给分，买家不在乎、IP 周边、加量套装、简化降配、专用型号、节日款会封顶；同方案默认最高 60 分。商品属性只看图文，类型与买家价值含模型的品类常识判断。`explanation` 结构化给出打分理由：取哪组的原因、基础分、每项加分、每条上限（是否生效）及一句话算式。默认取前 2 页、最多 6 组、每组最多 3 件。可用 `sample` 核对候选组、已比组及跳过原因。未命中仅限实际比较的样本。 |
| 商品维度打标 | `entity.product.classify` | 显式 `dimensions`，本品事实由 Entity 读取 |
| 商品关键词相关性与覆盖 | `entity.product.keyword_relevance` / `keyword_gap` | 显式候选关键词，商品事实自动准备 |
| COSMO 的目标商品位置建议 | `entity.product.cosmo_classify` | `market_ref` 与采样参数；自动准备 Market COSMO |
| 关键词聚类、评分 | `entity.keyword.cluster` / `score` | 候选集；score 还必需目标 `product_ref`，不接收裸 product_info |
| 市场分类、COSMO | `entity.market.summary` / `cosmo` | term + marketplace + 采样参数 |
| 市场创新方向、哪类产品在替代哪类、新品在往哪个方向走、下一代主流、某市场该跟进什么方向 | `entity.market.solution_evolution` | 提供美国站 `term`，可选 `pages`、`use_images`（默认带主图归类）、`model`。先取亚马逊前台筛选维度（自动去掉品牌、卖家、配送、折扣、尺寸区间），模型结合筛选与标题定 2–4 个维度并指定一个"用什么方式解决需求"的主维度；再按标题+主图+价格分批给每条商品线归类（模型不看销量）。程序按主维度每类算份额、同一批老商品线近 3 个月和同比走势（与全市场同口径比较以抵消季节）、已验证新品线（上架 ≤6 个月、月销 >200 件、月销额 >$5000、无疑似老链接）、官方 200+ 标记、新老价格与评分，定阶段（新兴上升/单点新品/稳定主流/老品下滑/停滞/样本不足）与证据等级 A/B/C，并找出此消彼长候选对。最后模型结合常识判断谁替代谁、为什么更好，等级上限由程序锁死（1 条新品线最多细分补充、低置信；简化降配/加量不算创新；必须引用本类已验证新品）。输出一句话结论、替代链、各类证据、副维度补充方向、待核实与局限。只看亚马逊站内搜索样本，有幸存者偏差；未看评论，痛点均待核实。 |
| （旧版，待删除；新需求用 `entity.market.solution_evolution`）创新解决方案研判、需对照淘宝供给 | `entity.market.solution_outlook` | 提供美国站 `term`，可用 `taobao_term` 指定对应中文词，省略时用 `term` 查淘宝第一页。可选 `pages` 控制亚马逊页数。新品默认上架 ≤180 天，月营收 >$5000 且月销量 >200 件才算验证；评论占比过高、上架当月销量异常或同父体已有老商品的列为疑似老品换新 ASIN，不计入验证。下一代候选至少需要 2 条独立商品线。两平台共用方案名，输出机会排名、替代理由、阻力、反证和样本趋势。分方案列出新品销量占比、起量天数及两平台各自的价格带 |
| （旧版，待删除；新需求用 `entity.market.solution_evolution`）方向证据卡、aba_platform 批量兼容 | `entity.market.solution_directions` | 提供美国站 `term`，可选 `pages`、`taobao_term`（默认不查淘宝）、`explain`（默认为 A/B 卡写解释）。按父体合并商品线；已验证新品 = 上架 ≤6 个月、月销 >200 件、月销额 >$5000 且无疑似老链接信号。模型只按标题打方案标签（结构/人群/场景/配置，以及新方案/简化降配/加量套装/节日季节），不看销量；程序给方向定 A/B/C：A 需 ≥2 条已验证新品线、≥1 条亚马逊前台'过去一个月 200+'标记、新品中份额比老品高 ≥10 个点。默认形态、当前主流和节日方向不出卡，简化/加量单列。没有已验证新品线的市场不出卡 |
| COSMO 精确术语合并 | `entity.market.cosmo_merge` | 可传 `sample_refs` / `pages`；准备各 Product.cosmo 后保留 `terms/groups` 和位置计数，不做语义模型分组 |
| COSMO 按阈值和目标商品同义聚合 | `entity.market.cosmo_aggregate` | `min_count`、`model`，可传 `target_product_ref` 准备真实目标上下文；保留原 TermGroup 结果 |
| 选代表竞品、该分析哪几个商品、竞品样本怎么挑 | `entity.market.select_competitors` | 美国站 `term`，可选 `pages`、`limit`（默认 16，3–20）。复用 `solution_evolution` 的分类（不跑替代判断，同输入模型请求走缓存）：只留本体、同父体合并、同品牌 ≤2；方案头部（主维度每类月销前 3，份额 <5% 的类跳过，≤12）、已验证新品（评论 ≥30，≤3；不足 30 的最多 2 个只做 Listing 对照）、高销低分（月销 ≥300、评论 ≥100、评分 ≤4.3，≤4）、次新起量（上架 6–18 月、评论 ≥50、近 3 月上升，≤4）、高价标杆（入选样本无 ≥P75 商品时补 1 个评分 ≥4.3 的）。每个入选附理由；另给递补名单和“当前主流/正在上升”两组 |
| 市场各做法/方案卖得怎么样、哪类在涨、各类利润、新品占比 | `entity.market.supply_trends` | `term`，可选 `pages`（默认 3）、`months`（3–36，默认 24）、`shipping_method`、`referral_rate`、`vat_rate`、`include_m2`、`include_tacos`（默认 True）、`acos_strategy`、`acos_category_id`。先取共享分类 `entity.market.solution_taxonomy`（7 天缓存）。按父体商品线统计，只算本体；每类逐月销量/份额/在售/新进入/新品件数与占比/同批 3 月与同比增速/前三品牌、前三商品线与中国卖家销量占比/现价销售额与 M1 利润额，截面含价格、M1、TACoS、M2（= M1 − TACoS，同批 ≥3 条才出；另有 m2_worst 假设全靠广告，只看底线）、评分、评论，及 ≤6/6–12/>12 月批次（含 TACoS 中位）。逐月销量含新品上架效应，看真实增长用同批增速。include_tacos 时每条本体商品线查 1 次反查词（Product 缓存 48h），SIF 无 ACoS 时 M2 为空不报错。缺 salesTrend 报 ERROR_MISSING_FIELDS |
| 买家搜什么、各做法的搜索需求与转化/广告成本 | `entity.market.demand_trends` | `term`，可选 `seed_terms`（额外 ≤4）、`months`（3–36，默认 24）。每个种子挖词 1 次（≤50 词），模型把词归入方案类/泛需求/配件/离题（程序先按各类标题特有词给提示），按类出月搜索序列与当月点击率、转化率（购买÷点击）、CPC、CPA；增长只比同一批词。与供给侧同一 `taxonomy_id`/`class_id`，可按编号拼接。某类无专属词时标 no_keyword_signal，补 seed_terms 再查 |
| 市场 Kano 需求地图、人有我优/人无我有、大家在骂什么、哪些是必备需求 | `entity.market.kano` | `term` + 必填 `sample_refs`（3–20 个同站点竞品，通常取自 `select_competitors`），可选 `current_date`、`evidence_mode`。默认 `low_star`：每个竞品只抓 1–2 星评论约 50 条（缓存 7 天，评论按条计费）看在骂什么，做得好的地方取 Listing 宣称；判必备/必备但普遍没做好/主要痛点/次要痛点/差异点候选/潜在魅力/反向/无从判断。`full` 抓全星级评论判必备/期望/魅力/潜在魅力/无差异/反向。近 12 个月新品多数已具备的差异点降为必备并标已普及。每项给宣称竞品数、差评人数、宣称竞品月销份额、原话与出处。不持久化；有效样本 <3 停止。推断，非问卷 |
| 市场成功因子、缺口、改造提案 | `entity.market.success_factors` / `gap` / `proposals` | term + marketplace。**不传 `sample_refs` 时自动选样**（不再全量）：成功因子只用方案头部+已验证新品+次新起量；缺口与提案按“当前主流/正在上升”两组各 3–8 个商品分别分析，不足 3 个有效样本的组跳过并说明，顶层为第一个成功组、`groups` 列全部组，`evidence.selection` 写明规则、角色覆盖与剔除数；VOC 失败按同角色递补。显式 `sample_refs` 最多 20 个；至少 3 个有有效评论证据的商品 |
| 市场时机 | `entity.market.timing` | 显式 `current_date`、`preparation_months`；自动补 Keyword 趋势，缺真实趋势就停止 |
| TACOS、关键词市场广告后利润 | `entity.market.tacos` | term + pages；自动读取 SIF ACOS 与 Product 反查词，输出 3/6/12 月累进/互斥分组。属于估算，不含采购成本；缺广告数据不填零 |
| 需求计算 | `entity.market.demand` | 带来源、观察日期和三年区间的 `google_evidence`；Entity 自动补 Amazon 月度同比和市场收入样本，或检查显式 `amazon_evidence` / `market_evidence`，缺必需证据就停止 |
| 主定价维度、其他决策维度 | `entity.market.primary_pricing_dimension` / `discover_dimensions` | 市场样本、候选 `keywords`，自动准备商品事实、价格带和词群 |
| 淘宝市场分类 | `entity.taobao_market.summary` | 淘宝 term，不混用 Amazon 商品身份 |

以上短名称均在该行前缀之下。参数结构以 `amz capabilities --id <完整 ID>` 为准。

## 站点范围

- 卖家精灵数据支持 US、JP、UK、DE、FR、IT、ES、CA、IN、MX、BR、AU、AE（GB 即 UK）：市场样本与 stats/profile/summary、关键词指标/趋势/扩展、ASIN 反查与主力词、竞品。非美国站价格是当地币种。
- 利润（finance、margin、return_on_capital）支持上述全部站点：金额为当地币种，先扣售价内含税（BR 须传 vat_rate），非美国站 FBA 费用卖家精灵竞品数据自带值；fba_fee 查表任务只支持 US。
- 商品详情、评论、商品与市场 COSMO、VOC、成功因子/缺口/提案（含自动选样）、定价维度、创新度、方案演进/方向/前景支持上述全部站点（另有 NL、SE 可直取详情评论，但无卖家精灵样本）；非美国站营收门槛按当日汇率把 5000 美元折成当地币，方案前景在非英语站须传中文 taobao_term。
- Listing 改写/插词/分段改写/分配与 Listing 审查按站点语言工作（德、法、意、西、葡、日、荷、瑞及英语站）。
- TACOS 支持 US、UK、DE、FR、IT、ES、JP、CA、AU、MX、BR、AE（SIF 无 IN）；金额为当地币种并扣内含税。
- Rufus、前台筛选、新品榜与类目树只支持 US（服务端限制）。不支持的站点直接返回 ERROR_PARAM，不要改用 US 代替。

## 引用与明确样本

Product 引用由工厂生成，不手拼站点或创建假 ASIN：

```python
from amz import call, Code
from amz.schemas.entity_ref import product_ref, EntityRef

refs = [product_ref("US", asin).model_dump(mode="json") for asin in asins]
result = call("entity.market.proposals", term=keyword, marketplace="US", sample_refs=refs)
if result.code != Code.OK:
    raise RuntimeError(result.message)
```

只有 ASIN 而没有目标市场关键词时，读取 `entity.product.primary_keyword_ref`，用 `EntityRef.model_validate(result.data).identity` 得到市场身份参数。该 Ref 的 JSON 只有 entity_type/key，不直接包含 identity。

`sample_refs` 代表本次明确商品集合，不改变 Product 的主市场归属。对失败、空结果和有效数据分别处理；不能用成功返回数代替有证据的商品数。

COSMO 的 `cosmo_merge` 和 `cosmo_aggregate` 是独立任务方法，不等同于持久字段 `cosmo`。它们自动补齐 Product.cosmo 并复用有效单品缓存，附 `evidence` 中的使用/失败 refs、源时间和最小成功数；不接受调用方拼接 `cosmo_outputs`。省略 pages 保留已选 Market 样本，显式 sample_refs 不改 Market 的长期样本。旧 `analysis.cosmo.merge/aggregate` 分别迁到这两个入口，不能改成统一调用 `entity.market.cosmo` 丢掉参数和结果字段。

## 没有 ASIN 的新品或已有文案

使用本地 `ProductDraft`，不建立假的 Product。先创建有明确本地名称的草稿事实，再调用它的业务方法：

```python
from amz import call, Code

saved = call("entity.product_draft.set_facts", draft_id="bottle-concept", facts={
    "marketplace": "US", "title": "A reusable water bottle",
    "bullet_points": ["User supplied, confirmed product feature"], "source": "user",
})
if saved.code != Code.OK:
    raise RuntimeError(saved.message)
result = call("entity.product_draft.listing_rewrite", draft_id="bottle-concept", keywords={"S": ["water bottle"]})
```

`ProductDraft.compare` 同样要求 3–5 个真实竞品引用。源事实来自用户，输出仍是建议或草稿，不视为已售商品事实。草稿不是 Amazon EntityRef；通过 draft_id 访问。

## 失败与结果

Entity 负责补依赖及数据检查。缺必需证据返回具体缺项；上游失败保留错误，不回退为常识结论，不用 `[]`、`{}`、`unknown` 填充绕过。真实没有发现痛点时报告缺少提案依据，不要求模型强行产生机会。

字段能力复用 TTL 缓存；带样本/比较对象/日期/编辑要求的 task operation 不缓存结果，复用底层字段缓存。提案输出包含本次成功因子和缺口，不重复调用三套分析。

Keyword.score 会补取候选词的四维指标；只有 search_volume、PPC 和 purchase_rate（购买率=购买÷搜索，旧名 conversion_rate）仍可能不足。购买率不是点击转化率，算 CPA 用购买÷点击（主关键词的 cvr）。按错误中的逐词缺项报告，不把 PPC 当作竞争指标，也不补默认 5 分。

## 确定性计算

Calc 也属于内部实现。旧 `calc.*` 调用应迁移到下列 Entity；普通 CLI、Python call、HTTP、MCP 和 Composite 都不接受 Calc 直调。

| 计算 | 正式入口 | 调用条件 |
|---|---|---|
| FBA 费用、毛利率、资金回报 | `entity.product.fba_fee` / `margin` / `return_on_capital` | Product 自动准备价格、包裹数据；显式成本与日期属于任务参数 |
| 子体销量拆分（哪个颜色/尺码是主力） | `entity.product.variant_sales` | 子体来自商品详情变体或显式 child_asins；按前台“过去一个月 X+ 件”下限拆父体件数，是估算，只看主力和大致占比 |
| 主力词、Listing 覆盖 | `entity.product.primary_keywords` / `keyword_gap` | 自动准备反查词或当前 Listing |
| 文案差异 | `entity.product.listing_diff` / `entity.product_draft.listing_diff` | 传 new_text 和 part；原文从实体读取 |
| 满意度、材质门槛 | `entity.product.satisfaction` / `material_eligibility` | 自动准备评论评分或材质结论 |
| 流量维度 | `entity.product.traffic_dimensions` | 传同站点 market_ref，价格带来自 Market 样本 |
| 市场统计、画像 | `entity.market.stats` / `profile` | 使用多词去重后的直接竞品，`sample.accessory` / `off_topic` 列出未计入的配件相邻品和离题商品，`sample.note` 说明缺项和混合规格；品牌集中度按父体去重、按月销算（`monopoly.basis`），`sellers.amazon_pct` 只算亚马逊自营、`us_pct` 是美国卖家；`opportunity`（机会分）已停用，不要调用 |
| 查某个词的竞品名单、市场有哪些商品 | `entity.market.products`；归类看 `entity.market.sample_roles` | 卖家精灵主词、挖词和代表 ASIN 反查。模型只筛一次词，商品在本地过滤。按父体去重，只保留可归属估算月销量大于零的父体，按月销量降序取前 200 个，附已有月销历史。pages=1 快查，新市场默认 3。看 discovery 确认命中、混合父体和查询限制。按词查付费自然排名才用 `market.competitors` 的 `source=search` |
| 需求分、COSMO 精确合并 | `entity.market.demand` / `cosmo_merge` | 延续前文证据模型与 Product refs 规则 |

已有完整数据也不能用内部测试接口绕过 Entity。收到缺项时恢复数据源或补用户真实任务条件，不传假价格、假评论或任意商品字典。
