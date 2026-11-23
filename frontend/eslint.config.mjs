import js from '@eslint/js';
import globals from 'globals';
import reactHooks from 'eslint-plugin-react-hooks';
import jsxA11y from 'eslint-plugin-jsx-a11y';
import tseslint from 'typescript-eslint';

// 只收「类型检查抓不到」的那类错误：Hook 规则、无障碍属性、跨应用导入边界、硬编码服务端地址。
// 格式交给各文件既有风格，不引入 prettier。
//
// 这里的几条禁止项都对应 .trellis/spec 里原本只靠人记的规范（frontend/quality-guidelines.md
// 「禁止模式」、frontend/component-guidelines.md「常见错误」）。判据是「跑一下就知道对错」，
// 所以下沉成规则；需要判断的条目（文案是否用户可见、queryKey 是否完整）仍留在 spec 与审查。
export default tseslint.config(
  { ignores: ['**/dist/**', '**/node_modules/**', '**/.prototype-dist/**'] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    files: ['**/*.{ts,tsx}'],
    languageOptions: {
      globals: { ...globals.browser },
    },
    plugins: { 'react-hooks': reactHooks, 'jsx-a11y': jsxA11y },
    rules: {
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'error',
      ...jsxA11y.flatConfigs.recommended.rules,
      // 项目里有意大量使用 `!` 断言；这条只产噪音。
      '@typescript-eslint/no-non-null-assertion': 'off',
      // `as any` 跳过接口漂移是禁止模式（quality-guidelines「禁止模式」）。2026-11-23 实测全仓 0 处，
      // 升 error 不产生存量债务，只拦新增。
      '@typescript-eslint/no-explicit-any': 'error',
      // 组件文件常用空接口做 props 占位；交给 TS 结构检查。
      '@typescript-eslint/no-empty-object-type': 'off',
    },
  },
  {
    // 页面/组件不得自建 axios 实例：HTTP 边界统一在 packages/shared/src/api/http.ts
    // （quality-guidelines「禁止模式」：页面自建 axios 实例或硬编码服务端 host）。
    // shared 的 api/ 与 auth/ 是这条边界的归属地，单独豁免。
    files: ['client/src/**/*.{ts,tsx}', 'admin/src/**/*.{ts,tsx}', 'packages/shared/src/**/*.{ts,tsx}'],
    ignores: ['packages/shared/src/api/**', 'packages/shared/src/auth/**'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          paths: [
            {
              name: 'axios',
              message: 'HTTP 边界只在 packages/shared/src/api/http.ts；页面与组件用 shared 的 API 函数。',
            },
          ],
        },
      ],
    },
  },
  {
    // client/admin/shared 归属正确，没有跨应用源码导入（quality-guidelines「审查清单」）。
    // `@shared` 是两端共同的别名，不在此列。
    files: ['client/src/**/*.{ts,tsx}', 'admin/src/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          paths: [
            {
              name: 'axios',
              message: 'HTTP 边界只在 packages/shared/src/api/http.ts；页面与组件用 shared 的 API 函数。',
            },
          ],
          patterns: [
            {
              group: ['*/client/src/*', '*/admin/src/*', '../../../client/*', '../../../admin/*'],
              message: '不得跨应用导入源码；共享代码下沉到 packages/shared。',
            },
          ],
        },
      ],
    },
  },
  {
    // 样式不得硬编码色值：新颜色一律走 shadcn 令牌（component-guidelines「样式」）。
    // 存量豁免：theme-bridge.tsx 的 meta theme-color 必须给浏览器一个具体色值，
    // SubjectCard.tsx 的 `var(--x, #hex)` 是令牌缺失时的兜底。两处都不是新的硬编码来源。
    files: ['client/src/**/*.{ts,tsx}', 'admin/src/**/*.{ts,tsx}', 'packages/shared/src/**/*.{ts,tsx}'],
    ignores: [
      '**/*.test.{ts,tsx}',
      'client/src/components/theme-bridge.tsx',
      'packages/shared/src/components/SubjectCard.tsx',
    ],
    rules: {
      'no-restricted-syntax': [
        'error',
        {
          selector: "Literal[value=/^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/]",
          message: '不要硬编码色值；用 shadcn/Tailwind 令牌（bg-background、text-muted-foreground 等）。',
        },
      ],
    },
  },
);
