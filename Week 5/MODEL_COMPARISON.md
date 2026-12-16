# Granite and Qwen on remote service calls

## Decision

Keep Qwen2.5-Coder-7B-Instruct as the baseline for this quotation-based workflow. Granite 4.0 H Tiny often gave explanations where the prompt requested code fragments. Test a separate extraction step before switching. Neither model has an independent accuracy estimate here.

## Matched run

The original screen selected 84 tools from 497. It produced 121 tool and call associations. The verb rule decided 38. Both models received the same remaining 83 call-only inputs. Descriptions, annotations and the curated evidence catalog were excluded from inference. The four extra recovery calls are separate. The frozen paper and detector remain unchanged.

| Metric | Qwen | Granite |
|---|---:|---:|
| Valid JSON predictions | 83 | 83 |
| Resolved raw labels, including network-only | 82 | 83 |
| Retained under the original validator | 82 | 29 |
| Retained under complete normalized quotation matching | 69 | 2 |
| Extra tool and hint flags beyond v3 before validation | 16 | 16 |
| Extra flags after original validation | 16 | 3 |
| Extra flags after complete quotation matching | 15 | 1 |

The models agreed on 51 of 83 raw labels (61.4%). Agreement does not establish correctness. Flag counts include the 38 common verb decisions. The one remaining Granite flag under complete quotation matching comes from the shared verb rule. Granite's low flag count reflects extensive abstention. The earlier curated evidence review supports five additional modifying-write decisions, including two corrected witnesses. Those five reflect a post-hoc evidence policy and cannot be used to rank models.

For example, Granite assigned a read to the first HTTP GET and explained why. The explanation failed excerpt matching. Both models predicted modification on the JSON-SCADA settings update. Only Qwen supplied a matching excerpt. This separates evidence formatting from effect classification.

## Reproduction

From Week 5 run `python model_comparison/compare_models.py`. The script checks job and prompt hashes, identical operation order, validator outcomes and server settings. Run `python evidence_v1/validate.py` for the earlier evidence analysis. The archive Week5_Remote497.zip contains the complete relative paths. Extract it into Week 5 to reproduce the analyses.

The two CPU runs used llama.cpp b13171, four threads, a single slot, temperature zero, seed 2036 and a 200-token output budget. Both checkpoints used Q4_K_M. Granite used IBM revision 240a43d5efe7bdcfa4205b0019bb95e4cc6e5315. Each model manifest includes the verified SHA-256. Request times reflect separate sessions with different machine loads. They do not establish a hardware-controlled speed ranking.

## Reading order

- VALIDATION497.md records the earlier 17-tool development audit and initial chat-model pilot.
- paired497/FINDINGS.md records the completed Qwen run.
- evidence_v1/README.md separates matching predictions from evidence-based corrections.
- model_comparison/metrics.json and paired_calls.csv report the comparison. Earlier statements about pending runs describe the preceding stages.
