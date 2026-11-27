# 环境变量

- `NS_CONFIG_FILE` 指向青龙容器内、由配置中心网页维护的 `nodeseek.json`。文件的 `accounts` 数组按账号保存各自的 `cookie` 字段。
- `NS_COOKIE_FILE` 指向青龙容器内的纯文本 Cookie 文件。有多个账号时，每行填一个完整 Cookie。
- `NS_COOKIE` 可直接在青龙面板填写。多账号支持换行或使用 `&` 分隔。
- `NS_RANDOM` 默认为 `true`，使用随机奖励模式。设为 `false` 可使用固定奖励模式。任务时间由青龙控制。
- `PROXY_URL` 可选，沿用已有的 HTTP 或 SOCKS5 代理设置。
- `NS_IMPERSONATE` 可选，沿用现有的 HTTP 客户端配置，默认 `chrome110`。

读取优先级为 `NS_CONFIG_FILE`、`NS_COOKIE_FILE`、`NS_COOKIE`。选定的文件缺失、无法读取或没有有效配置时，任务会报错。要改用优先级较低的来源，清空或移除优先级更高的变量。
