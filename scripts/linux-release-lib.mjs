// Καθαρές βοηθητικές συναρτήσεις του scripts/make-release-linux.mjs: δεν τρέχουν εργαλεία Linux (appimagetool,
// dpkg-deb), ώστε να ελέγχονται με τα unit tests και στα Windows / macOS (tests/linuxRelease.test.ts).
import {
  APP_NAME,
  ARCHS,
  BANNED,
  findBanned,
  icoPngFrames,
  pngSize,
  sha256From,
  thirdPartyNotices,
  walkFiles,
} from './mac-release-lib.mjs';

export { APP_NAME, ARCHS, BANNED, findBanned, icoPngFrames, pngSize, sha256From, thirdPartyNotices, walkFiles };

export const PKG_NAME = 'ruru-chess';
export const APPIMAGETOOL_VERSION = '1.9.1';

/** Επίσημα appimagetool 1.9.1 με καρφωμένο SHA-256 (αμετάβλητη έκδοση, όχι continuous). */
export const APPIMAGETOOL = {
  x64: {
    file: 'appimagetool-x86_64.AppImage',
    arch: 'x86_64',
    url: `https://github.com/AppImage/appimagetool/releases/download/${APPIMAGETOOL_VERSION}/appimagetool-x86_64.AppImage`,
    sha256: 'ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0',
  },
  arm64: {
    file: 'appimagetool-aarch64.AppImage',
    arch: 'aarch64',
    url: `https://github.com/AppImage/appimagetool/releases/download/${APPIMAGETOOL_VERSION}/appimagetool-aarch64.AppImage`,
    sha256: 'f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158',
  },
};

function assertArch(arch) {
  if (!ARCHS.includes(arch)) throw new Error(`Άγνωστη αρχιτεκτονική «${arch}» (x64 ή arm64)`);
}

/** Το .AppImage χωρίς έκδοση στο όνομα (ίδιο με το src/server/about.ts). */
export function appImageName(arch) {
  assertArch(arch);
  return `Ruru-Chess-Linux-${arch}.AppImage`;
}

/** Το .deb χωρίς έκδοση στο όνομα, ώστε το …/releases/latest/download/<όνομα> να δείχνει πάντα την τελευταία. */
export function debName(arch) {
  assertArch(arch);
  return `Ruru-Chess-Linux-${arch}.deb`;
}

/** Όνομα αρχιτεκτονικής Debian (x64 → amd64, arm64 → arm64). */
export function debArch(arch) {
  assertArch(arch);
  return arch === 'x64' ? 'amd64' : 'arm64';
}

/** Το αρχείο του Node για Linux στο nodejs.org. */
export function linuxNodeTarball(version, arch) {
  assertArch(arch);
  return `node-v${version}-linux-${arch}.tar.gz`;
}

/** Μετατροπή semver σε έγκυρη έκδοση Debian («4.0.0-beta» → «4.0.0~beta»). */
export function debVersion(version) {
  const s = String(version).trim();
  if (!/^\d+\.\d+\.\d+(?:-[0-9A-Za-z.+-]+)?$/.test(s)) throw new Error(`Μη έγκυρη έκδοση για .deb: «${s}»`);
  return s.replace('-', '~');
}

/** Ελέγχει από την κεφαλίδα ELF αν ένα εκτελέσιμο Linux ταιριάζει με το arch (x64 = 62, arm64 = 183). */
export function elfArch(buf) {
  if (buf.length < 20 || buf[0] !== 0x7f || buf[1] !== 0x45 || buf[2] !== 0x4c || buf[3] !== 0x46) return null;
  const little = buf[5] === 1;
  const machine = little ? buf.readUInt16LE(18) : buf.readUInt16BE(18);
  if (machine === 62) return 'x64';
  if (machine === 183) return 'arm64';
  return `unknown(${machine})`;
}

/** Αρχείο .desktop συμβατό με desktop-file-validate (LF). */
export function desktopEntry({ exec, icon = PKG_NAME }) {
  return [
    '[Desktop Entry]',
    'Type=Application',
    `Name=${APP_NAME}`,
    'GenericName=Chess Database & Analysis',
    'GenericName[el]=Βάση Δεδομένων & Ανάλυση Σκακιού',
    'Comment=Free chess database, analysis, books, tactics and OTB tournaments',
    'Comment[el]=Δωρεάν βάση δεδομένων, ανάλυση, βιβλία, τακτική και τουρνουά σκακιού',
    `Exec=${exec}`,
    `Icon=${icon}`,
    'Terminal=false',
    'Categories=Game;BoardGame;',
    'StartupNotify=true',
    `StartupWMClass=${APP_NAME}`,
    'Keywords=chess;pgn;stockfish;analysis;database;tactics;otb;',
    '',
  ].join('\n');
}

