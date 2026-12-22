import argparse
import base64
import json
import os
import re
import sys
import zlib
from urllib.parse import quote, unquote, urlsplit

CHAT = "GetReport"
RANGE = "'tổng thể'!A1:A"


def compose(rows):
    lines = [str(row[0]).strip() if row else "" for row in rows]
    text = "\n".join(lines).strip()
    if not text or text.splitlines()[0].casefold() != "tổng thể:" or not any(lines[1:]):
        raise ValueError("Kiểm tra tab tổng thể và tiêu đề A1.")
    return text


def read_sheet():
    from google.oauth2.service_account import Credentials
    from google.auth.transport.requests import AuthorizedSession

    sid = os.environ["SPREADSHEET_ID"].strip()
    if not re.fullmatch(r"[\w-]+", sid):
        raise ValueError("SPREADSHEET_ID")
    info = json.loads(os.environ["GOOGLE_CREDENTIALS"])
    credentials = Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"])
    url = f"https://sheets.googleapis.com/v4/spreadsheets/{sid}/values/"
    with AuthorizedSession(credentials) as client:
        response = client.get(url + quote(RANGE, safe=""), timeout=30)
        response.raise_for_status()
        return compose(response.json().get("values", []))


def check_url(url, chat_id):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname != "teams.microsoft.com"
            or not re.fullmatch(r"19:[a-zA-Z0-9._-]+@thread\.v2", chat_id)
            or chat_id not in unquote(parsed.path + "#" + parsed.fragment)):
        raise ValueError("Sai URL hoặc ID nhóm Teams.")


def normalized(text):
    return " ".join(text.split())


def deliver(page, chat_id, text, send):
    from playwright.sync_api import expect

    title = page.locator('[data-tid="chat-title"]:visible, '
                         '[data-tid="chat-header-title"]:visible, '
                         'h1:visible, h2:visible, [role="heading"]:visible').filter(
        has_text=re.compile(r"^\s*GetReport\s*$")).first
    editor = page.locator('[contenteditable="true"][role="textbox"]:visible')
    title.wait_for(timeout=60000)
    editor.wait_for(timeout=30000)
    check_url(page.url, chat_id)
    if normalized(editor.inner_text()):
        raise ValueError("Có bản nháp.")
    if not send:
        print("Đã kiểm tra tiêu đề và ô soạn, chưa gửi.")
        return
    count_js = """() => [...document.querySelectorAll(
        '[data-tid="chat-pane-message"],[data-tid="message-body"]')]
        .filter(el => el.getClientRects().length &&
            el.innerText.replace(/\\s+/g, ' ').trim().includes(n.text)).length"""
    old = page.evaluate("n => (" + count_js + ")()", {"text": normalized(text)})
    editor.click()
    for index, line in enumerate(text.split("\n")):
        if index:
            editor.press("Shift+Enter")
        if line:
            page.keyboard.insert_text(line)
    if normalized(editor.inner_text()) != normalized(text):
        raise ValueError("Sai nội dung.")
    expect(title).to_be_visible()
    check_url(page.url, chat_id)
    editor.press("Enter")
    expect(editor).to_have_text("", timeout=12000)
    page.wait_for_function("n => (" + count_js + ")() > n.old",
                           arg={"old": old, "text": normalized(text)}, timeout=20000)
    print("Đã thấy tin mới trong giao diện GetReport.")


def run():
    from playwright.sync_api import sync_playwright
    parser = argparse.ArgumentParser()
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()
    text = read_sheet()
    print(f"Đã đọc {len(text.splitlines())} dòng.")
    url = os.environ["TEAMS_CHAT_URL"].strip()
    chat_id = re.search(r"19:[a-zA-Z0-9._-]+@thread\.v2", unquote(url))[0]
    check_url(url, chat_id)
    state = json.loads(zlib.decompress(base64.b64decode(os.environ["TEAMS_SESSION"])))
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            ctx = browser.new_context(storage_state=state)
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=90000)
            deliver(page, chat_id, text, args.send)
        finally:
            browser.close()


if __name__ == "__main__":
    try:
        run()
    except Exception as error:
        print(f"Lỗi {type(error).__name__}. Kiểm tra Sheet, phiên SAM, ID chat và giao diện Teams. "
              "Xem nhóm trước khi chạy lại để tránh gửi trùng.", file=sys.stderr)
        sys.exit(1)
