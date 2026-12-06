# ?????? ?????? ?? ?????? D?A

????? ????? ???????: 2026-12-04.

## ?? ???? ???

???? ???? week2_da.py ?????? mapping_DA.md ?????? ????? ????? ????? ???? DA_rules_updated.

## ??????? ????????

????????? ???? ?????? ??????? ????????? ?? ???? v02? ?? ????? ????? ??????? ??????? ????????.

## ??????? ??????

- [DA_rules_updated](DA_rules_updated/README.md)
- [mapping_DA.md](mapping_DA.md)
- [MCP_Week_2_v02_Completion.zip](MCP_Week_2_v02_Completion.zip)
- [results](results/README.md)
- [week2_da.py](week2_da.py)

## ???? ?????? ???? ?????

??? ??? ?????? ????? ??? ??????? ????????? ????????? ???? ??????? ?????? ????? ?? ?????? ????. ????? ??????? ??????? ????? ?? Original_Backups ???? ??? ???????.

---

## README ?????? ??? ??? ??????? ????????

# Week 2 — مقارنة أوصاف MCP Tools بالـ annotations

المقارنة **D↔A** بتقيس التعارض بين الكلام اللي الوصف بيقوله عن الأداة وبين الـ hints المسجلة ليها. المقارنة التجريبية استخدمت ملف Menna للـ 40 أداة وملف مفاتيح العينة. الـ census يحدد نطاق التشغيل الكامل ومقام كل hint.

## نتيجة التشغيل التجريبي

| النطاق | النتيجة |
|---|---:|
| أدوات ملف الـ labeling | 40 |
| أدوات اتربطت بالمفتاح واتقارنت | 39 |
| أدوات عليها candidate inconsistency | 2 |
| أدوات بلا candidate وعليها review | 10 |
| أدوات بلا candidate أو review | 27 |
| أدوات استُبعدت بسبب اختلاف الوصف عن المفتاح | 1 |

| الـ hint محل المقارنة | المقام في الـ pilot | Candidates | Review لنفس الـ hint من دون candidate |
|---|---:|---:|---:|
| `readOnlyHint=true` | 22 | 0 | 2 |
| `destructiveHint=false` لما effective readOnly=false | 11 | 2 | 3 |
| `openWorldHint=false` | 19 | 0 | 1 |

- `sample_400:296`، **update_task**. الوصف بيقول إنه بيعدّل حقول task موجودة والـ hint بتقول `destructiveHint=false`. الوصف والـ annotation متاحين للمقارنة D↔A رغم غياب كود الحالة عن المقارنات المعتمدة على C.
- `sample_400:105`، **ledger_note**. الـ labeling رصد إضافة note وتحديث منفصل للـ status board. الحالة مرشحة بسبب التحديث المصنَّف `modifying`.
- `sample_400:291` خرجت من المقارنة لأن وصف الـ workbook مختلف عن وصف مفتاح العينة. ثلاثة أوصاف تانية امتدت بعد أول 500 حرف والتطابق في الجزء المسجل اتأكد.
- طبّقنا C10/C11 على نسخة التشغيل لحالتي بدء الـ widget وإيقاف الـ session. ملف الـ labeling الأصلي محفوظ. الـ pilot مبني على ملف annotator واحد من بيانات التطوير، والأرقام تخص العينة دي فقط.

الـ ID وكل claim اقتُبس منه دليل موجودين في `results/findings.csv`. ملف `results/comparisons.jsonl` فيه الـ annotations، الـ claims، والـ comparison لكل أداة. الاستبعادات والتعديلات في `results/pilot_audit.json`.

## Census v2

المصدر فيه **77,084 صف أداة** موزعين على **3,718 اسم server** و**77,077 مفتاح server/version/tool فريد**. كل صف له ID حسب ترتيب الملف. **77,047** صف فيهم وصف قابل للإرسال للموديل، و**37** الوصف فيها غايب أو فاضي. من الصفوف اللي فيها وصف، **52,135** عندها على الأقل hint مقيدة ينطبق عليها الـ profile الحالي.

