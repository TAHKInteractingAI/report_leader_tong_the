import os
import json
import zlib
import base64
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .browser import get_driver, display_screenshot, save_screenshot


def dismiss_teams_popups(driver):
    try:
        web_btns = driver.find_elements(
            By.XPATH,
            '//button[contains(., "Open Teams on the web") or contains(., "Mở Teams trên web")] | '
            '//a[contains(., "Open Teams on the web") or contains(., "Mở Teams trên web")] | '
            '//button[contains(text(), "Use the web app") or contains(text(), "Dùng ứng dụng web")] | '
            '//a[contains(text(), "Use the web app") or contains(text(), "Dùng ứng dụng web")]',
        )
        for btn in web_btns:
            try:
                if btn.is_displayed():
                    driver.execute_script("arguments[0].click();", btn)
                    time.sleep(2)
            except Exception:
                pass
    except Exception:
        pass

    try:
        close_banner_btns = driver.find_elements(
            By.XPATH,
            '//button[contains(@aria-label, "Dismiss") or contains(@aria-label, "Đóng") or contains(@aria-label, "Close") '
            'or contains(., "Dismiss") or contains(., "Not now") or contains(., "Got it") or contains(., "Không phải lúc này")] '
            '| //div[contains(., "desktop notifications")]//button[contains(@aria-label, "Close") or contains(@aria-label, "Dismiss") or text()="X"]',
        )
        for btn in close_banner_btns:
            try:
                if btn.is_displayed():
                    driver.execute_script("arguments[0].click();", btn)
                    time.sleep(0.5)
            except Exception:
                pass
    except Exception:
        pass


def ensure_chat_tab(driver):
    dismiss_teams_popups(driver)
    try:
        chat_btn = WebDriverWait(driver, 8).until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    '//button[contains(@data-tid, "app-bar-chat") '
                    'or contains(@aria-label, "Chat") '
                    'or contains(@aria-label, "Trò chuyện")] '
                    '| //div[@role="tab"][contains(@data-tid, "app-bar-chat") or contains(@aria-label, "Chat") or contains(@aria-label, "Trò chuyện")] '
                    '| //a[@role="tab"][contains(@data-tid, "app-bar-chat") or contains(@aria-label, "Chat") or contains(@aria-label, "Trò chuyện")]',
                )
            )
        )
        driver.execute_script("arguments[0].click();", chat_btn)
        time.sleep(2)
    except Exception as e:
        print(f"ℹ️ Tab Chat có thể đã chọn sẵn: {e}")


def get_chat_editor(driver, timeout: int = 20):
    editor_xpaths = [
        '//div[@data-tid="ckeditor-replyConversation"]//div[@contenteditable="true"]',
        '//div[contains(@class, "ck-editor__editable")]',
        '//div[@data-tid="ckeditor-replyConversation"]',
        '//div[@data-tid="chat-pane-compose"]//div[@contenteditable="true"]',
        '//div[@role="main"]//div[@contenteditable="true"]',
        '//div[@contenteditable="true"]',
    ]
    start = time.time()
    while time.time() - start < timeout:
        for xpath in editor_xpaths:
            try:
                for el in driver.find_elements(By.XPATH, xpath):
                    if el.is_displayed():
                        aria = (el.get_attribute("aria-label") or "").lower()
                        placeholder = (el.get_attribute("placeholder") or "").lower()
                        data_tid = (el.get_attribute("data-tid") or "").lower()
                        if any(
                            k in aria or k in placeholder or k in data_tid
                            for k in ["search", "filter", "tìm kiếm", "lọc", "sticky-filter"]
                        ):
                            continue
                        return el
            except Exception:
                pass
        time.sleep(1)
    return None


