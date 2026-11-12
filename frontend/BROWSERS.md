# 浏览器支持目标

下限由 Tailwind CSS v4 决定，不是偏好：

| 浏览器 | 最低版本 |
|---|---|
| Chrome / Edge | 111 |
| Firefox | 128 |
| Safari（macOS / iOS） | 16.4 |

来源：<https://tailwindcss.com/docs/compatibility>（`tailwindcss@4.3.3`：core functionality depends on these browser versions）。

单一来源是 `frontend/browsers.mjs`；`client/vite.config.mts` 与 `admin/vite.config.mts` 的 `build.target` 都从它取。
改下限改那一个文件，不要在配置里各写一份。

## 加新特性前

`build.target` 只降级语法，不会替你拦 CSS 特性。用 Anchor Positioning、`field-sizing`、`@starting-style`
这类新特性前，先查 Baseline / caniuse 是否覆盖上表下限；覆盖不了就写回退，或不用。
