/**
 * Στη θέση του src/web/store.ts στη σελίδα του φίλου (βλ. vite.config.ts). Το πραγματικό ανοίγει σύνδεση στο
 * /api/events, που υπάρχει μόνο στην εφαρμογή: εδώ αποτύγχανε και ξαναδοκίμαζε κάθε 2″ όσο ήταν ανοιχτή η σελίδα.
 * Η σκακιέρα διαβάζει μόνο τις ρυθμίσεις της (settings.ui)· εδώ δεν υπάρχουν, άρα ισχύουν οι προεπιλογές.
 */
type AppState = { settings?: { ui?: Record<string, unknown> } };

export function useApp<T>(select: (s: AppState) => T): T {
  return select({});
}
