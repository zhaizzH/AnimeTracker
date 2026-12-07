import { Link } from 'react-router-dom';
import { GithubIcon } from '@shared/components/icons/github-icon';
import { Logo } from '@shared/components/logo';
import { Button } from '@shared/ui/button';

export function Footer() {
	return (
		<footer className="mx-auto w-full max-w-[1400px] *:px-4 *:md:px-6">
			<div className="flex items-center justify-between py-6">
				<Link
					to="/"
					aria-label="AnimeTracker 首页"
					className="rounded-md p-1 hover:bg-muted dark:hover:bg-muted/50"
				>
					<Logo className="h-4" />
				</Link>
				<Button asChild size="icon" variant="ghost">
					<a aria-label="GitHub" href="https://github.com/zhaizzH" rel="noreferrer" target="_blank">
						<GithubIcon className="size-4" />
					</a>
				</Button>
			</div>

			<div className="flex items-center justify-between gap-4 border-t py-4 text-muted-foreground text-sm">
				<p>&copy; {new Date().getFullYear()} AnimeTracker</p>
			</div>
		</footer>
	);
}
