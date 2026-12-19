export function vivaConflictMessage(detail: string): string {
  const round = detail.match(/^(.+) needs an approved question before this viva can start\.$/);
  if (round) {
    return `The “${round[1]}” round needs an approved question. Check back after review.`;
  }
  if (/reviewed questions|none are approved yet/i.test(detail)) {
    return "No viva questions are approved yet. Check back after review.";
  }
  return "This session has changed. Refresh the page before starting again.";
}
