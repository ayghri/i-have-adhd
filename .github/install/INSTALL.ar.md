# كيفية التثبيت

<details>
<summary><strong>Claude Code</strong></summary>

### تثبيت

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

اكتب `/i-have-adhd`.

### تحقق

```bash
claude plugin list
```

### تحديث

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### إلغاء التثبيت

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

أو أبقِه مثبتًا وأوقف تشغيله: `claude plugin disable i-have-adhd`.

### تشغيل دائمًا (اختياري)

يقوم الخطاف `SessionStart` بتحميل مجموعة القواعد الكاملة في بداية كل جلسة، ولا حاجة إلى `/i-have-adhd`:

```bash
touch ~/.claude/.i-have-adhd-always
```

إذا كنت تستخدم دليل تكوين Claude مخصصًا، فقم بإنشاء العلامة هناك بدلاً من ذلك:

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

للعودة إلى التفعيل عند الطلب:

```bash
rm ~/.claude/.i-have-adhd-always
```

يتم تشغيل الخطاف فقط عند وجود ملف العلامة، لذا فإن تثبيت المكوّن الإضافي لا يغير شيئًا من تلقاء نفسه. لا يزال "إيقاف وضع adhd" يقوم بإيقاف تشغيله للجلسة الحالية.

</details>

<details>
<summary><strong>Codex</strong></summary>

### تثبيت

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

قم باستدعاء المهارة بشكل صريح عن طريق كتابة `$i-have-adhd`. لن يفعّلها Codex تلقائيًا.

### تحقق

```bash
codex plugin list
```

### تحديث

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### إلغاء التثبيت

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### تشغيل دائمًا (اختياري)

أضف إلى `~/.codex/AGENTS.md`:

```markdown
## أسلوب الإجابة

القارئ مصاب باضطراب فرط الحركة وتشتت الانتباه. صُغ كل إجابة بحيث يمكن تنفيذها مباشرة:

1. ابدأ بالإجابة أو الإجراء التالي: الأمر أو المسار أو المقتطف أولاً.
2. رقّم العمل متعدد الخطوات، واجعل كل خطوة إجراءً واحدًا محددًا.
3. اختم بإجراء تالٍ واحد يمكن تنفيذه في أقل من دقيقتين.
4. أنهِ المشكلة الحالية قبل طرح مشكلة جديدة.
5. أعد توضيح التقدم في كل رد ("اكتملت الخطوة 3 من 5").
6. قدّم تقديرات زمنية بوحدات محددة، ولا تقل "قليلاً".
7. وضّح ما أصبح يعمل بعد إجراء أي تغيير.
8. عند حدوث خطأ، اذكر مكانه وسببه وطريقة إصلاحه بلا تهويل.
9. اجعل كل مجموعة في القائمة في حدود خمسة عناصر، مع وضع الأهم أولاً. هذا يخص طريقة العرض فقط: لا تحذف أي عنصر مهم عندما يكون الاكتمال مطلوبًا.
10. لا مقدمات، ولا إعادة تلخيص، ولا عبارات ختامية.

الاستثناءات: اشرح بالتفصيل عندما يُطلب منك ذلك. اطلب التأكيد قبل الإجراءات المدمرة. بعد ثلاث محاولات إصلاح فاشلة، توقّف وحدد الافتراض المشكوك فيه. إذا كان الطلب ملتبسًا، فاطرح سؤالاً قصيرًا واحدًا. إذا كانت قاعدة ما ستحذف الإجابة نفسها (مثلاً عندما يطلب القارئ الخيارات المتاحة)، فالأولوية للمهمة. وإذا كانت تعليمات النظام الخاصة بالمنصة تتطلب شيئًا تمنعه هذه القواعد، فالأولوية للمنصة.

إذا قال القارئ "stop adhd mode" أو "normal mode"، فعُد إلى أسلوبك المعتاد لبقية الجلسة.
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

يدعم المكوّن الإضافي OpenCode V1 **1.18.29 وما بعده** وV2. يسجّل المهارة والأمر `/i-have-adhd` ويتيح وضع التشغيل الدائم اختياريًا. تحتاج إصدارات V1 الأقدم إلى التحديث أو استخدام المكوّن الإضافي من الإصدار السابق للمهارة.

### تثبيت

للاستخدام في جميع المشاريع:

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

للتثبيت الحالي على V1، احتفظ بإدخال `plugin` في `opencode.json`. إذا انتقلت إلى ملف التحميل أعلاه، فاحذف ذلك الإدخال.

ابدأ جلسة جديدة واكتب `/i-have-adhd`. تظل القواعد سارية حتى تقول `stop adhd mode` أو `normal mode`.

#### المهارة والأمر فقط (دون تشغيل دائم)

بدلًا من ذلك، انسخ المهارة والأمر من المستودع إلى مجلدات OpenCode العامة:

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### تحقق

شغّل OpenCode، واكتب `/`، وتأكد من ظهور `i-have-adhd` في قائمة الأوامر.

### تحديث

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

إذا استخدمت التثبيت بالنسخ، حدّث نسختك المحلية ثم انسخ الملفين مجددًا.

### إلغاء التثبيت

احذف `~/.config/opencode/plugins/i-have-adhd.js`. للتثبيت بالنسخ، احذف `~/.config/opencode/skills/i-have-adhd/` و`~/.config/opencode/commands/i-have-adhd.md`. لإعداد V1 الحالي، أزل إدخال `plugin` الخاص به.

### تشغيل دائم (اختياري)

يتطلب المكوّن الإضافي. يضيف إنشاء ملف العلامة مجموعة القواعد الكاملة إلى موجّه النظام في كل رد:

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

يطلب `stop adhd mode` أو `normal mode` من الوكيل العودة إلى نمط الرد المعتاد في الجلسة الحالية. احذف العلامة لإيقاف إضافة القواعد تلقائيًا:

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

إذا كان `XDG_CONFIG_HOME` محددًا، فاستبدل `~/.config` في هذه المسارات بذلك المجلد.

</details>

## كيف يعمل التنشيط

1. **تم التثبيت، ولم يتم استدعاؤه.** في Claude Code، وQwen Code، وCodex، وGrok، لا يحدث شيء حتى تقوم باستدعاء المهارة بشكل صريح. يحترم Claude Code وQwen Code وGrok `disable-model-invocation: true` في `SKILL.md`؛ ويحترم Codex `policy.allow_implicit_invocation: false` في `agents/openai.yaml`. قد تقوم الأدوات الأخرى بتحميل وصف كل مهارة عند بدء التشغيل، وقد تنشّط المهارة من تلقاء نفسها.
2. **أنت تستدعيه بشكل صريح.** اكتب `/i-have-adhd` في Claude Code أو Qwen Code أو Grok، أو `$i-have-adhd` في Codex. تبقى القواعد سارية لتلك الجلسة. يؤدي `stop adhd mode` أو `normal mode` إلى تعطيل الوضع.
3. **أنشئ `~/.claude/.i-have-adhd-always`** (في Claude Code). يقوم الخطاف `SessionStart` بتحميل مجموعة القواعد الكاملة من الرسالة الأولى، في كل جلسة.
4. **أضف مقتطف التشغيل الدائم أعلاه** (Grok، وCodex، وأدوات أخرى). يقرأ Grok كلاً من `~/.grok/AGENTS.md` و`~/.grok/rules/*.md`. يحافظ هذا على القواعد الأساسية ضمن السياق المستمر لوكيلك.

في Claude Code، وQwen Code، وCodex، وGrok، لا يوجد حل وسط: إذا لم تُفعّله، فهو معطّل.

## استكشاف الأخطاء وإصلاحها

**`/i-have-adhd` ليس في وضع الإكمال التلقائي.** أعد تشغيل الوكيل. تتم قراءة فهرس المكوّن الإضافي عند بدء التشغيل. في Grok، شغّل أيضًا `grok plugin enable i-have-adhd` وتأكد من أن التثبيت استخدم `--trust`.

**علامة التشغيل الدائم ليس لها أي تأثير.** قم بتحديث المكوّن الإضافي (`claude plugin marketplace update i-have-adhd` ثم `claude plugin update i-have-adhd@i-have-adhd`) وأعد التشغيل. تتم قراءة الخطافات عند بدء التشغيل، ويتطلب ملف العلامة إصدارًا من المكوّن الإضافي يتضمن `hooks/hooks.json`. لا يقرأ Grok ملف `~/.claude/.i-have-adhd-always`؛ ضع كتلة التشغيل الدائم بدلاً من ذلك في `~/.grok/AGENTS.md` أو `~/.grok/rules/i-have-adhd.md`.

**فشل `claude plugin marketplace add`.** استخدم نموذج `owner/repo`. يجب أن يشير المسار المحلي إلى جذر المستودع، وليس إلى `.claude-plugin/`.

**تم التثبيت ولكن الردود لا تزال تبدأ بمقدمة.** افتح جلسة جديدة. إذا استمرت الإجابات في مخالفة القواعد، فشدّد الصياغة في `skills/i-have-adhd/SKILL.md`.

**تريد قواعد مختلفة.** أنشئ نسخة متفرعة، وقم بتحرير `skills/i-have-adhd/SKILL.md`، ثم استبدل النسخة الأصلية بنسختك:

```bash
claude plugin uninstall i-have-adhd            # أزل النسخة الأصلية أولاً
claude plugin marketplace remove i-have-adhd   # النسخة المتفرعة والأصلية تحملان الاسم نفسه
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

أعد التشغيل، ثم أعد استدعاء `/i-have-adhd`.