def _activate_chat_item(driver, item_el) -> bool:
    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", item_el)
        time.sleep(0.5)
    except Exception:
        pass

    click_target = item_el
    try:
        sub_targets = item_el.find_elements(
            By.XPATH,
            './/span[string-length(normalize-space(text())) > 2] | .//button | .//a | .//*[@role="button"]',
        )
        if sub_targets:
            click_target = sub_targets[0]
    except Exception:
        pass

    try:
        ActionChains(driver).move_to_element(click_target).pause(0.2).click().perform()
    except Exception:
        try:
            click_target.click()
        except Exception:
            pass

    try:
        driver.execute_script(
            """
            const el = arguments[0], parent = arguments[1];
            el.focus(); el.click();
            if (parent && parent !== el) parent.click();
            """,
            click_target,
            item_el,
        )
    except Exception:
        pass

    try:
        item_el.send_keys(Keys.ENTER)
    except Exception:
        pass
    return True


def _pick_chat_candidate(elements, clean_chat_name: str):
    candidates = []
    for el in elements:
        try:
            if not el.is_displayed():
                continue
            lines = [x.strip() for x in el.text.splitlines() if x.strip()]
            if lines and lines[0] in ["Unread", "Chưa đọc"]:
                lines.pop(0)
            if not lines:
                continue
            txt = lines[0]
            aria_label = el.get_attribute("aria-label") or ""
            title_attr = el.get_attribute("title") or ""
            target_str = (txt + " " + aria_label + " " + title_attr).casefold()
            candidates.append((el, txt, target_str))
        except Exception:
            continue

    # 1. Khớp chính xác tên
    matched = next((c for c in candidates if c[1].strip().casefold() == clean_chat_name), None)
    # 2. Khớp chứa đủ tên trong text / aria-label / title
    if not matched:
        matched = next((c for c in candidates if clean_chat_name in c[2]), None)
    # 3. Khớp khi danh sách bên trái bị cắt bằng dấu '...'
    if not matched:
        for c in candidates:
            prefix = c[1].strip().rstrip(".").strip().casefold()
            if len(prefix) >= 12 and clean_chat_name.startswith(prefix):
                matched = c
                break
    return matched


def open_chat(driver, chat_name: str) -> bool:
    ensure_chat_tab(driver)
    dismiss_teams_popups(driver)

    chat_item_xpath = (
        '//*[contains(@data-tid, "chat-list-item") '
        'or contains(@data-tid, "chat-item") '
        'or @data-item-type="chat" '
        'or @role="listitem" '
        'or @role="treeitem"]'
    )
    clean_chat_name = chat_name.strip().casefold()

    try:
        WebDriverWait(driver, 8).until(
            EC.presence_of_element_located((By.XPATH, chat_item_xpath))
        )
        groups = driver.find_elements(By.XPATH, chat_item_xpath)
        matched = _pick_chat_candidate(groups, clean_chat_name)

        if matched:
            g, txt, _ = matched
            print(f"👉 Tìm thấy nhóm trong danh sách: '{txt}'. Đang kích hoạt...")
            _activate_chat_item(driver, g)
            editor = get_chat_editor(driver, timeout=15)
            if editor:
                display_screenshot(driver, "after_opening_chat.png")
                print(f"📂 Đã mở đúng nhóm: {chat_name}")
                return True
    except Exception as e:
        print(f"ℹ️ Quét danh sách ngoài ({e}). Chuyển sang tìm qua Filter...")

    # Tìm qua thanh Filter (hỗ trợ tiếng Việt có dấu qua .casefold() và dự phòng khi có dấu '*')
    try:
        try:
            filter_icon = driver.find_element(
                By.XPATH,
                '//button[@data-testid="simple-collab-left-rail-header-sticky-filter-v2-button"]'
                ' | //button[contains(@aria-keyshortcuts, "Ctrl+Shift+F")]'
                ' | //button[contains(@aria-label, "Filter") or contains(@aria-label, "Lọc")]',
            )
            driver.execute_script("arguments[0].click();", filter_icon)
            time.sleep(1)
        except Exception:
            pass

        search = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    '//input[@data-testid="simple-collab-left-rail-sticky-filter-input"]'
                    ' | //input[@id="simple-collab-left-rail-sticky-filter-input-id"]'
                    ' | //input[contains(@placeholder, "Filter") or contains(@placeholder, "Lọc")]',
                )
            )
        )

        keywords = [chat_name]
        short_kw = chat_name.split("*")[0].split(".")[0].strip()
        if short_kw and short_kw not in keywords:
            keywords.append(short_kw)
        if "tổng thể" in clean_chat_name and "Tổng Thể" not in keywords:
            keywords.append("Tổng Thể")

        matched_filtered = None
        for kw in keywords:
            search.click()
            search.send_keys(Keys.CONTROL + "a")
            search.send_keys(Keys.BACKSPACE)
            print(f"🔍 Đang lọc danh sách với từ khóa: '{kw}'...")
            search.send_keys(kw)
            time.sleep(3)

            filtered_items = driver.find_elements(By.XPATH, chat_item_xpath)
            matched_filtered = _pick_chat_candidate(filtered_items, clean_chat_name)
            if matched_filtered:
                break

        if not matched_filtered:
            raise RuntimeError(f"Không tìm thấy nhóm '{chat_name}' trong kết quả Filter.")

        filtered_result, txt, _ = matched_filtered
        print(f"👉 Chọn nhóm từ Filter: '{txt}'")
        _activate_chat_item(driver, filtered_result)
        editor = get_chat_editor(driver, timeout=15)
        if editor:
            display_screenshot(driver, "after_opening_chat.png")
            print(f"📂 Đã mở nhóm qua thanh Filter: {chat_name}")
            return True

        raise RuntimeError(f"Khung chat chưa sẵn sàng sau khi chọn '{chat_name}'")
    except Exception as e:
        display_screenshot(driver, "open_chat_error.png")
        print(f"❌ Lỗi khi mở chat '{chat_name}' (URL: {driver.current_url}): {e}")
        return False


