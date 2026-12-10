/**
 * Γερμανική σημειογραφία κομματιών στα βιβλία (συνεισφορά R. L.): K, D, T, L, S → K, Q, R, B, N.
 * Κάθε γράμμα αλλάζει με ένα γράμμα, άρα οι θέσεις στο κείμενο (κομμάτια, αρχές γραμμών) μένουν ίδιες.
 */

/** Τα γερμανικά γράμματα μόνο μπροστά από κίνηση («Sf3», «Dd1-e2») και στην προαγωγή («e8=D»)· η πρόζα μένει. */
export function germanPieceLetters(text: string): string {
  const pieces: Record<string, string> = { K: 'K', D: 'Q', T: 'R', L: 'B', S: 'N' };
  return text
    .replace(/(^|[^\p{L}\d_])([KDTLS])(?=[a-h]?[1-8]?[-x×:–—−]?[a-h][1-8](?![\p{L}\d]))/gu, (_m, pre: string, p: string) => pre + pieces[p])
    .replace(/([a-h][18]=?)([DTLS])(?=[+#?!]*(?:$|[^\p{L}\d]))/gu, (_m, square: string, p: string) => square + pieces[p]);
}

/**
 * Γερμανικό βιβλίο: πολλές κινήσεις με γράμματα, ανάμεσά τους S (ο ίππος, χωρίς αμφισημία) και ένα από D/T/L,
 * και καθαρή πλειοψηφία έναντι των αγγλικών Q/N/R. Ένα μεμονωμένο D δεν αρκεί ποτέ.
 */
export function hasGermanPieceNotation(text: string): boolean {
  const counts = new Map<string, number>();
  for (const m of text.matchAll(/(^|[^\p{L}\d_])([DSTLQNR])(?=[a-h]?[1-8]?[-x×:–—−]?[a-h][1-8](?![\p{L}\d]))/gu)) {
    counts.set(m[2], (counts.get(m[2]) ?? 0) + 1);
  }
  const german = ['D', 'S', 'T', 'L'].reduce((n, c) => n + (counts.get(c) ?? 0), 0);
  const english = ['Q', 'N', 'R'].reduce((n, c) => n + (counts.get(c) ?? 0), 0);
  return (counts.get('S') ?? 0) > 0 && ['D', 'T', 'L'].some((c) => (counts.get(c) ?? 0) > 0) && german >= 4 && german >= 3 * english;
}

/** Η ίδια αλλαγή σε κομμάτια κειμένου με στυλ: γράμμα μοιρασμένο σε δύο κομμάτια αλλάζει κι αυτό, τα όρια μένουν. */
export function germanRuns<T extends { text: string }>(runs: T[]): T[] {
  const text = germanPieceLetters(runs.map((r) => r.text).join(''));
  let at = 0;
  return runs.map((r) => ({ ...r, text: text.slice(at, (at += r.text.length)) }));
}
