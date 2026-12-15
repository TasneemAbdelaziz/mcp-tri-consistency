# External evidence for remote calls

This exploratory follow-up tests two targeted adapters on the same development set. We inspected examples before writing the adapters. Vendor repositories and revisions were selected manually. The program matches supported calls, checks dependency versions, fetches pinned files and locates evidence within those files. It does not discover arbitrary providers.

| Unit | Local only | Local plus vendor sources |
|---|---:|---:|
| Operations with candidates | 9/43 (20.9%) | 13/43 (30.2%) |
| Operations in original cases | 5/23 | 9/23 |
| GET controls | 4/20 | 4/20 |
| Original cases with at least one candidate | 4/17 | 6/17 |

The five vendor matches include one overlap. Four operations gain candidates, adding two original cases. Cases c69_1 and c69_2 belong to a case already represented by c69_0. The 30 remaining operations have no candidate under these searches. Candidate counts do not measure correctness, resolved effects or population prevalence.

## Evidence boundaries

- c07_0 uses a client wrapper around node-ews 3.5.0. Microsoft Exchange documentation describes UpdateItem. This source documents the operation independently of the npm version.
- c47_0 uses a typed database context. The npm lock resolves Supabase and PostgREST to 2.93.2. The SDK constructs a DELETE request.
- c69_1 and c69_2 use a server factory. The pnpm lock resolves Supabase and PostgREST to 2.105.3. The SDK exposes upsert conflict handling and DELETE construction.
- c69_0 has both an RPC request builder and three previously located SQL definitions. Request construction leaves the deployed SQL version unresolved.

Supabase source revisions correspond to tags v2.93.2 and v2.105.3. Package manifests in these revisions use automated version placeholders. The analysis does not establish byte equivalence with published npm tarballs. Lockfiles describe a resolved build. The deployed build, request success, actual state changes and affected rows remain unknown.

The adapters use lexical patterns for two factory layouts and one typed context. Shadowing, alternative imports and changed layouts require further analysis. The method uses the existing development operation locations and pinned sources. No draft labels or model outputs guide matching at runtime. No holdout data, Qwen runs, paper results or detector rules changed.

## Reproduction

Follow RETRIEVAL.md to populate the pinned development cache and Git history. Run from Week 5 with Python 3.10+, Git and PyYAML. The first command downloads 11 files from the pinned GitHub revisions. Every file is SHA-256 checked. No sampled or vendor code runs.

    python vendor_retrieval.py ../../cache ../../sdk --fetch > ../../vendor_replay.json
    python test_vendor.py ../../cache ../../sdk
    python test_retrieval.py ../../cache

The tests compare regenerated records with vendor_summary.json and retrieval_summary.json. Use vendor_summary.json for caller and source links. Rerun without --fetch for offline use.
