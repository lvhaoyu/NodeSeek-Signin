import json
import os
from pathlib import Path

from curl_cffi import requests


def load_cookies():
    source = "NS_CONFIG_FILE"
    cookie_file = os.getenv(source, "").strip()
    if not cookie_file:
        source = "NS_COOKIE_FILE"
        cookie_file = os.getenv(source, "").strip()
    if cookie_file:
        try:
            raw_cookies = Path(cookie_file).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError, ValueError) as error:
            raise ValueError(f"无法读取 {source}，请检查文件路径、权限和编码。") from error
    else:
        raw_cookies = os.getenv("NS_COOKIE", "").replace("&", "\n")
        source = "NS_COOKIE"

    if source == "NS_CONFIG_FILE":
        cookies = config_cookies(raw_cookies)
    else:
        cookies = [line.strip() for line in raw_cookies.splitlines() if line.strip()]
    if not cookies:
        raise ValueError(f"{source} 中没有 Cookie，请填入有效的 NodeSeek Cookie。")
    return cookies


def config_cookies(raw_config):
    try:
        config = json.loads(raw_config)
    except json.JSONDecodeError as error:
        raise ValueError("NS_CONFIG_FILE 不是有效的 JSON。") from error
    if not isinstance(config, dict) or not isinstance(config.get("accounts"), list):
        raise ValueError("NS_CONFIG_FILE 缺少 accounts 账号列表。")

    cookies = []
    for account in config["accounts"]:
        cookie = account.get("cookie", "") if isinstance(account, dict) else None
        if not isinstance(cookie, str) or len(cookie.splitlines()) > 1:
            raise ValueError("NS_CONFIG_FILE 的每个账号须使用单行 Cookie。")
        if cookie.strip():
            cookies.append(cookie.strip())
    return cookies


def sign(cookie, random_mode, proxy, impersonate):
    try:
        response = requests.post(
            "https://www.nodeseek.com/api/attendance",
            params={"random": random_mode},
            headers={
                "Cookie": cookie,
                "Origin": "https://www.nodeseek.com",
                "Referer": "https://www.nodeseek.com/board",
            },
            json={},
            timeout=25,
            proxy=proxy,
            impersonate=impersonate,
            allow_redirects=False,
        )
    except requests.RequestsError:
        return "failure", "网络请求失败，请检查青龙容器的网络或代理。"

    status = response.status_code
    if status == 401:
        return "failure", "Cookie 已失效，请更新。"
    if status == 403:
        return "failure", "NodeSeek 拒绝了请求（HTTP 403）。"
    http_error = f"NodeSeek 返回 HTTP {status}。"
    if not 200 <= status < 300 and status not in (404, 500):
        return "failure", http_error

    try:
        data = response.json()
    except ValueError:
        data = None
    msg = str(data.get("message") or "") if isinstance(data, dict) else ""
    msg = " ".join(msg.replace(cookie, "[已隐藏]").split())
    # NodeSeek can return HTTP 500 for a repeat check-in.
    if status == 500:
        if msg == "今天已完成签到，请勿重复操作":
            return "already", f"{msg}（HTTP 500）"
        if isinstance(data, dict):
            detail = "JSON 响应未确认签到"
            api_status = data.get("status")
            if type(api_status) is int and 100 <= api_status <= 599:
                detail += f"，业务状态 {api_status}"
        elif response.headers.get("Content-Type", "").lower().startswith("text/html"):
            detail = "返回了 HTML 错误页"
        else:
            detail = "响应中没有可识别的 JSON 签到结果"
        return "failure", f"NodeSeek 返回 HTTP 500（{detail}）。"

    if not isinstance(data, dict):
        return "failure", f"NodeSeek 返回了无法识别的响应（HTTP {status}）。"
    if data.get("status") == 404 or "请先登录" in msg:
        return "failure", "Cookie 已失效，请更新。"
    if status == 404:
        return "failure", http_error
    if "已完成签到" in msg or "已签到" in msg:
        return "already", msg
    if data.get("success") or "鸡腿" in msg:
        return "success", msg or "NodeSeek 已确认签到。"
    return "failure", msg or "NodeSeek 未确认签到。"


def main():
    try:
        cookies = load_cookies()
    except ValueError as error:
        print(error)
        return 1

    random_mode = os.getenv("NS_RANDOM", "true").strip().lower()
    if random_mode not in ("true", "false"):
        print("NS_RANDOM 只能设置为 true 或 false。")
        return 1

    proxy = os.getenv("PROXY_URL", "").strip() or None
    impersonate = os.getenv("NS_IMPERSONATE", "").strip() or "chrome110"
    labels = {"success": "签到成功", "already": "今日已签到", "failure": "签到失败"}
    failed = False
    for index, cookie in enumerate(cookies, start=1):
        result, message = sign(cookie, random_mode, proxy, impersonate)
        print(f"账号 {index} {labels[result]}：{message}")
        if result == "failure":
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
