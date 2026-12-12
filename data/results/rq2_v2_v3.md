# Detector v2 vs v3 (RQ2 robustness check)

v3 adds three fixes found by mutation testing: Python methods of same-module classes,
Python functions inside module-level if/try/with blocks, and TS registration wrappers.

## v2

- tools: 32,350; analyzed (handler resolved): 28,999; unanalyzed: 3,351 (10.4%)
- lenient, all tools (lower bound): 3,176/32,350 = 9.8% (95% CI 9.5-10.1)
- lenient, analyzed tools: 3,176/28,999 = 11.0% (95% CI 10.6-11.3)
- strict, all tools: 4,080/32,350 = 12.6% (95% CI 12.3-13.0)
- strict, analyzed tools: 4,080/28,999 = 14.1% (95% CI 13.7-14.5)
- repositories with a lenient inconsistency: 503/2,163 (23.3%); over repositories with an analyzed tool: 503/1,998 (25.2%)

## v3

- tools: 32,353; analyzed (handler resolved): 29,464; unanalyzed: 2,889 (8.9%)
- lenient, all tools (lower bound): 3,218/32,353 = 9.9% (95% CI 9.6-10.3)
- lenient, analyzed tools: 3,218/29,464 = 10.9% (95% CI 10.6-11.3)
- strict, all tools: 4,163/32,353 = 12.9% (95% CI 12.5-13.2)
- strict, analyzed tools: 4,163/29,464 = 14.1% (95% CI 13.7-14.5)
- repositories with a lenient inconsistency: 509/2,163 (23.5%); over repositories with an analyzed tool: 509/2,010 (25.3%)

## Changes (tools present in both scans)

- tools in both: 32,350; only v2: 0; only v3: 3
- entry newly analyzed: 462
- entry same: 31,888
- lenient new: 39
- lenient same: 32,311
- strict new: 80
- strict same: 32,270

### Lenient verdict changes by repository

- hamzakammar/mcp-workspace: 23
- Coly010/rtistree: 7
- ayzekhdawy/turkiye-mcp: 4
- borgels/mcp-server-intempus: 2
- kathw3881/chicplanetbykatwells: 1
- denvey/ai-todos: 1
- PHUICMT/mcp-mt5: 1

Tools only in v3 that are flagged (lenient): 3
- RishiMadhavan-ui/hackmidwest-2026 services/mcp-store/main.py:192 browse
- RishiMadhavan-ui/hackmidwest-2026 services/mcp-store/main.py:238 create_checkout
- RishiMadhavan-ui/hackmidwest-2026 services/mcp-store/main.py:257 complete_checkout
