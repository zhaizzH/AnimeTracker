// 浏览器下限由 Tailwind CSS v4 决定，不是偏好：
// https://tailwindcss.com/docs/compatibility（core features 依赖 @property / color-mix）
// 单一来源：client 与 admin 的 vite.config.mts 都从这里取 build.target，不要各写一份。
export default ['chrome111', 'edge111', 'firefox128', 'safari16.4'];
