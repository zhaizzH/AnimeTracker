import { useState, type FormEvent } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { toast } from 'sonner';
import { authApi, publishSessionAvailable, useAuthStore } from '@shared';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { AuthShell, Field } from '@/components/auth/auth-shell';

export default function VerifyEmail() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const email = params.get('email') ?? '';
  const setAuthenticated = useAuthStore((s) => s.setAuthenticated);
  const [code, setCode] = useState('');
  const [error, setError] = useState<string>();
  const [resendError, setResendError] = useState<string>();
  const [busy, setBusy] = useState(false);
  const [resending, setResending] = useState(false);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (code.length !== 6) return setError('请输入 6 位验证码');
    setBusy(true);
    setError(undefined);
    try {
      const data = await authApi.verifyEmail({ email, code });
      setAuthenticated(data);
      publishSessionAvailable();
      toast.success('邮箱验证成功');
      navigate('/', { replace: true });
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  // 重发失败必须原样露出后端原因（503 邮件服务不可用 / 404 未注册 / 409 已验证），
  // 否则用户只会看到按钮闪一下，以为验证码又发了一次。
  const onResend = async () => {
    setResending(true);
    setResendError(undefined);
    try {
      await authApi.resendCode({ email });
      toast.success('验证码已重新发送，请查收');
    } catch (err) {
      setResendError((err as Error).message);
    } finally {
      setResending(false);
    }
  };

  return (
    <AuthShell title="验证邮箱" footer={<Link to="/login" className="hover:text-foreground">回到登录</Link>}>
      <p className="mt-0 mb-4 text-sm text-muted-foreground">验证码已发送至：{email || '（未提供邮箱）'}</p>
      <form className="grid gap-4" onSubmit={onSubmit} noValidate>
        <Field id="verify-code" label="验证码" error={error}>
          <Input
            id="verify-code"
            aria-label="验证码"
            maxLength={6}
            placeholder="6 位验证码"
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
        </Field>
        <Button type="submit" className="w-full" disabled={busy || !email}>
          {busy ? '验证中…' : '验证'}
        </Button>
        <Button type="button" variant="outline" className="w-full" disabled={resending || !email} onClick={onResend}>
          {resending ? '发送中…' : '没收到？重新发送验证码'}
        </Button>
        {resendError && (
          <p className="text-xs text-destructive" role="alert">
            {resendError}
          </p>
        )}
      </form>
    </AuthShell>
  );
}
