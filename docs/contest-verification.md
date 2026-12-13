# Self-Teacher contest verification

Checked: December 13, 2026 (Asia/Kolkata). Status: **requirements could not be verified**.

## Evidence

1. The supplied official URL, <https://bennylabs.org/prizes/self-teacher/>, was inaccessible through the web retrieval tool. Variants with/without the trailing slash and with `www` were also inaccessible. These failures do not establish that the contest is cancelled or nonexistent.
2. A direct HTTPS request from the local machine failed DNS resolution. No rules text was obtained from that attempt.
3. Exact-title and exact-URL searches did not return a usable copy of Self-Teacher rules.
4. The accessible [official Programs page](https://bennylabs.org/programs/) says workshops, grants, and prizes are future aims and that no open award round is announced. Its displayed information may lag newer contest announcements.
5. Recent indexed announcements describe other Benny Labs challenges, including [Never Forget](https://discuss.huggingface.co/t/never-forget-challenge-teach-an-ai-new-facts-round-after-round-with-no-notes-on-the-side/193715) and [Tiny Brain](https://discuss.pytorch.org/t/tiny-brain-challenge-build-the-smallest-ai-that-still-passes-school-offline/226278). Their rules must not be substituted for Self-Teacher rules.

Conclusion: there is conflicting or incomplete public evidence. We cannot responsibly certify current availability, entry eligibility, or technical compliance.

## Requirements matrix

| Requirement | Verification | Consequence |
|---|---|---|
| Entries open; deadline; timezone | Unknown | No deadline or entry commitment is assumed. |
| Indian residents; individual/team eligibility; age | Unknown | Participation eligibility remains open. |
| Goal and accepted definition of self-teaching | Unknown | Prototype is independent research. |
| Scoring, baseline, required improvement | Unknown | Local metrics cannot be called contest scores. |
| Required task domains and benchmark splits | Unknown | Synthetic arithmetic domain is provisional. |
| Weights vs memory updates; pretrained models | Unknown | First prototype explicitly learns numerical weights. |
| Outside data, labels, teachers, validators | Unknown | Labels come from a local deterministic checker; permissibility unconfirmed. |
| Hardware, runtime, file size, internet limits | Unknown | Local CPU run is evidence of feasibility only. |
| Reproducibility and submission interface | Unknown | We retain configs, source hashes, traces, and artifacts. |
| Licensing, ownership, disclosure, publication | Unknown | No contest-related rights or publicity terms accepted. |
| Prize and entry fee | Unknown | No award amount or payment is assumed. |

## Recheck before a contest-specific milestone

Obtain accessible official rules, save a dated copy and SHA-256 fingerprint, and fill every matrix row from that source. Confirm the submission interface before implementing a contest adapter. Organizer clarification and entry submission are separate from publishing this independent prototype.

No entry has been submitted and no organizer has been contacted.
