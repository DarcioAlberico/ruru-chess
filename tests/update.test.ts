import { describe, expect, it } from 'vitest';
import { newer, releaseFiles } from '../src/server/about.ts';

const REL = 'https://github.com/RuruChess/ruru-chess/releases/download/';
const SHA = 'a'.repeat(64);
const asset = (name: string, extra: Record<string, unknown> = {}) => ({ name, size: 1000, digest: `sha256:${SHA}`, browser_download_url: `${REL}v9.9.9/${name}`, ...extra });

describe('ενημέρωση με ένα κουμπί: αρχεία της έκδοσης', () => {
  it('βρίσκει τον εγκαταστάτη (μέγεθος + SHA-256) και το zip της φορητής', () => {
    const f = releaseFiles([asset('SHA256SUMS.txt'), asset('Ruru-Chess-Setup.exe'), asset('Ruru-Chess-Portable.zip')], REL, '9.9.9');
    expect(f.setup).toEqual({ url: `${REL}v9.9.9/Ruru-Chess-Setup.exe`, bytes: 1000, sha256: SHA });
    expect(f.portable).toBe(`${REL}v9.9.9/Ruru-Chess-Portable.zip`);
  });

  it('χωρίς SHA-256 ή μέγεθος: όχι ενημέρωση με ένα κουμπί (μένει η σελίδα της έκδοσης)', () => {
    expect(releaseFiles([asset('Ruru-Chess-Setup.exe', { digest: null })], REL, '9.9.9').setup).toBeNull();
    expect(releaseFiles([asset('Ruru-Chess-Setup.exe', { digest: 'md5:abc' })], REL, '9.9.9').setup).toBeNull();
    expect(releaseFiles([asset('Ruru-Chess-Setup.exe', { size: 0 })], REL, '9.9.9').setup).toBeNull();
  });

  it('ετικέτα που δεν είναι vX.Y.Z (π.χ. beta): όχι ενημέρωση με ένα κουμπί, το zip της φορητής μένει', () => {
    const files = [asset('Ruru-Chess-Setup.exe'), asset('Ruru-Chess-Portable.zip')];
    expect(releaseFiles(files, REL, '3.3.0-beta').setup).toBeNull();
    expect(releaseFiles(files, REL, '3.3.0-beta').portable).toBe(`${REL}v9.9.9/Ruru-Chess-Portable.zip`);
    expect(releaseFiles(files, REL, null).setup).toBeNull();
  });

  it('δέχεται μόνο αρχεία από τις εκδόσεις του repo', () => {
    const f = releaseFiles([asset('Ruru-Chess-Setup.exe', { browser_download_url: 'https://example.com/Ruru-Chess-Setup.exe' }), asset('Ruru-Chess-Portable.zip', { browser_download_url: 'https://github.com/other/repo/releases/download/v1/Ruru-Chess-Portable.zip' })], REL, '9.9.9');
    expect(f).toEqual({ setup: null, portable: null });
    expect(releaseFiles(undefined, REL, '9.9.9')).toEqual({ setup: null, portable: null });
  });

  it('η 3.2.1 είναι νεότερη από την 3.2.0 και την 3.1.0', () => {
    expect(newer('3.2.1', '3.2.0')).toBe(true);
    expect(newer('3.2.1', '3.1.0')).toBe(true);
    expect(newer('3.2.0', '3.2.1')).toBe(false);
  });
});
