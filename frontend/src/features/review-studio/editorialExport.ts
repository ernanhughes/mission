export type EditorialExportProvenance = Record<string, string | number | boolean | null>;

export function buildEditorialExport(currentText: string, recommendedChange: string, provenance?: EditorialExportProvenance): string {
  const longestBacktickRun = Math.max(
    0,
    ...[currentText, recommendedChange].flatMap((value) =>
      [...value.matchAll(/`+/g)].map((match) => match[0].length),
    ),
  );
  const fence = "`".repeat(Math.max(3, longestBacktickRun + 1));
  const body = `**Current Text:**\n${fence}\n${currentText}\n${fence}\n\n**Recommended Change:**\n${fence}\n${recommendedChange}\n${fence}\n`;
  if (!provenance) return body;
  const safe = Object.fromEntries(Object.entries(provenance).filter(([, value]) => value !== undefined));
  return `${body}\n<!-- AR-03-R1 source provenance: ${JSON.stringify(safe).replaceAll("--", "—")} -->\n`;
}