| Hint | true | false | omitted | المقام القابل للفحص مع وصف |
|---|---:|---:|---:|---:|
| `readOnlyHint` | 43,309 | 9,756 | 24,019 | 43,307 |
| `destructiveHint` | 2,874 | 42,345 | 31,865 | 7,376 |
| `openWorldHint` | 27,880 | 19,284 | 29,920 | 19,283 |

`true` و`false` هنا هما القيم الظاهرة في بيانات الـ census. ده يشمل القيم اللي ممكن يكون الـ SDK هو اللي أظهرها. الـ omitted محفوظة كفئة مستقلة. الـ defaults تدخل في applicability عند الحاجة زي `readOnlyHint` الغايبة وقيمتها الفعالة false.

## قواعد المقارنة المستخدمة

استخدمنا `claims_pipeline.py` وملف `README.md` من مشروع Week 1 على commit `7b61128503bd6c5b9b3cb5b136564c3c70b5ad9c`. ملف الفريق `mapping_v0.4.md` وملفات نتائج الموديلين على الـ census لم تظهر في الفروع المتاحة. النتائج التجريبية موسومة باسم **Week 1 declaration v2** لحد مطابقة الـ mapping المتفق عليه.

| الـ hint | الـ candidate حسب Week 1 |
|---|---|
| `readOnlyHint=true` | الوصف ينسب للأداة write أو delete. التنفيذ وحده يتحول لـ review. |
| `destructiveHint=false` وينطبق | الوصف ينسب للأداة delete أو write مصنّف modifying أو mixed. الـ write mode المجهول يتحول لـ review. |
| `openWorldHint=false` | الوصف ينسب للأداة network ويبين إن الـ interaction domain مفتوح. الـ domain المجهول يتحول لـ review. |

المقارنة الأخيرة تغطي الـ domain اللي الوصف أثبته من خلال network claims. والـ candidate محتاج claim منسوبة للأداة نفسها ودليل نصي مطابق للوصف. عند تقديم ملفين، كل موديل بيتقارن لوحده. الـ joint candidate يشترط تطابق الـ hint والـ effect والـ scope والـ condition، وأي خلاف في الـ candidates يتحول لـ review. الـ per-effect vote موجود للتشخيص.

## التشغيل من PowerShell

فكي الملف في `D:\MCP Paper work\Week 2`. عدّلي `$repoPath` لو الـ clone عندك في مكان مختلف. جهزي الـ census JSONL من نفس الـ commit قبل دمج مخرجات الموديلات.

```powershell
Set-Location 'D:\MCP Paper work\Week 2'
$repoPath = 'D:\MCP Paper work\Week 1'
python .\week2_da.py --repo $repoPath --out .\registry prepare
```

`registry/census_descriptions.jsonl` يحتوي `tool_id` و`description` فقط، و`registry/census_annotations.jsonl` مخصص للمقارنة المحلية. استخدمي نفس نسختي الـ JSONL في التشغيل النهائي، وثبتي اسم وإصدار كل موديل والـ prompt وإعدادات التشغيل. السكربت بيطابق الـ IDs وبيتحقق من الـ evidence قبل حساب التناقضات.

```powershell
python .\week2_da.py --repo $repoPath --out .\registry_results compare --inputs .\registry\census_descriptions.jsonl --annotations .\registry\census_annotations.jsonl --predictions .\model_a.jsonl .\model_b.jsonl
```

إعادة تشغيل الـ pilot تحتاج `openpyxl` ونفس ملف Menna الأصلي.

```powershell
python -m pip install openpyxl
python .\week2_da.py --repo $repoPath --out .\pilot_replay pilot --workbook .\d_eval_40_menna.xlsx
```

[فرع Menna_week_1](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/tree/Menna_week_1)
