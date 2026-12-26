# amz-cli 能力全索引

> 本文件由 `scripts/gen_capabilities.py` 自动生成，勿手改。生成时间：2026-12-26 18:54 UTC，共 **116** 个能力。

每个能力一行：ID + 用途 + 必填参数 + 前置依赖（`requires`）。
Skill 计算和分析业务调用 Entity 或 Composite；Data 仅供明确调试，Calc 和 Analysis 不公开。
需要完整可选参数与字段说明时，跑 `amz capabilities --id <id>`。
原有能力的正式入口与兼容名称见 [调用映射](routes.md)；同一任务不要重复调用兼容入口。

## 推荐入口：实体（entity）（95 个）

- `entity.keyword.aba_series` — 获取关键词 ABA 周排名序列（需 csv_path 指向 ABA CSV 文件） — lazy 按需填充 + TTL 回填（aba_file） 必填: `term`
- `entity.keyword.cluster` — 对显式候选或已有 related_keywords 做意图聚类，当前词作为主词 — lazy 按需填充 + TTL 回填（analysis.cluster.keywords） 必填: `term`
- `entity.keyword.market` — 获取该关键词的市场分析实体 — lazy 按需填充 + TTL 回填（entity.market） 必填: `term`
- `entity.keyword.market_opportunity` — 【已停用】Market 机会分的 Keyword 门面；只返回停用说明，改看市场统计、供需走势或方案前景 — lazy 按需填充 + TTL 回填（entity.market.opportunity） 必填: `term` 依赖: `entity.keyword.market_stats`
- `entity.keyword.market_profile` — 从 Keyword 直接获取 Market Profile；自动级联 Market 与 Stats — lazy 按需填充 + TTL 回填（entity.market.profile） 必填: `term` 依赖: `entity.keyword.market_stats`
- `entity.keyword.market_stats` — 从 Keyword 直接获取 Market Stats；缺少 Market 时自动级联创建 — lazy 按需填充 + TTL 回填（entity.market.stats） 必填: `term` 依赖: `entity.keyword.market`
- `entity.keyword.metrics` — 获取关键词特征（core 字段刷新） — lazy 按需填充 + TTL 回填（/keyword-miner） 必填: `term`
- `entity.keyword.products` — 获取该关键词的竞品列表 — lazy 按需填充 + TTL 回填（/competing-lookup） 必填: `term`
- `entity.keyword.score` — 补齐目标商品和候选词四维评分指标；结果属于本次任务，不保存为全局分数 — Entity prepares required evidence; task result is not cached 必填: `term`, `product_ref`
- `entity.keyword.trends` — 获取关键词搜索量趋势时间序列（写入 self.trends） — lazy 按需填充 + TTL 回填（/seller-sprite/trends） 必填: `term`
- `entity.market.cosmo` — Aggregate verified Product COSMO results with explicit partial-failure coverage — lazy 按需填充 + TTL 回填（analysis.market.cosmo） 必填: `term` 依赖: `entity.market.product_refs`
- `entity.market.cosmo_aggregate` — Group Product COSMO terms with a count threshold and optional target Product facts — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.cosmo_merge` — Merge prepared Product COSMO into exact term and location counts without semantic grouping — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.demand` — Prepare real Google, Amazon year-over-year, and market sample evidence — Entity prepares required evidence; task result is not cached 必填: `term`, `google_evidence`
- `entity.market.demand_trends` — 市场需求走势：主词（及最多 4 个种子词）挖词后由模型把每个词归入共享方案类、泛需求、配件或离题，按类汇总月搜索量序列和当月展示、点击、购买、点击率、转化率、CPC、CPA 及增长 — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.discover_dimensions` — Prepare one sample and its primary price dimension before other dimensions — Entity prepares required evidence; task result is not cached 必填: `term`, `keywords`
- `entity.market.gap` — 市场共同缺口：至少 3 个有有效评论的商品；未传 sample_refs 时自动选样，按当前主流类和正在上升类各取 3–8 个商品分别分析，顶层为第一个成功组（显式 sample_refs 最多 20 个） — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.kano` — 市场 Kano 需求地图：对 3–20 个竞品，模型把说同一需求的证据合并成需求项，程序按本次样本内的相对规则判类型，给每项宣称竞品数、差评人数、代表原话和出处月销；不写 Market 字段，非 Kano 问卷。默认 evidence_mode=low_star：每个竞品只抓 1–2 星评论（约 50 条，缓存 7 天）看大家在骂什么，做得好的地方取 Listing 宣称，类型为必备/必备但普遍没做好/主要痛点/次要痛点/差异点候选/潜在魅力/反向/无从判断。full：抓全星级评论，用好评、差评、愿望清单判必备/期望/魅力/潜在魅力/无差异/反向。近 12 个月新品多数已具备的魅力项（差异点候选）降为必备并标已普及 — Entity prepares required evidence; task result is not cached 必填: `term`, `sample_refs`
- `entity.market.opportunity` — 【已停用】原市场机会分（只有 4 个取值且依据失真）；现在只返回停用说明，改看 stats / supply_trends / solution_outlook — lazy 按需填充 + TTL 回填（calc.market.opportunity） 必填: `term` 依赖: `entity.market.stats`
- `entity.market.primary_pricing_dimension` — Prepare Product prices and Keyword clusters before choosing a price dimension — Entity prepares required evidence; task result is not cached 必填: `term`, `keywords`
- `entity.market.product_refs` — 卖家精灵多词查直接竞品，按父体去重，只取可归属估算月销量大于零的前 200 个父体引用。pages 为每词最大页数（1–3），不调用付费前台搜索 — lazy 按需填充 + TTL 回填（analysis.market.discovery） 必填: `term`
- `entity.market.products` — 读取共享竞品的商品资料、估算月销量和已有销量历史。自动取样只选可归属估算月销量大于零的父体，降序取前 200，每个父体返回一个代表子体 — lazy 按需填充 + TTL 回填（entity.product） 必填: `term` 依赖: `entity.market.product_refs`
- `entity.market.profile` — 8 维市场画像（综合评分，委托 calc.market.profile） — lazy 按需填充 + TTL 回填（calc.market.profile） 必填: `term` 依赖: `entity.market.stats`
- `entity.market.proposals` — 产品改进提案：同一批样本的缺口与成功因子生成改进提案；未传 sample_refs 时自动选样并按主流/上升两组分别生成，顶层为第一个成功组（显式 sample_refs 最多 20 个） — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.sample_roles` — 查看直接竞品、配件、离题和待定商品，以及查询词、种子 ASIN、命中来源与预算使用情况 — lazy 按需填充 + TTL 回填（analysis.market.sample_roles） 必填: `term` 依赖: `entity.market.product_refs`
- `entity.market.select_competitors` — 代表竞品选样：复用方案演进分类（本体/配件/离题、主维度类别、已验证新品），按方案头部、已验证新品、高销低分、次新起量、高价标杆选出约 16 个商品（上限 20），附理由、递补名单、Listing 对照和主流/上升两组；成功因子、缺口、提案未传 sample_refs 时自动使用 — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.solution_directions` — 创新方向证据卡：按父体合并商品线，模型只给标题打方案标签，程序用已验证新品、官方销量标记、新老份额变化和跟进起量给方向定 A/B/C，并为 A/B 卡写解释 — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.solution_evolution` — 市场创新方向：用亚马逊前台筛选和模型补充维度给商品分类（标题+主图），程序算每类份额、同批老品走势、新品起量并定阶段与证据等级，再结合常识判断哪类在替代哪类、为什么更好 — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.solution_outlook` — 创新解决方案研判：合并亚马逊与淘宝样本按方案归类，用已验证新品、销量、评分和趋势判断下一代主流候选 — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.solution_taxonomy` — 共享方案分类：按父体合并商品线，前台筛选+标题定主维度，标题+主图给每条商品线归类并判本体/配件/离题；类定义 7 天不变，样本刷新后只给新商品线增量打标 — lazy 按需填充 + TTL 回填（analysis.market.evolution_tags） 必填: `term`
- `entity.market.stats` — 计算市场画像统计（价格带/评分/上架时间/垄断度/卖家结构） — lazy 按需填充 + TTL 回填（calc.market.stats） 必填: `term` 依赖: `entity.market.products`
- `entity.market.success_factors` — 市场成功因子：至少 3 个有有效评论与 VOC 的商品；未传 sample_refs 时自动选样，只用方案头部、已验证新品和次新起量（显式 sample_refs 最多 20 个） — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.summary` — 按解决方案分类竞品样本，概述人群、场景并保留 ASIN — lazy 按需填充 + TTL 回填（analysis.market.classify） 必填: `term` 依赖: `entity.market.products`
- `entity.market.supply_trends` — 市场供给走势：按共享方案分类统计每类逐月销量、份额、在售与新进入商品线、新品件数与占比、同批老品 3 月与同比增速、品牌与头部集中度、中国卖家销量占比、现价估算销售额与 M1 利润额，并给价格、M1/TACoS/M2（M2 = M1 − TACoS，另给假设全靠广告的最坏情况）、评分、评论截面和上架批次对比（不含采购成本，非全市场） — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.tacos` — 关键词 TACOS 估算及 3/6/12 月利润分组（不含采购成本，不是净利润） — Entity prepares required evidence; task result is not cached 必填: `term`
- `entity.market.timing` — Use real dated trends and explicit launch context; never infer from a word alone — Entity prepares required evidence; task result is not cached 必填: `term`, `current_date`, `preparation_months`
- `entity.product.classify` — Apply explicit decision dimensions to this Product's prepared facts — Entity prepares required evidence; task result is not cached 必填: `asin`, `dimensions`
- `entity.product.compare` — Compare current product facts with three to five real benchmark Products — Entity prepares required evidence; task result is not cached 必填: `asin`, `benchmark_refs`
- `entity.product.competitors` — 从主力关键词所在市场读取竞品，排除本品及同父体变体。默认沿用市场页数，新市场默认 3 页 — lazy 按需填充 + TTL 回填（entity.market.product_refs） 必填: `asin` 依赖: `entity.product.primary_keyword_ref`
- `entity.product.copyability` — 创新可复制性评估，结果写回 self.copyability — lazy 按需填充 + TTL 回填（analysis.innovation.copyability） 必填: `asin` 依赖: `entity.product.product_details`
- `entity.product.core` — 刷新 competing-lookup 提供的 Product core 字段 — lazy 按需填充 + TTL 回填（/competing-lookup） 必填: `asin`
- `entity.product.cosmo` — Extract COSMO from Listing text and optional product/A+ image text — lazy 按需填充 + TTL 回填（analysis.cosmo.extract） 必填: `asin` 依赖: `entity.product.product_details`
- `entity.product.cosmo_classify` — Rank a Market's prepared COSMO groups for this target Product — Entity prepares required evidence; task result is not cached 必填: `asin`, `market_ref`
- `entity.product.fba_fee` — Calculate FBA fees using this Product's price, package weight and dimensions — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.finance` — 计算利润（毛利率 M1/M2、采购毛利、FBA 费、资金效率 ROI），金额为站点币种 — lazy 按需填充 + TTL 回填（data.fx.rate + calc.fba.margin + calc.finance.return-on-capital） 必填: `asin` 依赖: `entity.product.core`
- `entity.product.innovation` — Compatibility projection of the canonical copyability result — lazy 按需填充 + TTL 回填（analysis.innovation.copyability） 必填: `asin` 依赖: `entity.product.copyability`
- `entity.product.keyword_gap` — Check keyword coverage in this Product's current Listing — Entity prepares required evidence; task result is not cached 必填: `asin`, `keywords`
- `entity.product.keyword_relevance` — Judge explicit keywords against this Product's prepared facts — Entity prepares required evidence; task result is not cached 必填: `asin`, `keywords`
- `entity.product.listing_allocate` — Allocate supplied candidates using this Product's current Listing — Entity prepares required evidence; task result is not cached 必填: `asin`, `missing_keywords`
- `entity.product.listing_audit` — 新品 Listing 分部分审查：按核心词找同方案竞品、同期新品和流量赢家，对照真实需求逐部分找硬伤并给证据 — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.listing_diff` — Compare proposed text with this Product or ProductDraft's saved Listing part — Entity prepares required evidence; task result is not cached 必填: `asin`, `new_text`
- `entity.product.listing_micro_insert` — Insert planned keywords into this Product's current Listing — Entity prepares required evidence; task result is not cached 必填: `asin`, `insert_plan`
- `entity.product.listing_part_rewrite` — Rewrite one existing title or bullet; its text is read from this Product — Entity prepares required evidence; task result is not cached 必填: `asin`, `part`
- `entity.product.listing_rewrite` — Rewrite this Product's current title and bullets; return a separate draft — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.low_star_weaknesses` — 只看差评的痛点分析：抓 1–2 星评论（约 50 条，缓存 7 天），提取痛点与未满足需求 — lazy 按需填充 + TTL 回填（analysis.voc.weakness-signals） 必填: `asin` 依赖: `entity.product.product_details`
- `entity.product.margin` — Calculate margin from Product facts and explicit cost assumptions — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.market` — 获取市场聚合视图（使用主力关键词），结果写回 self.market — lazy 按需填充 + TTL 回填（aggregate） 必填: `asin` 依赖: `entity.product.primary_keyword_ref`
- `entity.product.market_opportunity` — 【已停用】Market 机会分的 Product 门面；只返回停用说明，改看市场统计、供需走势或方案前景 — lazy 按需填充 + TTL 回填（entity.market.opportunity） 必填: `asin` 依赖: `entity.product.market_stats`
- `entity.product.market_profile` — 从 Product 直接获取 Market Profile；自动级联 Market 与 Stats — lazy 按需填充 + TTL 回填（entity.market.profile） 必填: `asin` 依赖: `entity.product.market_stats`
- `entity.product.market_stats` — 从 Product 直接获取 Market Stats；缺少 market 时自动级联创建 — lazy 按需填充 + TTL 回填（entity.market.stats） 必填: `asin` 依赖: `entity.product.market`
- `entity.product.material` — Assess the product's material and development difficulty from available Listing facts — lazy 按需填充 + TTL 回填（analysis.material.assess） 必填: `asin` 依赖: `entity.product.product_details`
- `entity.product.material_eligibility` — Apply material rules to this Product's prepared material assessment — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.novelty` — 单 ASIN 创新度判定：市场样本分组 + 方案词召回，对比早于本品上架的商品主图和五点，输出已有方案匹配、改良款、创新类型（原理形态/功能/场景/人群/外观材质/情绪价值）、买家价值和值得跟进的创新分 — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.praise` — 好评深度挖掘：从 4-5 星好评中提取用户喜爱点、惊喜点、竞品对比、价值感知 — lazy 按需填充 + TTL 回填（analysis.voc.praise） 必填: `asin` 依赖: `entity.product.reviews` → `entity.product.product_details`
- `entity.product.primary_keyword_ref` — Use the first primary keyword as the sole source of the market relation — lazy 按需填充 + TTL 回填（aggregate） 必填: `asin`
- `entity.product.primary_keywords` — 筛选主力流量词（从 reverse_keywords 中按规则提取 3-8 个） — lazy 按需填充 + TTL 回填（calc.keyword.primary） 必填: `asin` 依赖: `entity.product.reverse_keywords`
- `entity.product.product_details` — 从 product-info 拉取富文本字段（五点/描述/全量图片/变体/完整类目树等，慢端点按需） — lazy 按需填充 + TTL 回填（/product-info） 必填: `asin`
- `entity.product.return_on_capital` — Calculate capital returns with this Product's price, weight and platform fees — Entity prepares required evidence; task result is not cached 必填: `asin`, `unit_cost`
- `entity.product.reverse_keywords` — 通过 ASIN 反查该商品的流量关键词列表（流量占比/自然占比/PPC 等） — lazy 按需填充 + TTL 回填（/keyword-reverse） 必填: `asin`
- `entity.product.reviews` — 获取评论集（mode: low/mid/high 每星最多 1–2 / 2–5 / 2–6 页、每页 10 条，差评多抓好评少抓；先抓 5 星拿星级分布，没有评论的星级跳过，仅 star_filter="all" 时生效） — lazy 按需填充 + TTL 回填（/amazon/reviews） 必填: `asin`
- `entity.product.rufus_qa` — 获取商品的 Rufus AI 问答 — lazy 按需填充 + TTL 回填（/rufus） 必填: `asin`
- `entity.product.satisfaction` — Calculate satisfaction from this Product's review summary and rating — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.strengths` — 创新优势分析：从 Listing 文案中找出产品真正的创新点和竞争优势 — lazy 按需填充 + TTL 回填（analysis.voc.strength-signals） 必填: `asin` 依赖: `entity.product.product_details`
- `entity.product.traffic_dimensions` — Assign price, rating and seller bands using Product facts and a Market sample — Entity prepares required evidence; task result is not cached 必填: `asin`, `market_ref`
- `entity.product.unmet_needs` — Project unmet needs from weaknesses without another model request — lazy 按需填充 + TTL 回填（entity.product.weaknesses） 必填: `asin` 依赖: `entity.product.weaknesses`
- `entity.product.use_insights` — 消费者使用洞察：场景、人群画像、购买动机 — lazy 按需填充 + TTL 回填（analysis.voc.use-signals） 必填: `asin` 依赖: `entity.product.reviews` → `entity.product.product_details`
- `entity.product.variant_sales` — Estimate each child ASIN's share of the parent's monthly units — Entity prepares required evidence; task result is not cached 必填: `asin`
- `entity.product.voc` — 组装 Product 三路 VOC 字段；语义分析仍由各原子能力完成 — lazy 按需填充 + TTL 回填（aggregate） 必填: `asin` 依赖: `entity.product.reviews` → `entity.product.strengths` → `entity.product.weaknesses` → `entity.product.use_insights`
- `entity.product.weaknesses` — 差评 VOC 分析：从评论中提取痛点、未满足需求，带辩证分析上下文 — lazy 按需填充 + TTL 回填（analysis.voc.weakness-signals） 必填: `asin` 依赖: `entity.product.reviews` → `entity.product.product_details`
- `entity.product.wishlist` — 用户愿望清单：从全部评论中提取功能请求、改进建议、变体需求、配件需求 — lazy 按需填充 + TTL 回填（analysis.voc.wishlist） 必填: `asin` 依赖: `entity.product.reviews` → `entity.product.product_details`
- `entity.product_draft.classify` — Apply explicit decision dimensions to this Product's prepared facts — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `dimensions`
- `entity.product_draft.compare` — Compare a user supplied concept with three to five real Products — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `benchmark_refs`
- `entity.product_draft.cosmo_classify` — Rank a Market's prepared COSMO groups for this target Product — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `market_ref`
- `entity.product_draft.keyword_gap` — Check keyword coverage in this Product's current Listing — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `keywords`
- `entity.product_draft.keyword_relevance` — Judge explicit keywords against this Product's prepared facts — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `keywords`
- `entity.product_draft.listing_allocate` — Allocate supplied candidates using this Product's current Listing — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `missing_keywords`
- `entity.product_draft.listing_diff` — Compare proposed text with this Product or ProductDraft's saved Listing part — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `new_text`
- `entity.product_draft.listing_micro_insert` — Insert planned keywords into this Product's current Listing — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `insert_plan`
- `entity.product_draft.listing_part_rewrite` — Rewrite one existing title or bullet; its text is read from this Product — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `part`
- `entity.product_draft.listing_rewrite` — Rewrite this Product's current title and bullets; return a separate draft — Entity prepares required evidence; task result is not cached 必填: `draft_id`
- `entity.product_draft.set_facts` — Save explicitly supplied draft facts under a local draft_id — Entity prepares required evidence; task result is not cached 必填: `draft_id`, `facts`
- `entity.review.items` — 获取评论列表（按 mode/star_filter/max_pages 筛选，含 TTL 缓存） — lazy 按需填充 + TTL 回填（/amazon/reviews） 必填: `asin`
- `entity.taobao_market.sample` — 获取淘宝第一页搜索样本并保存商品引用 — lazy 按需填充 + TTL 回填（data.taobao.search） 必填: `term`
- `entity.taobao_market.summary` — 按解决方案分类淘宝样本，概述人群、场景并保留商品 ID — lazy 按需填充 + TTL 回填（analysis.taobao.market_classify） 必填: `term` 依赖: `entity.taobao_market.sample`
- `entity.taobao_product.get` — 读取已由淘宝市场采集的商品，不请求详情接口 必填: `item_id`