def send_message(driver, message: str, dry_run: bool = False) -> bool:
    try:
        message_box = get_chat_editor(driver, timeout=20)
        if not message_box:
            raise RuntimeError("Không tìm thấy ô soạn thảo tin nhắn trong khung chat!")

        existing_draft = (message_box.text or "").replace("\xa0", " ").strip()
        if existing_draft:
            raise RuntimeError("Ô soạn tin nhắn đang có sẵn bản nháp, hủy gửi để tránh nối nhầm!")

        if dry_run:
            display_screenshot(driver, "dry_run_ready.png")
            print("✅ [DRY-RUN] Đã mở đúng nhóm và kiểm tra ô nhập sạch sẽ, chưa gửi tin.")
            return True

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'}); arguments[0].focus();", message_box
        )
        time.sleep(1)
        message_box.click()

        lines = message.split("\n")
        total_lines = len(lines)
        for i, line in enumerate(lines):
            if line:
                try:
                    message_box.send_keys(line)
                except Exception:
                    safe_line = "".join(c for c in line if ord(c) <= 0xFFFF)
                    message_box.send_keys(safe_line)
            if i < total_lines - 1:
                message_box.send_keys(Keys.SHIFT, Keys.ENTER)

        display_screenshot(driver, "after_typing_message.png")
        time.sleep(2)

        sent = False
        try:
            send_btns = driver.find_elements(
                By.XPATH,
                '//button[@data-tid="chatPane-send-message-button"] '
                '| //button[contains(@aria-label, "Send") or contains(@aria-label, "Gửi")]',
            )
            for btn in send_btns:
                if btn.is_displayed():
                    try:
                        ActionChains(driver).move_to_element(btn).pause(0.2).click().perform()
                        sent = True
                        break
                    except Exception:
                        driver.execute_script("arguments[0].click();", btn)
                        sent = True
                        break
        except Exception:
            pass

        if not sent:
            message_box.send_keys(Keys.ENTER)

        time.sleep(3)
        display_screenshot(driver, "after_sending_message.png")
        print("✅ Đã gửi thành công mẫu báo cáo tổng thể lên nhóm Teams!")
        return True
    except Exception as e:
        print(f"❌ Lỗi khi gửi tin nhắn: {e}")
        display_screenshot(driver, "send_message_error.png")
        return False


