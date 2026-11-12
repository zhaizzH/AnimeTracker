import js from '@eslint/js';
import globals from 'globals';
import reactHooks from 'eslint-plugin-react-hooks';
import jsxA11y from 'eslint-plugin-jsx-a11y';
import tseslint from 'typescript-eslint';

// 只收「类型检查抓不到」的那类错误：Hook 规则、无障碍属性、显式 any 之外的常见坑。
// 格式交给各文件既有风格，不引入 prettier。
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
      // 项目里有意大量使用 `!` 断言与 `as`；这两条只产噪音。
      '@typescript-eslint/no-non-null-assertion': 'off',
      '@typescript-eslint/no-explicit-any': 'warn',
      // 组件文件常用空接口做 props 占位；交给 TS 结构检查。
      '@typescript-eslint/no-empty-object-type': 'off',
    },
  },
);
