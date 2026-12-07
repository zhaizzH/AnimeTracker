
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator

import yaml

HTTP_METHODS = ("get", "post", "put", "delete", "patch", "head", "options")

_PLACEHOLDER_RE = re.compile(r"^\{[^{}]+\}$")

class ContractError(Exception):
    pass

class PathAmbiguousError(ContractError):
    pass

class PathNotFoundError(ContractError):
    pass

def repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "docs" / "spec" / "openapi.yaml").is_file():
            return parent
    raise ContractError(
        "找不到仓库根：从 tests/contracts 向上未发现 docs/spec/openapi.yaml"
    )

def contract_path() -> Path:
    return repo_root() / "docs" / "spec" / "openapi.yaml"

@lru_cache(maxsize=1)
def load_contract() -> dict[str, Any]:
    path = contract_path()
    with path.open(encoding="utf-8") as handle:
        document = yaml.safe_load(handle)
    if not isinstance(document, dict):
        raise ContractError(f"契约根节点不是 mapping: {path}")
    return document

def contract_paths() -> dict[str, Any]:
    paths = load_contract().get("paths")
    if not isinstance(paths, dict):
        raise ContractError("契约缺少 paths 或类型不是 mapping")
    return paths

def schemas() -> dict[str, Any]:
    components = load_contract().get("components") or {}
    result = components.get("schemas")
    if not isinstance(result, dict):
        raise ContractError("契约缺少 components.schemas 或类型不是 mapping")
    return result

def iter_operations() -> Iterator[tuple[str, str, dict[str, Any]]]:
    for path, item in contract_paths().items():
        if not isinstance(item, dict):
            continue
        for method, operation in item.items():
            if method in HTTP_METHODS and isinstance(operation, dict):
                yield path, method, operation

def resolve_ref(ref: str) -> Any:
    if not ref.startswith("#/"):
        raise ContractError(f"只支持文档内部 $ref，收到: {ref!r}")
    node: Any = load_contract()
    for raw in ref[2:].split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or key not in node:
            raise ContractError(f"悬空的 $ref: {ref!r}（在 {key!r} 处断裂）")
        node = node[key]
    return node

def collect_refs() -> list[str]:
    found: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "$ref" and isinstance(value, str):
                    found.append(value)
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(load_contract())
    return found

def split_segments(path: str) -> tuple[str, ...]:
    return tuple(segment for segment in path.strip("/").split("/") if segment != "")

def _is_placeholder(segment: str) -> bool:
    return bool(_PLACEHOLDER_RE.match(segment))

@dataclass(frozen=True)
class Match:

    path: str
    method: str
    operation: dict[str, Any]
    exact: bool
    dynamic_segments: int = 0

    @property
    def operation_id(self) -> str:
        return self.operation.get("operationId") or f"{self.method.upper()} {self.path}"

def _segments_match(agent: tuple[str, ...], declared: tuple[str, ...]) -> bool:
    if len(agent) != len(declared):
        return False
    for left, right in zip(agent, declared):
        if left == right:
            continue
        if _is_placeholder(left):
            if not _is_placeholder(right):
                return False
            continue
        if _is_placeholder(right):
            continue
        return False
    return True

def match_operation(method: str, agent_path: str) -> Match:
    method = method.lower()
    if method not in HTTP_METHODS:
        raise ContractError(f"非法 HTTP method: {method!r}")

    agent_segments = split_segments(agent_path)
    candidates: list[tuple[str, dict[str, Any], bool]] = []

    for declared_path, item in contract_paths().items():
        if not isinstance(item, dict) or method not in item:
            continue
        declared_segments = split_segments(declared_path)
        if not _segments_match(agent_segments, declared_segments):
            continue
        exact = agent_segments == declared_segments
        candidates.append((declared_path, item[method], exact))

    dynamic = sum(1 for segment in agent_segments if _is_placeholder(segment))

    exact_hits = [c for c in candidates if c[2]]
    if len(exact_hits) == 1:
        path, operation, _ = exact_hits[0]
        return Match(path=path, method=method, operation=operation, exact=True, dynamic_segments=0)
    if len(exact_hits) > 1:
        raise PathAmbiguousError(
            f"{method.upper()} {agent_path} 字面量匹配到多个契约路径: "
            f"{[c[0] for c in exact_hits]}"
        )

    if len(candidates) == 1:
        path, operation, _ = candidates[0]
        return Match(
            path=path, method=method, operation=operation, exact=False,
            dynamic_segments=dynamic,
        )
    if not candidates:
        raise PathNotFoundError(
            f"{method.upper()} {agent_path} 在契约中没有对应 operation"
        )
    raise PathAmbiguousError(
        f"{method.upper()} {agent_path} 通配匹配到多个契约路径，无法判定: "
        f"{sorted(c[0] for c in candidates)}"
    )

def request_body_schema(operation: dict[str, Any]) -> dict[str, Any] | None:
    body = operation.get("requestBody") or {}
    content = body.get("content") or {}
    media = content.get("application/json")
    if not media:
        return None
    schema = media.get("schema")
    if not isinstance(schema, dict):
        return None
    ref = schema.get("$ref")
    if isinstance(ref, str):
        resolved = resolve_ref(ref)
        return resolved if isinstance(resolved, dict) else None
    return schema

def declared_body_fields(operation: dict[str, Any]) -> set[str]:
    schema = request_body_schema(operation)
    if schema is None:
        return set()
    properties = schema.get("properties") or {}
    return set(properties) if isinstance(properties, dict) else set()

def declared_query_params(operation: dict[str, Any]) -> set[str]:
    names: set[str] = set()
    for parameter in operation.get("parameters") or []:
        if not isinstance(parameter, dict):
            continue
        if parameter.get("in") == "query" and isinstance(parameter.get("name"), str):
            names.add(parameter["name"])
    return names
