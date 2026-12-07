import { AppHeader } from '@/components/app-header';
import { TooltipProvider } from '@shared/ui/tooltip';
import { AppPathContext, ShellUserContext, type ShellUser } from '@/components/app-shared';

export function AppShell({
  children,
  path = '',
  user = null,
}: {
  children: React.ReactNode;
  path?: string;
  user?: ShellUser;
}) {
  return (
    <ShellUserContext.Provider value={user}>
      <AppPathContext.Provider value={path}>
        <TooltipProvider delayDuration={0}>
          <div className="flex min-h-svh w-full flex-col">
            <AppHeader />
            {children}
          </div>
        </TooltipProvider>
      </AppPathContext.Provider>
    </ShellUserContext.Provider>
  );
}
