# MCP Tri-Consistency

Code, descriptions and annotations of MCP tools: when do they disagree, and
does it matter? Research code for the paper by Tasneem AbdElaziz and Menna Samy (AIU).

- **C(t)** what the code does (static analysis, `detector/`)
- **D(t)** what the description says (LLM extraction)
- **A(t)** what the annotations claim (`readOnlyHint`, `destructiveHint`, `openWorldHint`)

## Setup
```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```
`scripts/detect_languages.py` needs a read-only GitHub token in `GITHUB_TOKEN`.

## Pipeline
| Step | Script | Output |
|---|---|---|
| 1. Census with descriptions | `scripts/census.py` | `data/raw/census_v2/` |
| 2. Join with GitHub repos | `scripts/analyze_census.py` | `data/processed/census_joined.csv` |
| 3. Repo languages | `scripts/detect_languages.py` | `data/processed/repo_meta.jsonl` |
| 4. Filter (Python / TS) | `scripts/filter_census.py` | `data/processed/candidates.csv` |
| 5. Clone (full history) | `scripts/clone_repos.py` | `repos/`, `data/processed/repos_manifest.csv` |

See `data/README.md` for where each data file comes from.

## Layout
```
scripts/     data collection
detector/    sinks catalog, Python and TypeScript analyzers
labeling/    ground-truth guide and labels
data/        raw and processed data
repos/       cloned server repos (not committed)
```

---

# متابعة مشروع MCP حسب الأسابيع

آخر تحديث: 6 ديسمبر 2026. هذا الفهرس مبني على الملفات الموجودة محليًا، وليس على افتراض أن كل مهمة مخططة قد اكتملت.

## أين وصلنا؟

| الأسبوع | العمل | الحالة |
|---|---|---|
| [الأسبوع الأول](Week%201/README.md) | التجارب الأولية والمعايرة | الملفات موجودة؛ بعض قرارات المراجعة البشرية ما زالت غير موثقة |
| [الأسبوع الثاني](Week%202/README.md) | قواعد المقارنة وتجارب D↔A | القواعد والاختبارات جاهزة؛ الحسم والتقييم الكامل لم يكتملَا |
| [الأسبوع الثالث](Week%203/README.md) | Pilot81 ثم تصنيف أوصاف المجموعة الكاملة | جارٍ: تغطية 3,617 من 77,047 معرّفًا أصليًا، أي 4.69% |
| [الأسبوع الرابع](Week%204/README.md) | حزمة الأدلة وإعداد تقييم RQ1 مستقل | حزمة الأدلة وعينة مرشحة جاهزتان؛ ملفات التصنيف المستقل ما زالت قوالب |

## نقطة الاستئناف الحالية

مجلد العمل الأحدث الذي تم التحقق منه:
[Week 3/D_labeling_resume_03521/Full_D_Start](Week%203/D_labeling_resume_03521/Full_D_Start/).

قاعدة labels.sqlite تحتوي 3,492 وصفًا ممثلًا مصنفًا. التصدير يغطي 3,617 معرّفًا أصليًا مرة واحدة لكل معرّف. الباقي 53,141 وصفًا ممثلًا، يقابلها 73,430 معرّفًا أصليًا غير مغطى. المعرّف التالي: census_v2:3521. توجد 673 علامة needs_review في السجلات المصنفة؛ هذه السجلات مكتملة التصنيف وتحتاج مراجعة، ولا تعاد ضمن دفعات الأوصاف غير المصنفة.

الأولوية التالية: استكمال D من قاعدة البيانات، ثم حسم حالات المراجعة وتوثيق استقلال التقييم قبل تقديم نتائج نهائية للورقة.

## ترتيب الملفات وحفظ الأصول

- ملفات كل أسبوع موضحة في README الخاص به.
- مجلدات D_labeling_resume القديمة لقطات تاريخية؛ أرقامها لا تعني بالضرورة أنها تحتوي تصنيف المعرّف المكتوب في اسمها.
- أرشيف Week 3/Full_D_Start_updated.zip أقدم من مجلد العمل الحالي: تغطي لقطته 2,565 معرّفًا فقط.
- الملفات البحثية، قواعد البيانات، الأرشيفات، ونسخ التصنيف الأصلية بقيت في أماكنها.
- نُسخت ملفات README السابقة قبل استبدالها إلى Original_Backups؛ مسار النسخة وسجل التحقق داخل مجلد النسخة المؤرخ لهذا التحديث.
- بعض README القديمة داخل المجلدات الفرعية تحتوي نصًا عربيًا تالفًا أو أرقامًا تاريخية. استخدمي ملفات المتابعة الأسبوعية الحالية لمعرفة الحالة، وملفات النتائج الأصلية للتحقق من الأرقام.

## مراجع عامة

[القواعد المجمعة](MCP_Labeling_Rules_Consolidated.md) · [دليل المعايرة القديم](guide.md) · [الأسئلة المفتوحة](open_questions.md) · [خطة الورقة](MCP_Paper_Plan-v2.docx)

الدليل القديم والأسئلة المفتوحة يسجلان قرارات ومهام تاريخية؛ يجب مطابقة إصدار القواعد بنوع التجربة قبل التشغيل.
