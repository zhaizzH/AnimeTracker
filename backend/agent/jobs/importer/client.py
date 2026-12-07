
import logging
import os
import time
from typing import Any, Iterator, Optional

import requests

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://api.bgm.tv"

class BangumiClient:

    def __init__(self, access_token: str = "", user_agent: str = "zhaizzH/AnimeTracker",
                 request_delay: float = 0, base_url: str | None = None):
        self._base_url = base_url or os.getenv("BANGUMI_BASE_URL", DEFAULT_BASE_URL)
        self._session = requests.Session()
        self._session.headers.update({
            "User-Agent": user_agent,
        })
        if access_token:
            self._session.headers["Authorization"] = f"Bearer {access_token}"
        self._access_token = access_token
        self._request_delay = request_delay

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{self._base_url}{path}"
        timeout = kwargs.pop("timeout", 30)

        for attempt in range(3):
            try:
                resp = self._session.request(method, url, timeout=timeout, **kwargs)
                if resp.status_code == 429:
                    retry_after = int(resp.headers.get("Retry-After", str(2 ** attempt)))
                    logger.warning("429 触发限流，等待 %ds（第 %d 次尝试）", retry_after, attempt + 1)
                    time.sleep(retry_after)
                    continue
                resp.raise_for_status()
                result = resp.json()
                if self._request_delay:
                    time.sleep(self._request_delay)
                return result
            except requests.exceptions.Timeout:
                logger.warning("请求 %s 超时（第 %d 次尝试）", path, attempt + 1)
                if attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                raise
            except requests.exceptions.HTTPError as e:
                if e.response is not None and e.response.status_code in (502, 503, 504):
                    logger.warning("%s 返回 %d（第 %d 次尝试）", path, e.response.status_code, attempt + 1)
                    time.sleep(2 ** attempt)
                    continue
                if e.response is not None and e.response.status_code == 404:
                    raise
                raise

        raise RuntimeError(f"请求 {path} 失败，已达最大重试次数")

    def get_subject(self, subject_id: int) -> dict:
        return self._request("GET", f"/v0/subjects/{subject_id}")

    def get_episodes(self, subject_id: int, type: Optional[int] = None, limit: int = 200, offset: int = 0) -> dict:
        params = {"subject_id": subject_id, "limit": limit, "offset": offset}
        if type is not None:
            params["type"] = type
        return self._request("GET", "/v0/episodes", params=params)

    def get_all_episodes(self, subject_id: int, limit: int = 200) -> list[dict]:
        if limit < 1:
            raise ValueError("剧集分页 limit 必须为正数")
        offset = 0
        episodes: list[dict] = []
        while True:
            page = self.get_episodes(subject_id, limit=limit, offset=offset)
            if not isinstance(page, dict):
                raise ValueError("episodes 响应必须是对象")
            items = page.get("data") or []
            if not isinstance(items, list):
                raise ValueError("episodes.data 响应必须是列表")
            total = page.get("total")
            if not isinstance(total, int) or total < 0:
                raise ValueError("episodes 响应缺少有效的 total")
            if offset > total or offset + len(items) > total:
                raise ValueError("episodes 响应计数不一致")
            episodes.extend(items)
            offset += len(items)
            if not items:
                if offset < total:
                    raise ValueError("episodes 响应在达到 total 前结束")
                return episodes
            if offset >= total:
                return episodes

    def get_subject_persons(self, subject_id: int) -> list[dict]:
        return self._request("GET", f"/v0/subjects/{subject_id}/persons")

    def browse_subjects(self, type: int = 2, year: Optional[int] = None,
                        month: Optional[int] = None, offset: int = 0,
                        limit: int = 25) -> dict:
        params = {"type": type, "offset": offset, "limit": limit}
        if year is not None:
            params["year"] = year
        if month is not None:
            params["month"] = month
        return self._request("GET", "/v0/subjects", params=params)

    def iter_subject_ids(self, subject_type: int = 2, limit: int = 100) -> Iterator[int]:
        offset = 0
        seen = set()
        while True:
            page = self.browse_subjects(type=subject_type, offset=offset, limit=limit)
            items = page.get("data") or []
            for item in items:
                subject_id = item.get("id")
                if subject_id and subject_id not in seen:
                    seen.add(subject_id)
                    yield subject_id
            offset += len(items)
            if not items or offset >= int(page.get("total") or 0):
                return

    def search_subjects(self, keyword: str, filter: Optional[dict] = None,
                        limit: int = 25, offset: int = 0) -> dict:
        body = {"keyword": keyword, "limit": limit, "offset": offset}
        if filter:
            body["filter"] = filter
        return self._request("POST", "/v0/search/subjects", json=body)

    def get_calendar(self) -> list:
        return self._request("GET", "/calendar")

    def get_relations(self, subject_id: int) -> list[dict]:
        return self._request("GET", f"/v0/subjects/{subject_id}/subjects")

    def get_subject_characters(self, subject_id: int) -> list[dict]:
        return self._request("GET", f"/v0/subjects/{subject_id}/characters")

    def get_person(self, person_id: int) -> dict:
        return self._request("GET", f"/v0/persons/{person_id}")

    def get_character(self, character_id: int) -> dict:
        return self._request("GET", f"/v0/characters/{character_id}")
