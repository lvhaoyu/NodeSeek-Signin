# 青龙面板

1. 在青龙的 Python 依赖管理中安装 `curl_cffi`。
2. 将本项目的 `nodeseek_sign.py` 上传到青龙的脚本管理，例如保存为 `nodeseek_sign.py`。已有任务可以直接替换它当前使用的脚本。
3. 从已登录 NodeSeek 的浏览器开发者工具中，复制发往 NodeSeek 的请求里的完整 `Cookie` 请求头值。将它保存到配置中心网页，或设为青龙的 `NS_COOKIE` 环境变量。
4. 在青龙中创建或更新定时任务。脚本在脚本管理根目录时，命令可填 `task nodeseek_sign.py`。保存后手动运行一次查看日志。

## 从配置中心网页读取 Cookie

在配置中心的「应用概览」进入「NodeSeek」，粘贴 Cookie 并点击「保存配置」。配置中心把它写入数据目录下的 `nodeseek.json`。在青龙 Docker 中只读挂载该数据目录，例如在青龙服务的 `volumes` 中添加下面的条目。

```yaml
volumes:
  - /NAS/实际路径/config-center/data:/ql/data/config-center:ro
```

将青龙面板的 `NS_CONFIG_FILE` 设为 `/ql/data/config-center/nodeseek.json`。请挂载目录，因为网页保存时会替换 JSON 文件。Cookie 过期后在网页更新即可，青龙下次运行会读取新值。

其他变量和加载优先级见[环境变量说明](../configuration/config.md)。
