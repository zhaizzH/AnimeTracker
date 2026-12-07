import { createBrowserRouter, Navigate } from 'react-router-dom';
import { lazy, Suspense } from 'react';
import { Skeleton } from '@shared/ui/skeleton';
import { ClientLayout } from './layouts/ClientLayout';
import { RequireAuth, PublicOnly } from './guards';

const withLoading = (el: React.ReactNode) => (
  <Suspense fallback={<div className="mx-auto w-full max-w-[1100px] p-6"><Skeleton className="mx-auto my-10 h-8 w-24" aria-hidden /></div>}>
    {el}
  </Suspense>
);

const Home = lazy(() => import('./pages/Home'));
const AnimeIndex = lazy(() => import('./pages/AnimeIndex'));
const Schedule = lazy(() => import('./pages/Schedule'));
const SubjectDetail = lazy(() => import('./pages/SubjectDetail'));
const MyCollections = lazy(() => import('./pages/MyCollections'));
const Agent = lazy(() => import('./pages/Agent'));
const Profile = lazy(() => import('./pages/Profile'));
const Login = lazy(() => import('./components/auth/auth-page').then((m) => ({ default: m.AuthPage })));
const VerifyEmail = lazy(() => import('./pages/VerifyEmail'));
const ForgotPassword = lazy(() => import('./pages/ForgotPassword'));
const ResetPassword = lazy(() => import('./pages/ResetPassword'));
const NotFound = lazy(() => import('./pages/NotFound'));

export const router = createBrowserRouter([

  { path: '/login', element: <PublicOnly>{withLoading(<Login />)}</PublicOnly> },

  { path: '/register', element: <PublicOnly><Navigate to="/login" replace /></PublicOnly> },
  { path: '/verify-email', element: <PublicOnly>{withLoading(<VerifyEmail />)}</PublicOnly> },
  { path: '/forgot-password', element: <PublicOnly>{withLoading(<ForgotPassword />)}</PublicOnly> },
  { path: '/reset-password', element: <PublicOnly>{withLoading(<ResetPassword />)}</PublicOnly> },

  { path: '*', element: withLoading(<NotFound />) },
  {
    path: '/',
    element: <ClientLayout />,
    children: [
      { index: true, element: withLoading(<Home />) },
      { path: 'anime', element: withLoading(<AnimeIndex />) },
      { path: 'schedule', element: withLoading(<Schedule />) },
      { path: 'subject/:id', element: withLoading(<SubjectDetail />) },
      { path: 'my-collections', element: <RequireAuth>{withLoading(<MyCollections />)}</RequireAuth> },
      { path: 'agent', element: <RequireAuth>{withLoading(<Agent />)}</RequireAuth> },
      { path: 'profile', element: <RequireAuth>{withLoading(<Profile />)}</RequireAuth> },
    ],
  },
]);
