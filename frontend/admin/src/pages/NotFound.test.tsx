import { afterEach, describe, expect, it } from 'vitest';
import '@testing-library/jest-dom/vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import NotFound from './NotFound';

afterEach(cleanup);

function renderNotFound() {
  return render(
    <MemoryRouter initialEntries={['/definitely-not-a-page']}>
      <Routes>
        <Route path="*" element={<NotFound />} />
      </Routes>
    </MemoryRouter>,
  );
}

describe('管理端 404 页面', () => {
  it('渲染 404 标识与说明文案', () => {
    renderNotFound();
    expect(screen.getByText('404')).toBeInTheDocument();
    expect(screen.getByText(/页面可能已被移动或不存在/)).toBeInTheDocument();
  });

  it('跳转目标指向面板内的可用页面，而非回登录页或跨应用前台', () => {
    renderNotFound();
    expect(screen.getByRole('link', { name: /返回面板/ })).toHaveAttribute('href', '/dashboard');
    expect(screen.getByRole('link', { name: /番剧管理/ })).toHaveAttribute('href', '/subjects');
  });
});
