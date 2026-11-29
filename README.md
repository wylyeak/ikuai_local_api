## iKuai 本地 API

支持 iKuai OS V4 的 Web 管理 API，同时兼容旧版 `Result / ErrMsg / Data` 响应。提供自定义 SSL 证书查询和更新，可用于 Let's Encrypt 续期脚本。

```bash
pipx install git+https://github.com/wylyeak/ikuai_local_api.git
ikuai_cli --help
ikuai_cli update-ssl --help
```

在运行环境中设置 `ROUTER_USERNAME` 和 `ROUTER_PASSWORD`，再执行：

```bash
export ROUTER_URL=https://router.example.com:8443
ikuai_cli query-ssl
ikuai_cli update-ssl --publickey /path/to/fullchain.pem --privatekey /path/to/privkey.pem --enable
```

`--url` 覆盖 `ROUTER_URL`，两者都优先于旧的 `--ip` / `--port`。管理端启用了 HTTP 到 HTTPS 跳转时，直接指定最终 HTTPS 地址及端口。默认验证 HTTPS 证书，可用 `REQUESTS_CA_BUNDLE` 指定受信任的 CA 文件。首次安装证书时，如果路由器仍使用无法验证的出厂证书，可在可信内网上临时使用 `--insecure`。

`query-ssl` 打印路由器返回的证书配置，可能包含私钥，请勿将其输出写入日志。
