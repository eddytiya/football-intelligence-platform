const featuredCodes = ["PL", "PD", "SA", "BL1", "FL1"];

export function compareCompetitions(a, b) {
  const aCode = a.code || a.competition_code;
  const bCode = b.code || b.competition_code;
  const aRank = featuredCodes.indexOf(aCode);
  const bRank = featuredCodes.indexOf(bCode);
  if (aRank !== bRank) return (aRank < 0 ? Infinity : aRank) - (bRank < 0 ? Infinity : bRank);
  return (a.name || a.competition_name || "").localeCompare(b.name || b.competition_name || "");
}
