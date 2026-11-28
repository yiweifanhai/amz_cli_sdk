# amz-cli 1.6.0

## 新增：多站点支持

之前几乎所有能力只能查美国站，现在大部分能力可以查其他国家站点。调用时加 `--param marketplace=DE`（或 JP、UK 等）即可，不传仍是美国站，结果与旧版一致。

```bash
amz run entity.product.product_details --param asin=B0CQ55R94W --param marketplace=DE
amz run entity.market.stats --param term="duschablage" --param marketplace=DE
```

**各类数据支持的站点**

| 数据 | 站点 |
|---|---|
| 卖家精灵（竞品/市场样本、ASIN 反查、挖词、趋势、类目研究） | 13 站：US、JP、UK、DE、FR、IT、ES、CA、IN、MX、BR、AU、AE |
| 亚马逊商品详情、评论、搜索 | 15 站：上面 13 站加 NL、SE |
| SIF 关键词漏斗 | 13 站：US、DE、UK、JP、CA、FR、ES、IT、AU、MX、AE、BR、SA（不含 IN） |
| Rufus 问答、前台筛选维度 | 仍只有美国站 |

**随之支持多站点的分析**

- 商品 COSMO、VOC、市场 COSMO、市场 VOC、定价维度、TACOS、产品开发流程（`composite.product-development`）。
- 利润（`entity.product.finance`、利润率、资金回报）：金额都按站点当地币种计算。售价按前台含税价处理，先扣掉当地增值税/消费税再算利润，例如 UK 20%、DE 19%、JP 10%；BR 没有默认税率，需要传 `vat_rate`。美国站以外的 FBA 费用使用卖家精灵返回的当地费用，没有这项数据时会明确报缺项，不会估算。
- Listing 改写、插词、分段改写、关键词分配、Listing 审查：非英语站点会用当地语言写文案。德国站已经真实测试过，其他语言还没有。
- 方案演进、方向、前景，以及代表竞品选样：美国站以外，"月营收 5000 美元"的门槛按当天汇率换算成当地币种。方案前景用于非英语站时，需要传中文淘宝关键词 `taobao_term`。

如果返回数据和请求的站点对不上（例如要德国站却拿到了美国站的数据），会直接报错，并且不写入缓存。

## 新增：代表竞品选样 `entity.market.select_competitors`

从一个关键词市场里挑出约 16 个有代表性的竞品，最多 20 个：各方案的头部商品、已验证的新品、销量高但评分低的商品、正在起量的次新品和高价标杆。每个入选商品都附理由，另外给出递补名单，并分成"当前主流"和"正在上升"两组。

成功要素、缺口分析、改造提案三项能力在没有传 `sample_refs` 时，会先自动选样再分析，不再使用全部商品；缺口和提案按两组分别分析。`amz-product-improve` Skill 只给关键词时，会先展示选样清单。

```bash
amz run entity.market.select_competitors --param term="shower caddy"
```

## 边界

- Rufus 问答、前台筛选、新品榜和类目树仍然只能查美国站，数据服务端暂时不支持其他站点。
- 多语言 Listing 只真实测过德语，日语的字符上限仍按美国站标准。
- 美国站以外的佣金默认 15%，按类目不同可以用 `referral_rate` 覆盖。

已有安装会在 24 小时内的下一次 `amz` 命令时自动更新；立即升级可运行 `amz-update --force`。
