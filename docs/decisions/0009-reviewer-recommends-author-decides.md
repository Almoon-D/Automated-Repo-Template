# 0009 — The reviewer runs on Sonnet and recommends; the author decides

- Date: 2026-12-04 · Status: accepted · Inherited from the repository template · Supersedes
  0006's "merge only on the reviewer's verdict"
- Decision: the reviewer (`docs/sessions/review.md`) runs on Sonnet 5.5, high: a fresh
  view at a fraction of the author's cost. Its verdict is only a recommendation. The author, who
  may run a stronger model and knows the session, fixes each blocking finding or overrules
  it in the PR with a concrete reason; a finding marked `safety` is never overruled.
- Rejected: the reviewer's verdict as a hard gate (a weaker model could block a correct
  change); no written reason for an overrule (self-review bias returns unseen).
- Cost: on PR 20 a Sonnet review round took about 65k tokens and found a real hole.
