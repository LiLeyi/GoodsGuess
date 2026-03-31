import hashlib
import json
import time

import requests


class TaobaoApiMixin:
    def build_payload(self, page_no, page_size):
        payload = dict(self.payload_template)
        payload["pageNo"] = page_no
        payload["pageSize"] = page_size
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    def build_signed_params(self, data):
        t = str(int(time.time() * 1000))
        token = self.cookies["_m_h5_tk"].split("_", 1)[0]
        sign_base = f"{token}&{t}&{self.app_key}&{data}"
        sign = hashlib.md5(sign_base.encode("utf-8")).hexdigest()

        params = dict(self.params_template)
        params["t"] = t
        params["sign"] = sign
        params["data"] = data
        return params

    def refresh_mtop_token(self):
        with self._token_lock:
            data = self.build_payload(page_no=1, page_size=1)
            params = dict(self.params_template)
            params["t"] = "1"
            params["sign"] = "x"
            params["data"] = data

            response = requests.get(
                self.api_url,
                params=params,
                cookies=self.cookies,
                headers=self.headers,
                timeout=20,
            )
            response.raise_for_status()

            refreshed = response.cookies.get_dict()
            token = refreshed.get("_m_h5_tk")
            token_enc = refreshed.get("_m_h5_tk_enc")
            if not token or not token_enc:
                raise RuntimeError("Failed to refresh Taobao mtop token")

            self.cookies.update(refreshed)

    def request_home_feed(self, data, allow_retry=True):
        params = self.build_signed_params(data)
        response = requests.get(
            self.api_url,
            params=params,
            cookies=self.cookies,
            headers=self.headers,
            timeout=20,
        )

        if allow_retry and "FAIL_SYS_TOKEN_EXOIRED" in response.text:
            self.refresh_mtop_token()
            return self.request_home_feed(data, allow_retry=False)

        response.raise_for_status()
        return response

    def parse_jsonp(self, text):
        start = text.find("(")
        end = text.rfind(")")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("Illegal JSONP response")
        return json.loads(text[start + 1 : end].strip())

    def getResponse(self, page_no=1, page_size=20):
        data = self.build_payload(page_no, page_size)
        response = self.request_home_feed(data)
        self.response = response
        return response

    def getData(self):
        if self.response is None:
            print("No response, please use getResponse() first")
            return (False, None)

        try:
            parsed = self.parse_jsonp(self.response.text)
            ret = parsed.get("ret", [])
            if not any(str(item).startswith("SUCCESS") for item in ret):
                raise ValueError("; ".join(ret) or "Unknown response")

            print("getData Success")
            self.data_after_get = (True, parsed)
            return self.data_after_get
        except Exception as e:
            print(e)
            print("getData Failed")
            self.data_after_get = (False, self.response.text)
            return self.data_after_get