/** AppRun για το .AppImage: κρατά το userns sandbox όπου επιτρέπεται, αλλιώς --no-sandbox (π.χ. Ubuntu 24.04 AppArmor). */
export function appRunScript() {
  return [
    '#!/bin/sh',
    'set -eu',
    'HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"',
    'BIN="$HERE/usr/lib/ruru-chess/ruru-chess"',
    'SANDBOX_FLAG=""',
    'if [ "${RURU_NO_SANDBOX:-0}" = "1" ] || [ "$(id -u)" -eq 0 ]; then',
    '  SANDBOX_FLAG="--no-sandbox"',
    'elif ! unshare -Ur true 2>/dev/null; then',
    '  SANDBOX_FLAG="--no-sandbox"',
    'fi',
    'if [ -n "$SANDBOX_FLAG" ]; then',
    '  exec "$BIN" "$SANDBOX_FLAG" "$@"',
    'else',
    '  exec "$BIN" "$@"',
    'fi',
    '',
  ].join('\n');
}

/** Εκκινητής /usr/bin/ruru-chess για το .deb: χρησιμοποιεί το SUID chrome-sandbox όταν είναι 4755/root, αλλιώς userns ή --no-sandbox. */
export function debLauncherScript() {
  return [
    '#!/bin/sh',
    'set -eu',
    'DIR="/opt/ruru-chess"',
    'BIN="$DIR/ruru-chess"',
    'SANDBOX="$DIR/chrome-sandbox"',
    'SANDBOX_FLAG=""',
    'if [ "${RURU_NO_SANDBOX:-0}" = "1" ] || [ "$(id -u)" -eq 0 ]; then',
    '  SANDBOX_FLAG="--no-sandbox"',
    'elif [ -u "$SANDBOX" ] && [ "$(stat -c \'%u\' "$SANDBOX" 2>/dev/null || echo 1)" = "0" ]; then',
    '  SANDBOX_FLAG=""',
    'elif ! unshare -Ur true 2>/dev/null; then',
    '  SANDBOX_FLAG="--no-sandbox"',
    'fi',
    'if [ -n "$SANDBOX_FLAG" ]; then',
    '  exec "$BIN" "$SANDBOX_FLAG" "$@"',
    'else',
    '  exec "$BIN" "$@"',
    'fi',
    '',
  ].join('\n');
}

/** DEBIAN/control για το .deb (συμβατό και με Ubuntu 22.04/Debian 12 και με Ubuntu 24.04 t64). */
export function debControl({ version, arch, installedSizeKb, homepage = 'https://ruruchess.com/' }) {
  const kb = Math.max(1, Math.round(Number(installedSizeKb) || 0));
  return [
    `Package: ${PKG_NAME}`,
    `Version: ${debVersion(version)}`,
    'Section: games',
    'Priority: optional',
    `Architecture: ${debArch(arch)}`,
    `Installed-Size: ${kb}`,
    'Maintainer: Ruru Chess <ruruchessofficial@gmail.com>',
    `Homepage: ${homepage}`,
    'Depends: libgtk-3-0 | libgtk-3-0t64, libnss3, libasound2 | libasound2t64, libgbm1, libdrm2, libxss1, libxtst6, libx11-xcb1, xdg-utils',
    'Recommends: zenity | kdialog',
    'Description: Free chess database, analysis, books and training',
    ' Ruru Chess is a local-first desktop chess database, analysis, study,',
    ' books, tactics, bots and OTB tournaments application built with',
    ' Node.js, React and Electron.',
    '',
  ].join('\n');
}

/** DEBIAN/postinst: ρυθμίζει το chrome-sandbox σε root:root 4755 και ανανεώνει desktop/icon caches. */
export function debPostInst() {
  return [
    '#!/bin/sh',
    'set -e',
    'if [ -f /opt/ruru-chess/chrome-sandbox ]; then',
    '  chown root:root /opt/ruru-chess/chrome-sandbox || true',
    '  chmod 4755 /opt/ruru-chess/chrome-sandbox || true',
    'fi',
    'if command -v update-desktop-database >/dev/null 2>&1; then',
    '  update-desktop-database -q /usr/share/applications || true',
    'fi',
    'if command -v gtk-update-icon-cache >/dev/null 2>&1; then',
    '  gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true',
    'fi',
    '',
  ].join('\n');
}

/** DEBIAN/postrm: ανανεώνει desktop/icon caches μετά την απεγκατάσταση. */
export function debPostRm() {
  return [
    '#!/bin/sh',
    'set -e',
    'if command -v update-desktop-database >/dev/null 2>&1; then',
    '  update-desktop-database -q /usr/share/applications || true',
    'fi',
    'if command -v gtk-update-icon-cache >/dev/null 2>&1; then',
    '  gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true',
    'fi',
    '',
  ].join('\n');
}
