import typer

from ikuai_api.api import Router, RouterError
from ikuai_api.utils import encode_ssl, ssl_read

app = typer.Typer()


def call_router(username, password, ip, port, url, insecure, action, params):
    if not url and not ip:
        raise typer.BadParameter("请通过 --url 或 --ip 指定路由器管理地址")
    try:
        router = Router(username, password, ip, port, url=url, verify=not insecure)
        return router.call(action, "key_manager", params)
    except RouterError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from exc


@app.command()
def query_ssl(
    username: str = typer.Option(..., help="用户名", envvar="ROUTER_USERNAME"),
    password: str = typer.Option(..., help="密码", envvar="ROUTER_PASSWORD", hide_input=True, prompt="Password"),
    ip: str = typer.Option(None, help="IP", envvar="ROUTER_IP"),
    port: int = typer.Option(80, help="HTTP 端口"),
    url: str = typer.Option(None, help="完整管理地址，例如 https://192.168.1.1:8443", envvar="ROUTER_URL"),
    insecure: bool = typer.Option(True, "--insecure/--no-insecure", help="跳过 HTTPS 证书验证"),
):
    result = call_router(username, password, ip, port, url, insecure, "show", {})
    typer.echo(result)


@app.command()
def update_ssl(
    username: str = typer.Option(..., help="用户名", envvar="ROUTER_USERNAME"),
    password: str = typer.Option(..., help="密码", envvar="ROUTER_PASSWORD", hide_input=True, prompt="Password"),
    ip: str = typer.Option(None, help="IP", envvar="ROUTER_IP"),
    port: int = typer.Option(80, help="HTTP 端口"),
    publicKey: str = typer.Option(..., "--publickey", "--publicKey", help="public key"),
    privateKey: str = typer.Option(..., "--privatekey", "--privateKey", help="private key"),
    enable: bool = typer.Option(..., help="是否启用"),
    url: str = typer.Option(None, help="完整管理地址，例如 https://192.168.1.1:8443", envvar="ROUTER_URL"),
    insecure: bool = typer.Option(True, "--insecure/--no-insecure", help="跳过 HTTPS 证书验证"),
):
    params = {
        "ca": encode_ssl(ssl_read(publicKey)),
        "comment": "",
        "enabled": "yes" if enable else "no",
        "id": 1,
        "key": encode_ssl(ssl_read(privateKey)),
    }
    call_router(username, password, ip, port, url, insecure, "save", params)
    typer.echo("证书更新成功")
