/**
 * Το 7za του 7zip-bin (αρχειοθήκες .7z / .zip / .gz κατά την εισαγωγή, Lc0, πακέτο ανάγνωσης): υπάρχει, και σε Linux /
 * macOS έχει δικαίωμα εκτέλεσης (στο πακέτο npm έρχεται 0644, το sevenZipPath το διορθώνει).
 */
import fs from 'node:fs';
import { expect, it } from 'vitest';
import { sevenZipPath } from '../src/server/db/importer.ts';

it('sevenZipPath: υπαρκτό αρχείο, εκτελέσιμο εκτός Windows', () => {
  const p = sevenZipPath();
  expect(fs.statSync(p).isFile()).toBe(true);
  if (process.platform !== 'win32') expect(() => fs.accessSync(p, fs.constants.X_OK)).not.toThrow();
});
