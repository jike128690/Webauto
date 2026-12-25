"""整站抓取脚本：BFS 遍历站内链接，保存 HTML 到 reports/crawl_site/ 目录。"""

import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reporting.outputs import tool_dir

BASE_URL = "https://192.168.3.185/"
SAVE_DIR = tool_dir("crawl_site")
MAX_PAGES = 300
MAX_DEPTH = 5
PAGE_TIMEOUT_MS = 15000

LOGIN_USERNAME = "admin"
LOGIN_PASSWORD = "admin"
USERNAME_SEL = "#userName"
PASSWORD_SEL = "#userPwd"
LOGIN_BTN_SEL = "#loginbtn"

SPA_VIEWS = [
    ("preview", "#preview", "实时预览"),
    ("playback", "#playbackbtn", "录像回放"),
    ("setup", "#setupbtn", "设置"),
]

SKIP_EXT = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".bmp",
    ".css",
    ".js",
    ".mjs",
    ".map",
    ".pdf",
    ".zip",
    ".rar",
    ".7z",
    ".gz",
    ".tar",
    ".mp4",
    ".mp3",
    ".avi",
    ".mkv",
    ".wav",
    ".flv",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".eot",
    ".exe",
    ".msi",
    ".apk",
    ".iso",
}
INVALID_CHARS = re.compile(r'[\\/:*?"<>|\r\n\t]')


def normalize_url(url: str) -> str:
    u = url.split("#", 1)[0]
    if u != BASE_URL and u.endswith("/"):
        u = u.rstrip("/")
    return u


def url_to_filename(url: str) -> str:
    parts = urlparse(url)
    path = parts.path
    if path in ("", "/"):
        return "index.html"
    segments = [
        INVALID_CHARS.sub("_", s) for s in path.split("/") if s not in ("", ".")
    ]
    name = "_".join(segments)
    if parts.query:
        h = hashlib.md5(parts.query.encode("utf-8")).hexdigest()[:8]
        name = f"{name}_{h}"
    return name + ".html"


def is_same_site(url: str, origin: str) -> bool:
    u = urlparse(url)
    return (u.scheme + "://" + u.netloc) == origin


def should_skip(url: str) -> bool:
    u = urlparse(url)
    if not u.path or u.path in ("#", "/#"):
        return True
    ext = Path(u.path).suffix.lower()
    if ext in SKIP_EXT:
        return True
    if u.scheme not in ("http", "https"):
        return True
    return False


def do_login(page) -> str | None:
    try:
        page.wait_for_selector(USERNAME_SEL, timeout=5000)
    except PlaywrightTimeoutError:
        return None

    (SAVE_DIR / "login.html").write_text(page.content(), encoding="utf-8")
    print("检测到登录页，正在自动登录 (admin/admin) ...")

    page.fill(USERNAME_SEL, LOGIN_USERNAME)
    page.fill(PASSWORD_SEL, LOGIN_PASSWORD)
    page.click(LOGIN_BTN_SEL)

    try:
        page.wait_for_load_state("networkidle", timeout=PAGE_TIMEOUT_MS)
    except PlaywrightTimeoutError:
        pass

    try:
        page.wait_for_selector(USERNAME_SEL, state="hidden", timeout=10000)
    except PlaywrightTimeoutError:
        print("!! 登录未成功（登录框仍在），请检查账号密码或登录方式")
        raise SystemExit(1)

    print(f"登录成功，从 {page.url} 开始抓取（登录页已存为 login.html）")
    return page.url


def save_spa_views(page, urls_file, errors_file):
    for name, selector, label in SPA_VIEWS:
        try:
            page.click(selector, timeout=5000)
            try:
                page.wait_for_load_state("networkidle", timeout=5000)
            except PlaywrightTimeoutError:
                page.wait_for_timeout(1500)

            (SAVE_DIR / f"{name}.html").write_text(page.content(), encoding="utf-8")
            urls_file.write(f"{BASE_URL}\t->\t{name}.html\t(视图:{label})\n")
            print(f"      已保存视图 -> pages\\{name}.html ({label})")
        except Exception as e:
            errors_file.write(f"视图 {label}({selector}) -> {type(e).__name__}: {e}\n")
            print(f"      视图 {label} 抓取失败: {e}")

    try:
        page.click("#preview", timeout=5000)
    except Exception:
        pass


def main():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)

    origin = urlparse(BASE_URL).scheme + "://" + urlparse(BASE_URL).netloc

    urls_file = open(SAVE_DIR / "urls.txt", "w", encoding="utf-8")
    errors_file = open(SAVE_DIR / "errors.txt", "w", encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False)
        context = browser.new_context(
            ignore_https_errors=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        )
        page = context.new_page()

        page.goto(BASE_URL, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT_MS)
        start_url = do_login(page)
        if start_url is None:
            start_url = BASE_URL
        else:
            urls_file.write(f"{BASE_URL}\t->\tlogin.html\t(登录页)\n")

        queue = [(start_url, 0)]

        save_spa_views(page, urls_file, errors_file)

        seen = set()
        url2file = {}
        taken_names = set()
        done = 0

        while queue and done < MAX_PAGES:
            url, depth = queue.pop(0)
            url = normalize_url(url)

            if url in seen:
                continue
            seen.add(url)

            base = url_to_filename(url)
            fname, n = base, 1
            while fname in taken_names:
                fname = f"{Path(base).stem}_{n}.html"
                n += 1
            taken_names.add(fname)
            url2file[url] = fname

            print(f"[{done + 1}] 深度{depth} 抓取: {url}")

            try:
                resp = page.goto(url, wait_until="networkidle", timeout=PAGE_TIMEOUT_MS)
                if resp is not None and resp.status >= 400:
                    errors_file.write(f"{url} -> HTTP {resp.status}\n")

                html = page.content()
                (SAVE_DIR / fname).write_text(html, encoding="utf-8")
                urls_file.write(f"{url}\t->\t{fname}\n")
                done += 1
                print(f"      已保存 -> pages\\{fname}")

            except PlaywrightTimeoutError:
                try:
                    html = page.content()
                    (SAVE_DIR / fname).write_text(html, encoding="utf-8")
                    urls_file.write(f"{url}\t->\t{fname}\t(超时兜底)\n")
                    errors_file.write(f"{url} -> 加载超时，已保存部分内容\n")
                    done += 1
                    print(f"      超时兜底 -> pages\\{fname}")
                except Exception as e:
                    errors_file.write(f"{url} -> 超时兜底也失败: {e}\n")
                    print(f"      失败: {e}")
            except Exception as e:
                errors_file.write(f"{url} -> {type(e).__name__}: {e}\n")
                print(f"      失败: {type(e).__name__}: {e}")

            if depth < MAX_DEPTH:
                try:
                    hrefs = page.eval_on_selector_all(
                        "a[href]", "els => els.map(e => e.href)"
                    )
                except Exception:
                    hrefs = []

                for h in hrefs:
                    if done >= MAX_PAGES:
                        break
                    h = normalize_url(h)
                    if not should_skip(h) and is_same_site(h, origin) and h not in seen:
                        seen.add(h)
                        queue.append((h, depth + 1))

    urls_file.close()
    errors_file.close()
    print(f"\n完成！共保存 {done} 个页面到: {SAVE_DIR}")
    print("URL 映射表:   pages\\urls.txt")
    print("失败记录:     pages\\errors.txt")


if __name__ == "__main__":
    main()
