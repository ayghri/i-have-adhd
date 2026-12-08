# نحوه نصب

<details>
<summary><strong>Claude Code</strong></summary>

### نصب

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

سپس دستور `/i-have-adhd` را تایپ کنید.

### بررسی صحت نصب

```bash
claude plugin list
```

### به‌روزرسانی

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### حذف نصب

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

یا اگر می‌خواهید نصب بماند اما غیرفعال شود: `claude plugin disable i-have-adhd`.

### همیشه فعال (اختیاری)

یک هوک `SessionStart` مجموعه قوانین کامل را در ابتدای هر نشست بارگذاری می‌کند و نیازی به تایپ `/i-have-adhd` نیست:

```bash
touch ~/.claude/.i-have-adhd-always
```

اگر از دایرکتوری پیکربندی سفارشی Claude استفاده می‌کنید، پرچم را در آنجا ایجاد کنید:

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

بازگشت به حالت فعال‌سازی دستی:

```bash
rm ~/.claude/.i-have-adhd-always
```

این هوک تنها زمانی اجرا می‌شود که فایل پرچم وجود داشته باشد، بنابراین نصب پلاگین به خودی خود چیزی را تغییر نمی‌دهد. دستور "stop adhd mode" همچنان آن را برای نشست جاری خاموش می‌کند.

</details>

<details>
<summary><strong>Codex</strong></summary>

### نصب

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

برای فراخوانی صریح مهارت، دستور `$i-have-adhd` را تایپ کنید. Codex آن را به صورت خودکار فعال نمی‌کند.

### بررسی صحت نصب

```bash
codex plugin list
```

### به‌روزرسانی

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### حذف نصب

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### همیشه فعال (اختیاری)

این خطوط را به فایل `~/.codex/AGENTS.md` اضافه کنید:

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

پلاگین از OpenCode V1 **نسخه 1.18.29 و جدیدتر** و V2 پشتیبانی می‌کند. مهارت و دستور `/i-have-adhd` را ثبت می‌کند و حالت همیشه فعال را به‌صورت اختیاری ارائه می‌دهد. نسخه‌های قدیمی‌تر V1 باید ارتقا یابند یا از پلاگین نسخه قبلی مهارت استفاده کنند.

### نصب

برای استفاده در همه پروژه‌ها:

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

برای نصب فعلی V1، ورودی `plugin` را در `opencode.json` نگه دارید. اگر به فایل بارگذار بالا تغییر می‌دهید، آن ورودی را حذف کنید.

یک نشست جدید شروع کنید و `/i-have-adhd` را وارد کنید. قوانین تا زمانی که `stop adhd mode` یا `normal mode` را بگویید فعال می‌مانند.

#### فقط مهارت و دستور (بدون حالت همیشه فعال)

روش دیگر این است که مهارت و دستور را از ریپازیتوری به پوشه‌های سراسری OpenCode کپی کنید:

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### بررسی صحت نصب

OpenCode را اجرا کنید، `/` را وارد کنید و مطمئن شوید `i-have-adhd` در فهرست دستورات دیده می‌شود.

### به‌روزرسانی

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

در روش نصب با کپی، ریپازیتوری را به‌روزرسانی کرده و هر دو فایل را دوباره کپی کنید.

### حذف نصب

فایل `~/.config/opencode/plugins/i-have-adhd.js` را حذف کنید. در روش نصب با کپی، `~/.config/opencode/skills/i-have-adhd/` و `~/.config/opencode/commands/i-have-adhd.md` را حذف کنید. برای نصب فعلی V1 با تنظیمات، ورودی `plugin` مربوط را حذف کنید.

### همیشه فعال (اختیاری)

به پلاگین نیاز دارد. ساختن فایل پرچم، تمام قوانین را در هر نوبت به پرامپت سیستم اضافه می‌کند:

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

دستور `stop adhd mode` یا `normal mode` از عامل می‌خواهد در نشست جاری به سبک پاسخ معمول برگردد. برای توقف تزریق خودکار، فایل پرچم را حذف کنید:

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

اگر `XDG_CONFIG_HOME` تنظیم شده است، در این مسیرها `~/.config` را با آن پوشه جایگزین کنید.

</details>

## نحوه فعال‌سازی

1. **نصب‌شده، اما فراخوانی‌نشده.** در Claude Code، Qwen Code و Codex، تا زمانی که مهارت را صریحاً فراخوانی نکنید، هیچ اتفاقی نمی‌افتد. Claude Code و Qwen Code گزینه `disable-model-invocation: true` را در `SKILL.md` رعایت می‌کنند؛ Codex نیز `policy.allow_implicit_invocation: false` را در `agents/openai.yaml` رعایت می‌کند. سایر ابزارها ممکن است توضیحات هر مهارت را در شروع بارگذاری کرده و خودشان آن را فعال کنند.
2. **شما آن را صریحاً فراخوانی می‌کنید.** در Claude Code یا Qwen Code دستور `/i-have-adhd`، یا در Codex دستور `$i-have-adhd` را تایپ کنید. قوانین برای آن نشست فعال می‌مانند. با "stop adhd mode" یا "normal mode" خاموش می‌شوند.
3. **شما فایل `~/.claude/.i-have-adhd-always` را لمس می‌کنید** (در Claude Code). یک هوک `SessionStart` مجموعه قوانین کامل را از پیام اول، در هر نشست بارگذاری می‌کند.
4. **شما قطعه کد همیشه فعال بالا را اضافه می‌کنید** (در سایر ابزارها). قوانین اصلی را در زمینه پایدار عامل شما نگه می‌دارد.

در Claude Code، Qwen Code و Codex، حد وسطی وجود ندارد: اگر آن را روشن نکرده‌اید، خاموش است.

## عیب‌یابی

**دستور `/i-have-adhd` در تکمیل خودکار نیست.** عامل را مجدداً راه‌اندازی کنید. فهرست پلاگین‌ها در شروع خوانده می‌شود.

**پرچم همیشه فعال اثری ندارد.** پلاگین را به‌روزرسانی کنید (`claude plugin marketplace update i-have-adhd` و سپس `claude plugin update i-have-adhd@i-have-adhd`) و مجدداً راه‌اندازی کنید. هوک‌ها در شروع خوانده می‌شوند و پرچم به نسخه‌ای از پلاگین نیاز دارد که `hooks/hooks.json` را ارائه می‌دهد.

**دستور `claude plugin marketplace add` با خطا مواجه می‌شود.** از فرم `owner/repo` استفاده کنید. یک مسیر محلی باید به ریشه ریپازیتوری اشاره کند، نه به `.claude-plugin/`.

**نصب شده اما پاسخ‌ها همچنان مقدمه‌چینی می‌کنند.** یک نشست جدید باز کنید. اگر همچنان انحراف وجود داشت، عبارت‌بندی را در `skills/i-have-adhd/SKILL.md` سخت‌گیرانه‌تر کنید.

**قوانین متفاوتی می‌خواهید.** فورک کنید، `skills/i-have-adhd/SKILL.md` را ویرایش کنید، سپس نسخه خود را جایگزین کنید:

```bash
claude plugin uninstall i-have-adhd            # ابتدا نسخه اصلی را حذف کنید:
claude plugin marketplace remove i-have-adhd   # نام فورک و نسخه اصلی هر دو یکسان است
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

مجدداً راه‌اندازی کنید، سپس `/i-have-adhd` را مجدداً فراخوانی کنید.