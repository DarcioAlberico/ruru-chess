import { describe, expect, it } from 'vitest';
import { MANUAL_COOLDOWN_MS, syncCooldownSec } from '../src/server/mygames.ts';

describe('«Οι παρτίδες μου»: cooldown χειροκίνητου συγχρονισμού', () => {
  it('χωρίς προηγούμενο συγχρονισμό: αμέσως', () => {
    expect(syncCooldownSec(0, Date.now())).toBe(0);
  });
  it('ένα λεπτό από την αρχή του προηγούμενου, στρογγυλεμένο προς τα πάνω', () => {
    const t = 1_000_000;
    expect(MANUAL_COOLDOWN_MS).toBe(60_000);
    expect(syncCooldownSec(t, t)).toBe(60);
    expect(syncCooldownSec(t, t + 15_000)).toBe(45);
    expect(syncCooldownSec(t, t + 59_001)).toBe(1);
    expect(syncCooldownSec(t, t + 60_000)).toBe(0);
    expect(syncCooldownSec(t, t + 600_000)).toBe(0);
  });
});
