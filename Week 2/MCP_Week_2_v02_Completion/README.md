# ???? ????? D?A v0.2

????? ????? ???????: 2026-12-04.

## ?? ???? ???

??? NEXT_RUN.md: ??? ?????? 39 ???? ??????? ?? ???? candidate ????? ?10 ????? review. ????? ?????? ???????? ??????? ???????? C ?D ?????? ??????? ?????. ????? 81 ???? ????? ?????? ???? results.

## ??????? ????????

??????? ?????? ?????????? ?????? ???? ??? sample_400:291. ?????? sample_400:296 ????? ?? D?A ????? ??????? ?? ????????? ???????? ??? ????? ??? ???????. ?????? ???? Week 3 ??????.

## ??????? ??????

- [adjudication](adjudication/README.md)
- [claims_schema_DA_v02.json](claims_schema_DA_v02.json)
- [description_batch](description_batch/README.md)
- [mapping_02.py](mapping_02.py)
- [mapping_DA.md](mapping_DA.md)
- [NEXT_RUN.md](NEXT_RUN.md)
- [prompt_DA_v02.txt](prompt_DA_v02.txt)
- [results](results/README.md)
- [smoke](smoke/README.md)
- [week2_da.py](week2_da.py)

## ???? ?????? ???? ?????

??? ??? ?????? ????? ??? ??????? ????????? ????????? ???? ??????? ?????? ????? ?? ?????? ????. ????? ??????? ??????? ????? ?? Original_Backups ???? ??? ???????.

---

## README ?????? ??? ??? ??????? ????????

# Week 2 — مقارنة أوصاف MCP Tools بالـ annotations

المقارنة **D↔A** بتقيس التعارض بين الكلام اللي الوصف بيقوله عن الأداة وبين الـ hints المسجلة ليها. المقارنة التجريبية استخدمت ملف Menna للـ 40 أداة وملف مفاتيح العينة. الـ census يحدد نطاق التشغيل الكامل ومقام كل hint.

## نتيجة التشغيل التجريبي بقواعد D→A v0.2

| النطاق | النتيجة |
|---|---:|
| أدوات ملف الـ labeling | 40 |
| أدوات اتربطت بالمفتاح واتقارنت | 39 |
| أدوات عليها candidate inconsistency | 1 |
| أدوات بلا candidate وعليها review | 10 |
| أدوات بلا candidate أو review | 28 |
| أدوات استُبعدت بسبب اختلاف الوصف عن المفتاح | 1 |

| الـ hint محل المقارنة | المقام في الـ pilot | Candidates | Review لنفس الـ hint من دون candidate |
|---|---:|---:|---:|
| `readOnlyHint=true` | 22 | 0 | 1 |
| `destructiveHint=false` لما effective readOnly=false | 11 | 1 | 4 |
| `openWorldHint=false` | 19 | 0 | 1 |
| M2b، delete أو overwrite فقط | 11 | 0 | 4 |

مقارنةً بالتشغيل السابق، `run_audit` هي الحالة الوحيدة اللي اتغير حكمها. الوصف بيثبت audit ثابت فخرجت من review الخاص بـ `readOnlyHint=true`. `update_task` لسه candidate في M2 لأن الوصف يثبت تعديل حقول موجودة. M2b يتطلب حذف أو overwrite، فوصف `update_task` ما يدعمش candidate فيه. الـ 4 حالات review في M2b محسوبة ضمن الـ 11 حالة المنطبق عليها الـ hint.

- `sample_400:296`، **update_task**. الوصف بيقول إنه بيعدّل حقول task موجودة والـ hint بتقول `destructiveHint=false`. الوصف والـ annotation متاحين للمقارنة D↔A رغم غياب كود الحالة عن المقارنات المعتمدة على C.
- `sample_400:105`، **ledger_note**، اتحولت من candidate إلى review. إضافة الـ note واضحة، لكن `refresh the status board` ممكن تعني تحديث عرض أو تعديل بيانات محفوظة. سجّلنا claim التحديث كـ `uncertain` بناءً على D1.
- `sample_400:319`، **upload_document**. رجوع `doc_id` يسيب طريقة التخزين غير محسومة، فسجّلنا claim الكتابة كـ `uncertain` حسب D1a. وصف `teams_auth_complete` بيذكر تخزين الـ credential صراحةً، فـ write يفضل `affirmed` والـ mode مجهول.
- `sample_400:291` خرجت من المقارنة لأن وصف الـ workbook مختلف عن وصف مفتاح العينة. ثلاثة أوصاف تانية امتدت بعد أول 500 حرف والتطابق في الجزء المسجل اتأكد.
- طبّقنا C10/C11 على نسخة التشغيل لحالتي بدء الـ widget وإيقاف الـ session. ملف الـ labeling الأصلي محفوظ. الـ pilot مبني على ملف annotator واحد من بيانات التطوير، والأرقام تخص العينة دي فقط.

