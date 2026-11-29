import requests

from ikuai_api.utils import encode_pass, encode_password


class RouterError(RuntimeError):
    """The router could not complete the requested operation."""


class Router:
    def __init__(self, username, password, ip=None, port=80, *, url=None, verify=True):
        """初始化登录认证"""
        self.username = username
        self.password = password
        self.ip = ip
        self.port = port
        self.base_url = (url or f"http://{ip}:{port}").rstrip("/")

        self.session = requests.Session()
        self.session.verify = verify
        self.session.headers.update({"isAjax": "1"})
        self.__login()

    def __post(self, endpoint, payload):
        try:
            resp = self.session.post(
                f"{self.base_url}/Action/{endpoint}",
                json=payload,
                timeout=15,
                allow_redirects=False,
            )
            if resp.is_redirect:
                raise RouterError(f"{endpoint}: 管理地址发生重定向，请用 --url 指定最终管理地址")
            resp.raise_for_status()
        except requests.exceptions.RequestException as exc:
            raise RouterError(f"{endpoint}: {exc}") from exc

        try:
            result = resp.json()
        except ValueError as exc:
            raise RouterError(f"{endpoint}: 路由器返回了非 JSON 响应") from exc

        if not isinstance(result, dict):
            raise RouterError(f"{endpoint}: 无法识别路由器的响应格式")
        if "code" in result:
            if type(result["code"]) is int and result["code"] == 0:
                return result["results"] if "results" in result else result.get("result")
            code, message = result["code"], result.get("message")
        else:
            code, message = result.get("Result"), result.get("ErrMsg")
            if message == "Success" and (endpoint != "login" or code == 10000):
                return result.get("Data")
        raise RouterError(f"{endpoint}: {message or '路由器请求失败'} ({code})")

    def __login(self):
        self.__post("login", {
            "username": self.username,
            "passwd": encode_password(self.password),
            "pass": encode_pass(self.password),
            "remember_password": "",
            "mod-passwd": 1,
        })

    def call(self, action, func_name, param):
        return self.__post("call", {
            "action": action,
            "func_name": func_name,
            "param": param,
        })