## 固定流程（composite）（4 个）

- `composite.compile` — 校验并落地 PipelineSpec：写 spec.json + 生成 pipeline.py + 注册为 composite.<name> 必填: `spec`
- `composite.product-development` — 商品资料 → 评论证据 → 单品分析 → 开发建议 必填: `term` 依赖: `entity.market.product_refs` → `entity.product.product_details` → `entity.product.reviews` → `entity.product.voc` → `entity.market.proposals`
- `composite.scaffold` — 生成新 pipeline 空模板（spec.json + pipeline.py 骨架）到用户 composite 目录 必填: `name`
- `composite.validate` — 校验 PipelineSpec：结构化校验 + 能力 ID 存在性校验，返回 errors 列表 必填: `spec`

## 底层数据获取（data）（17 个）

- `ads.keyword-funnel` — SIF 关键词流量漏斗 + 广告成本（搜索量/点击/订单/CPC/CPA/ACOS）；marketplace 支持 US/UK/DE/FR/IT/ES/JP/CA/AU/MX/BR/AE/SA，默认 US 必填: `keywords`
- `category.search` — 关键词或类目名搜索 Amazon 类目
- `category.tree` — 获取 Amazon 类目树 必填: `type_`
- `data.fx.rate` — 最新日参考汇率（含报价日期与来源，非盘中成交价）
- `data.taobao.search` — 淘宝关键词第一页搜索样本 必填: `keyword`
- `keyword.miner` — 关键词特征挖掘（搜索量/PPC/购买率=购买÷搜索/Top3 ASIN；不含点击率和点击转化率） 必填: `keyword`
- `keyword.reverse` — 通过 ASIN 反查关键词列表（流量占比/自然占比/PPC） 必填: `asin`
- `keyword.trends` — 关键词趋势时间序列 必填: `keyword`
- `market.competitors` — 卖家精灵单词标题查询或按 ASIN 补资料。市场竞品用 entity.market.products，付费自然排名须指定 source=search
- `market.snapshot` — 单个关键词的卖家精灵商品快照（前两页），保留原始样本，不调用付费前台搜索 必填: `keyword`
- `product.get` — 通过 ASIN 获取商品详情（慢端点，首次调用需等 10-30s）；marketplace 支持 15 个亚马逊站点，默认 US 必填: `asin`
- `product.nr-page` — 解析 Amazon New Releases 榜单页 必填: `url`
- `product.refinements` — 获取关键词搜索的筛选维度（仅美国站） 必填: `keyword`
- `product.reviews` — 获取 ASIN 评论列表。支持 mode (low/mid/high 每星最多 1–2 / 2–5 / 2–6 页、每页 10 条，差评多抓好评少抓；先抓 5 星拿星级分布，没有评论的星级跳过) 或手动 star_filter（all / one_star / two_star / three_star / four_star / five_star）/max_pages；marketplace 支持 15 个亚马逊站点，默认 US 必填: `asin`
- `product.rufus` — 获取 ASIN 的 Rufus AI 问答（仅美国站） 必填: `asin`
- `product.search` — 付费读取 Amazon 关键词搜索结果，包含广告位。marketplace 支持 15 个亚马逊站点，默认 US 必填: `keyword`
- `search.web` — 火山通用 web 搜索 必填: `query`