الـ ID وكل claim اقتُبس منه دليل موجودين في `results/findings.csv`. ملف `results/comparisons.jsonl` فيه الـ annotations والـ claims والـ comparison لكل أداة. الاستبعادات والتعديلات في `results/pilot_audit.json`، وفرق الأحكام في `results/verdict_changes.json`. ملفات `_v01` فيها نتائج التشغيل السابق لنفس الأدوات.

## Census v2

المصدر فيه **77,084 صف أداة** موزعين على **3,718 اسم server** و**77,077 مفتاح server/version/tool فريد**. كل صف له ID حسب ترتيب الملف. **77,047** صف فيهم وصف قابل للإرسال للموديل، و**37** الوصف فيها غايب أو فاضي. من الصفوف اللي فيها وصف، **52,135** عندها على الأقل hint مقيدة ينطبق عليها الـ profile الحالي.

| Hint | true | false | omitted | المقام القابل للفحص مع وصف |
|---|---:|---:|---:|---:|
| `readOnlyHint` | 43,309 | 9,756 | 24,019 | 43,307 |
| `destructiveHint` | 2,874 | 42,345 | 31,865 | 7,376 |
| `openWorldHint` | 27,880 | 19,284 | 29,920 | 19,283 |

`true` و`false` هنا هما القيم الظاهرة في بيانات الـ census. ده يشمل القيم اللي ممكن يكون الـ SDK هو اللي أظهرها. الـ omitted محفوظة كفئة مستقلة. الـ defaults تدخل في applicability عند الحاجة زي `readOnlyHint` الغايبة وقيمتها الفعالة false.

## قواعد المقارنة المستخدمة

استخدمنا `claims_pipeline.py` من Week 1 على commit `7b61128503bd6c5b9b3cb5b136564c3c70b5ad9c` للتحقق من الاقتباسات وتجميع الـ claims. ملف `mapping_02.py` يطبق مسودة `mapping_DA.md` v0.2 على أدلة الوصف. ملف الفريق `mapping_v0.4.md` يحدد **C↔A في RQ1**، ومدخلاته الـ C labels النهائية.

الـ census summary جاهز. حساب نسب D↔A على كل الـ census يعتمد على ملفَي نتائج الموديلين للـ description extraction.

| الـ hint | الـ candidate حسب D→A v0.2 |
|---|---|
| `readOnlyHint=true` | الوصف ينسب للأداة write أو delete، مباشرةً أو بالاستدلال من تنفيذ غير مقيّد لمدخلات المستخدم. تشغيل برنامج ثابت وحده لا يدعم candidate. |
| `destructiveHint=false` وينطبق | الوصف يدعم delete أو write مصنّف modifying أو overwrite. الـ write mode المجهول يتحول لـ review. |
| M2b | نفس تطبيق الـ destructive hint، مع حساب delete أو overwrite فقط. |
| `openWorldHint=false` | الوصف ينسب للأداة network ويبين إن الـ interaction domain مفتوح. الـ domain المجهول يتحول لـ review. |

في ملف مخرجات الموديل، سجّلي `mode` للـ write بقيمة additive أو modifying أو overwrite أو unknown. سجّلي `execution_mode` في claim التنفيذ بقيمة fixed_program أو restricted_input أو unrestricted_input أو unknown. مخرجات الـ extraction القديمة اللي فيها mixed أو مفيهاش execution_mode محتاجة مراجعة الأدلة قبل اعتبارها مخرجات v0.2. السكربت يعامل القيم المفقودة أو mixed كغير محسومة.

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
