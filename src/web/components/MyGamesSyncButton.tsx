/** "Sync Lichess / Chess.com" button for the "My Games" database (database toolbar, Library card). */
import { Link2, RefreshCw } from 'lucide-react';
import { L } from '../i18n.ts';
import { syncLabel, useMyGamesSync } from '../mygamesSync.ts';
import { useApp } from '../store.ts';

export function MyGamesSyncButton({
  className,
  short = false,
  prominent = false,
  onConfigure,
}: {
  className?: string;
  short?: boolean;
  prominent?: boolean;
  onConfigure?: () => void;
}) {
  const { status, busy, left, sync } = useMyGamesSync();
  const myGames = useApp((s) => s.settings?.myGames);
  const unconfigured = status ? !status.on : !(myGames?.lichess || myGames?.chesscom);
  const showConnect = unconfigured && Boolean(onConfigure);
  const title = unconfigured
    ? onConfigure
      ? L('Σύνδεσε τον λογαριασμό σου στο Lichess ή Chess.com', 'Connect your Lichess or Chess.com account')
      : L('Ρύθμισε τα username σου (Ρυθμίσεις → «Οι παρτίδες μου»)', 'Set your usernames (Settings → “My games”)')
    : left > 0
      ? L(`Ξανά σε ${left}″ (έως μία φορά το λεπτό, για τα όρια του Lichess / Chess.com)`, `Again in ${left}s (up to once a minute, for Lichess / Chess.com limits)`)
      : L('Φέρε τώρα τις νέες παρτίδες σου από Lichess και Chess.com', 'Fetch your new games from Lichess and Chess.com now');
  const label = showConnect
    ? short
      ? L('Σύνδεση λογαριασμών', 'Connect accounts')
      : L('Σύνδεση Lichess / Chess.com', 'Connect Lichess / Chess.com')
    : syncLabel(unconfigured ? 0 : left, short);
  const cls = `mg-sync${prominent ? ' mg-sync-prominent' : ''}${className ? ` ${className}` : ''}`;
  return (
    <button
      type="button"
      className={cls}
      disabled={busy || (!unconfigured && left > 0)}
      title={title}
      onClick={(e) => {
        e.stopPropagation();
        if (unconfigured && onConfigure) onConfigure();
        else sync();
      }}
      onDoubleClick={(e) => e.stopPropagation()}
    >
      {showConnect ? <Link2 size={15} aria-hidden /> : <RefreshCw size={15} className={busy ? 'mg-spin' : undefined} aria-hidden />}
      <span className={!unconfigured && left > 0 ? 'mg-left' : undefined}>{label}</span>
    </button>
  );
}
