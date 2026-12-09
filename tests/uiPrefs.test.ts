import { describe, expect, it } from 'vitest';
import {
  HIDEABLE_TABS,
  commentColorValue,
  hiddenTabsOf,
  notationFontFamily,
  notationPrefsOf,
  uiZoomOf,
} from '../src/web/uiPrefs.ts';

describe('uiPrefs', () => {
  it('uiZoomOf clamps and falls back to 100', () => {
    expect(uiZoomOf(undefined)).toBe(100);
    expect(uiZoomOf({})).toBe(100);
    expect(uiZoomOf({ uiZoom: 'bad' })).toBe(100);
    expect(uiZoomOf({ uiZoom: 0 })).toBe(100);
    expect(uiZoomOf({ uiZoom: 50 })).toBe(80);
    expect(uiZoomOf({ uiZoom: 125 })).toBe(125);
    expect(uiZoomOf({ uiZoom: 300 })).toBe(160);
  });

  it('hiddenTabsOf ignores library and unknown tab ids', () => {
    expect([...hiddenTabsOf(undefined)]).toEqual([]);
    expect([...hiddenTabsOf({ hiddenTabs: ['library', 'unknown', 'notes', 'otb'] })]).toEqual(['notes', 'otb']);
    expect(HIDEABLE_TABS).not.toContain('library');
  });

  it('notationPrefsOf normalizes font, size, and comment color', () => {
    expect(notationPrefsOf(undefined)).toEqual({ font: 'default', size: 14.5, commentColor: 'default' });
    expect(notationPrefsOf({ notationFont: 'serif', notationSize: 18, commentColor: 'blue' })).toEqual({
      font: 'serif',
      size: 18,
      commentColor: 'blue',
    });
    expect(notationPrefsOf({ notationFont: 'comic', notationSize: 99, commentColor: 'neon' })).toEqual({
      font: 'default',
      size: 14.5,
      commentColor: 'default',
    });
    expect(notationFontFamily('default')).toBeNull();
    expect(notationFontFamily('serif')).toContain('Georgia');
    expect(notationFontFamily('mono')).toContain('monospace');
    expect(commentColorValue('default', false)).toBeNull();
    expect(commentColorValue('blue', false)).toBe('#1d4ed8');
    expect(commentColorValue('blue', true)).toBe('#93c5fd');
  });
});
