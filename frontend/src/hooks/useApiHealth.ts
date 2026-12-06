import { useEffect, useState } from 'react';
import { checkHealth } from '../services/api';

/** Polls the API health endpoint, pausing while the tab is hidden. `null` means not yet known. */
export function useApiHealth(intervalMs = 30_000): boolean | null {
  const [online, setOnline] = useState<boolean | null>(null);

  useEffect(() => {
    let cancelled = false;
    const refresh = async () => {
      if (document.hidden) return;
      const ok = await checkHealth();
      if (!cancelled) setOnline(ok);
    };
    const onVisibilityChange = () => void refresh();

    void refresh();
    const timer = window.setInterval(() => void refresh(), intervalMs);
    document.addEventListener('visibilitychange', onVisibilityChange);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
      document.removeEventListener('visibilitychange', onVisibilityChange);
    };
  }, [intervalMs]);

  return online;
}
