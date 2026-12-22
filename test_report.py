import os
import unittest
from playwright.sync_api import sync_playwright
from main import check_url, compose, deliver

ID = "19:group-test@thread.v2"
URL = "https://teams.microsoft.com/v2/#/chat/" + ID
TEXT = "TỔNG THỂ:\n- NIW:\nVấn đề khác:\n- Tổ chức & tuyển dụng:"


class Tests(unittest.TestCase):
    def test_lines(self):
        rows = [[line, "ignore"] for line in TEXT.splitlines()]
        self.assertEqual(compose(rows + [[], ["Dòng mới"], []]), TEXT + "\n\nDòng mới")

    def test_empty(self):
        for rows in [[], [["TỔNG THỂ:"]], [["report"], ["abc"]]]:
            with self.assertRaises(ValueError):
                compose(rows)

    def test_destination(self):
        check_url(URL, ID)
        for url in [URL.replace("group", "wrong"), URL.replace(".com", ".com.invalid")]:
            with self.assertRaises(ValueError):
                check_url(url, ID)

    @unittest.skipIf(os.getenv("SKIP_BROWSER") == "1", "Chromium unavailable")
    def test_simulated_chat(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("TEST_CHROMIUM"))
            page = browser.new_page()
            page.route("**/*", lambda r: r.fulfill(content_type="text/html", body="""
            <h2>GetReport</h2><div id="box" role="textbox" contenteditable="true"></div>
            <script>box.onkeydown = e => {
              if(e.key==='Enter' && !e.shiftKey) {
                e.preventDefault()
                let m=document.createElement('div')
                m.dataset.tid='message-body'
                document.body.append(m)
                m.innerText=box.innerText
                box.innerText=''
              }
            }</script>"""))
            page.goto(URL)
            deliver(page, ID, TEXT, False)
            self.assertEqual(page.locator('#box').inner_text(), '')
            deliver(page, ID, TEXT, True)
            self.assertEqual(page.locator('[data-tid]').inner_text(), TEXT)
            page.locator("#box").fill("draft")
            with self.assertRaises(ValueError):
                deliver(page, ID, TEXT, True)
            self.assertEqual(page.locator('[data-tid]').count(), 1)
            browser.close()

    def test_send_and_guards(self):
        from unittest.mock import MagicMock, patch
        for mode in ["send", "draft", "wrong", "dry", "changed"]:
            with self.subTest(mode=mode), patch("playwright.sync_api.expect"):
                p = MagicMock()
                p.url = URL if mode != "wrong" else URL.replace("group", "bad")
                editor = p.locator.return_value
                editor.inner_text.side_effect = ["draft" if mode == "draft" else "",
                                                 "changed" if mode == "changed" else TEXT]
                if mode in ["draft", "wrong", "changed"]:
                    with self.assertRaises(ValueError):
                        deliver(p, ID, TEXT, True)
                else:
                    deliver(p, ID, TEXT, mode == "send")
                keys = [call.args[0] for call in editor.press.call_args_list]
                self.assertEqual(keys.count("Enter"), int(mode == "send"))
                if mode == "send":
                    self.assertEqual(keys.count("Shift+Enter"), 3)
