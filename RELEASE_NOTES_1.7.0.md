# amz-cli 1.7.0

本版合并了源码主线上 Listing 平台的接入工作。现有用法不变：数据仍直连数据服务，AI 分析仍用豆包，多站点功能照常。

## 新增：可选的 Listing 平台通道

可以改为通过 Listing 平台（listing.sellerwinner.com）取数和调用模型，用 Listing 账号登录，不需要在本机配置数据 token 或豆包 Key。

```bash
amz auth login            # 浏览器授权登录，凭证保存在 ~/.amz/auth.json
amz auth status           # 在线核验当前登录
amz auth logout           # 退出并清空本机凭证
```

登录后在 `~/.amz/config.yaml` 里打开通道：

```yaml
data_api:
  transport: listing
```

也可以只对当前终端生效：`export AMZ_TRANSPORT=listing`。不打开时仍走直连，登录不影响现有用法。

- 打开后，商品、评论、卖家精灵、SIF、淘宝、汇率、图片和 AI 分析全部经 Listing 转发。
- 本机缓存照常使用。已经发出的请求失败后不会自动重发，避免重复扣费。
- `amz doctor` 会显示当前走哪条通道，以及 Listing 是否已登录。
- 自备的 SIF / 卖家精灵 token 文件在 Listing 通道下也会随请求带上。

## 改进

- **远程服务更安全**：`amz serve http|mcp` 没有配置 token 时拒绝所有请求，以前是不校验。访问 token 可以单独在 `serve.token` 里配置，没配时仍沿用 `data_api.token`。`--no-auth` 只允许在本机地址（127.0.0.1）上使用。
- **卖家精灵返回校验更严**：返回内容缺数据，或者格式不对时，一律当作失败，不写入缓存。
- 模型名 `default` 可以直接使用，等同于 `lite`。

## 边界

- Listing 通道目前只做过离线测试，还没有用真实账号联调。
- 在 Listing 通道下查非美国站点时，站点参数会原样转给平台；平台不支持的站点会直接报错，不会自动改走直连。

已有安装会在 24 小时内的下一次 `amz` 命令时自动更新；立即升级可运行 `amz-update --force`。