def _load_session_data():
    encoded = os.getenv("TEAMS_SESSION")
    if not encoded and os.path.exists("teams_session.txt"):
        with open("teams_session.txt", "r", encoding="utf-8") as f:
            encoded = f.read().strip()
    if not encoded:
        return None
    raw_bytes = zlib.decompress(base64.b64decode(encoded))
    return json.loads(raw_bytes.decode("utf-8"))


def login():
    session_data = _load_session_data()
    if not session_data:
        print("❌ Không tìm thấy TEAMS_SESSION hoặc file teams_session.txt của bot SAM!")
        return None

    driver = None
    try:
        driver = get_driver()
        print("⏳ Đang nạp TEAMS_SESSION đăng nhập tài khoản bot SAM...")

        driver.execute_cdp_cmd("Network.enable", {})
        allowed_keys = {
            "name", "value", "domain", "path", "secure", "httpOnly", "sameSite", "expires", "priority"
        }
        clean_cookies = []
        for c in session_data.get("cookies", []):
            item = {k: v for k, v in c.items() if k in allowed_keys and v is not None}
            if item.get("expires", 1) <= 0:
                item.pop("expires", None)
            clean_cookies.append(item)

        driver.execute_cdp_cmd("Network.setCookies", {"cookies": clean_cookies})
        driver.get("https://teams.live.com/v2/")
        time.sleep(3)

        local_storage = session_data.get("localStorage", {})
        if local_storage:
            for k, v in local_storage.items():
                driver.execute_script(
                    "window.localStorage.setItem(arguments[0], arguments[1]);", k, v
                )
            driver.get("https://teams.live.com/v2/")

        try:
            sso_btn = WebDriverWait(driver, 6).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//button[contains(., "Sign in")] | //button[contains(., "Đăng nhập")]')
                )
            )
            sso_btn.click()
        except Exception:
            pass

        try:
            WebDriverWait(driver, 8).until(
                EC.presence_of_element_located((By.XPATH, '//*[contains(text(), "Retry")]'))
            )
            driver.execute_script("window.location.replace('https://teams.live.com/v2/');")
        except Exception:
            pass

        print("⏳ Đang chờ giao diện Teams nạp xong (tối đa 75s)...")
        start_wait = time.time()
        max_wait = 75
        while time.time() - start_wait < max_wait:
            current_url = (driver.current_url or "").lower()
            dismiss_teams_popups(driver)

            is_login_domain = any(
                d in current_url
                for d in ("login.microsoftonline.com", "login.live.com", "account.live.com")
            )
            chat_indicators = driver.find_elements(
                By.XPATH,
                '//button[contains(@data-tid, "app-bar-chat") or contains(@aria-label, "Chat") or contains(@aria-label, "Trò chuyện")] '
                '| //div[@role="tablist"] '
                '| //div[contains(@data-tid, "chat-list-item") or contains(@data-tid, "chat-item")] '
                '| //*[@role="treeitem" or @role="listitem"]',
            )
            if chat_indicators and not is_login_domain:
                print(f"✅ Tài khoản bot SAM đã sẵn sàng sau {int(time.time() - start_wait)}s!")
                dismiss_teams_popups(driver)
                save_screenshot(driver, "after_login_success.png")
                return driver
            time.sleep(3)

        save_screenshot(driver, "login_timeout_error.png")
        print(f"❌ Hết thời gian chờ {max_wait}s (có thể session hết hạn). URL: {driver.current_url}")
        driver.quit()
        return None
    except Exception as e:
        print(f"❌ Đăng nhập bằng Session thất bại: {e}")
        if driver:
            save_screenshot(driver, "login_error.png")
            try:
                driver.quit()
            except Exception:
                pass
        return None