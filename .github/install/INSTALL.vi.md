# Cách cài đặt

<details>
<summary><strong>Antigravity (<code>agy</code>)</strong></summary>

### Cài đặt

```bash
agy plugin install https://github.com/ayghri/i-have-adhd
```

### Xác minh

```bash
agy plugin list
```

### Cập nhật

```bash
agy plugin uninstall i-have-adhd
agy plugin install https://github.com/ayghri/i-have-adhd
```

### Gỡ cài đặt

```bash
agy plugin uninstall i-have-adhd
```

Hoặc giữ nguyên cài đặt và tắt bằng `agy plugin disable i-have-adhd`.

### Luôn bật (không bắt buộc)

Thêm vào `~/.gemini/GEMINI.md`:

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```

</details>

<details>
<summary><strong>Claude Code</strong></summary>

### Cài đặt

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

Gõ `/i-have-adhd`.

### Xác minh

```bash
claude plugin list
```

### Cập nhật

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### Gỡ cài đặt

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

Hoặc giữ nguyên cài đặt và tắt bằng `claude plugin disable i-have-adhd`.

### Luôn bật (không bắt buộc)

Hook `SessionStart` tải toàn bộ bộ quy tắc khi bắt đầu mỗi phiên, không cần `/i-have-adhd`:

```bash
touch ~/.claude/.i-have-adhd-always
```

Nếu bạn dùng thư mục cấu hình Claude tùy chỉnh, hãy tạo tệp cờ ở đó thay vào đó:

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

Để trở lại chế độ bật khi cần:

```bash
rm ~/.claude/.i-have-adhd-always
```

Hook chỉ chạy khi tệp cờ tồn tại, vì vậy chỉ cài plugin sẽ không tự thay đổi gì. "stop adhd mode" vẫn tắt chế độ này cho phiên hiện tại.

</details>


<details>
<summary><strong>Codex</strong></summary>

### Cài đặt

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

Gọi skill một cách rõ ràng bằng cách gõ `$i-have-adhd`. Codex sẽ không tự động kích hoạt skill.

### Xác minh

```bash
codex plugin list
```

### Cập nhật

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### Gỡ cài đặt

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### Luôn bật (không bắt buộc)

Thêm vào `~/.codex/AGENTS.md`:

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```

</details>

<details>
<summary><strong>Qoder IDE và Qoder CLI</strong></summary>

Qoder tải trực tiếp `skills/i-have-adhd/SKILL.md` chuẩn qua định dạng plugin gốc. Không duy trì bản sao quy tắc riêng cho Qoder.

### Cài đặt (CLI)

```bash
git clone https://github.com/ayghri/i-have-adhd.git
qoder plugins validate ./i-have-adhd
qoder plugins install ./i-have-adhd
```

Các bản Qoder CLI cũ có thể dùng tên lệnh `qodercli`; hãy dùng cùng các lệnh con với tên đó.

### Cài đặt (IDE)

Clone kho rồi tạo gói ZIP cho Qoder:

```bash
python3 i-have-adhd/scripts/package_qoder_plugin.py
```

Trong Qoder IDE, mở **Extensions → Plugins → Add Plugins → Upload Plugin** rồi chọn `i-have-adhd/dist/qoder/i-have-adhd-0.3.0.zip`. Upload Plugin nhận gói ZIP, không nhận thư mục kho đã clone. [Hướng dẫn chính thức](https://docs.qoder.com/qoder/plugins).

### Xác minh và kích hoạt

```bash
qoder plugins list
```

Trong tác vụ Qoder mới, gõ `/` và chọn `/i-have-adhd`. Quy tắc duy trì đến khi bạn nói `stop adhd mode` hoặc `normal mode`.

Qoder cũng có thể tự chọn Skill đã cài khi yêu cầu khớp với mô tả. Tài liệu chính thức chỉ nêu `name` và `description` là siêu dữ liệu Skill, không nêu `disable-model-invocation`.

### Cập nhật

```bash
git -C i-have-adhd pull --ff-only
qoder plugins uninstall i-have-adhd
qoder plugins install ./i-have-adhd
```

### Gỡ cài đặt

```bash
qoder plugins uninstall i-have-adhd
```

### Luôn bật (không bắt buộc)

Hook luôn bật yêu cầu `node` có trong `PATH` của tiến trình Hook không tương tác. Bản thân Skill không cần Node và vẫn có thể được gọi bằng `/i-have-adhd` nếu runtime Hook tùy chọn không khả dụng.

```bash
mkdir -p "${QODER_CONFIG_DIR:-$HOME/.qoder}"
touch "${QODER_CONFIG_DIR:-$HOME/.qoder}/.i-have-adhd-always"
```

Bắt đầu tác vụ Qoder mới. Hook `SessionStart` chèn quy tắc chuẩn từ tin nhắn đầu tiên và chèn lại khi tạo tác vụ mới, tiếp tục, xóa hoặc nén ngữ cảnh. Để trở lại chế độ theo yêu cầu:

```bash
rm "${QODER_CONFIG_DIR:-$HOME/.qoder}/.i-have-adhd-always"
```

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

Gemini CLI không có chợ plugin nên có hai cách tích hợp sẵn: **lệnh tùy chỉnh** (chỉ bật khi gọi) hoặc **extension** (luôn bật sau khi cài). Cách dùng lệnh phù hợp với hành vi mặc định của skill; hãy chọn cách này trừ khi bạn muốn áp dụng quy tắc cho mọi phiên.

### Cài đặt (command, opt-in)

```bash
mkdir -p ~/.gemini/commands
curl -fsSL https://raw.githubusercontent.com/ayghri/i-have-adhd/main/skills/i-have-adhd/agents/gemini.toml \
  -o ~/.gemini/commands/i-have-adhd.toml
```

Bắt đầu phiên mới và gõ `/i-have-adhd`. Skill sẽ bật trong suốt phiên đó.

### Cài đặt (extension, always-on)

```bash
gemini extensions install https://github.com/ayghri/i-have-adhd
```

Extension tải `GEMINI.md`, tệp nhập toàn bộ skill, nên quy tắc được áp dụng từ tin nhắn đầu tiên. Máy phải cài `git`.

### Xác minh

```bash
gemini extensions list          # cách dùng extension
ls ~/.gemini/commands           # command route: i-have-adhd.toml present
```

Hoặc gõ `/` trong một phiên và xác nhận `i-have-adhd` có trong danh sách.

### Cập nhật

```bash
gemini extensions update i-have-adhd    # cách dùng extension
# cách dùng lệnh: chạy lại curl ở trên
```

### Gỡ cài đặt

```bash
gemini extensions uninstall i-have-adhd    # cách dùng extension
rm ~/.gemini/commands/i-have-adhd.toml     # command route
```

</details>

<details>
<summary><strong>GitHub Copilot (VS Code and Copilot CLI)</strong></summary>

Copilot đọc Agent Skills trực tiếp: cùng một `SKILL.md`, không cần chuyển đổi. Trong dự án, Copilot quét `.github/skills/`, `.claude/skills/`, `.agents/skills/`; trên toàn hệ thống, nó quét `~/.copilot/skills/`, `~/.agents/skills/`.

### Cài đặt

```bash
npx skills add ayghri/i-have-adhd -a github-copilot        # dự án này
npx skills add ayghri/i-have-adhd -a github-copilot -g     # mọi dự án
```

Nếu không dùng CLI, hãy sao chép thư mục skill vào bất kỳ thư mục nào Copilot quét:

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.copilot/skills
cp -R i-have-adhd/skills/i-have-adhd ~/.copilot/skills/
```

### Xác minh

Gõ `/` trong ô chat và xác nhận `i-have-adhd` xuất hiện. Hoặc:

```bash
npx skills list
npx skills ls -g    # nếu đã cài toàn cục
```

### Cập nhật

```bash
npx skills update i-have-adhd
```

Hoặc sao chép lại thư mục sau `git pull`.

### Gỡ cài đặt

```bash
npx skills remove i-have-adhd
```

Hoặc xóa thư mục `i-have-adhd` khỏi thư mục skills nơi nó được cài.

### Lưu ý về kích hoạt

Copilot tuân theo `disable-model-invocation`: không có gì được áp dụng cho đến khi bạn gọi skill, giống Claude Code (đã kiểm thử trong [#60](https://github.com/ayghri/i-have-adhd/pull/60)).

### Luôn bật (không bắt buộc)

Thêm khối dưới đây vào `.github/copilot-instructions.md` của dự án (Copilot đọc nó trong mọi cuộc chat):

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```

</details>

<details>
<summary><strong>Hermes</strong></summary>

### Cài đặt

```bash
hermes skills install ayghri/i-have-adhd/skills/i-have-adhd
```

Gõ `/i-have-adhd`. The skill installs into `~/.hermes/skills/` and is exposed as a slash command at the next session start.

Muốn xem trước? Thêm repo này làm nguồn skill (một "tap"), rồi tìm kiếm và cài đặt:

```bash
hermes skills tap add ayghri/i-have-adhd
hermes skills search adhd
hermes skills install ayghri/i-have-adhd/skills/i-have-adhd
```

### Xác minh

```bash
hermes skills list
```

### Cập nhật

```bash
hermes skills update i-have-adhd
```

### Gỡ cài đặt

```bash
hermes skills uninstall i-have-adhd
```

Hoặc xóa cả tap bằng `hermes skills tap remove ayghri/i-have-adhd`.

### Luôn bật (không bắt buộc)

Thêm vào `AGENTS.md` trong thư mục làm việc (Hermes tải theo từng thư mục), hoặc vào `SOUL.md` của persona để dùng cho mọi phiên:

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```

</details>

<details>
<summary><strong>Kimi Code CLI</strong></summary>

### Cài đặt

Hãy bắt đầu một phiên Kimi Code, rồi:

1. Chạy `/plugins`.
2. Chọn **Custom**.
3. Dán `https://github.com/ayghri/i-have-adhd` rồi nhấn Enter.
4. Chọn **Trust and install**.

Dùng lệnh slash `/skill:i-have-adhd:i-have-adhd` để gọi skill một cách rõ ràng.

### Cập nhật

Trong phiên Kimi Code, chạy `/plugins`, đưa con trỏ đến **I Have ADHD**, rồi nhấn `Enter`.

### Gỡ cài đặt

Trong phiên Kimi Code, chạy `/plugins`, đưa con trỏ đến **I Have ADHD**, rồi nhấn `D`.

</details>


<details>
<summary><strong>OpenCode</strong></summary>

Plugin hỗ trợ OpenCode V1 **từ 1.18.29** và V2. Plugin đăng ký skill, lệnh `/i-have-adhd` và chế độ luôn bật tùy chọn. V1 cũ hơn cần nâng cấp hoặc dùng plugin từ bản phát hành skill trước đó.

### Cài đặt

Để dùng trong mọi dự án:

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

Với cài đặt V1 hiện có, giữ mục `plugin` trong `opencode.json`. Nếu chuyển sang tệp nạp ở trên, hãy xóa mục đó.

Mở phiên mới và nhập `/i-have-adhd`. Các quy tắc duy trì đến khi bạn nói `stop adhd mode` hoặc `normal mode`.

#### Chỉ skill và lệnh (không có chế độ luôn bật)

Hoặc sao chép skill và lệnh từ kho mã vào các thư mục toàn cục của OpenCode:

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### Kiểm tra

Khởi động OpenCode, nhập `/` và xác nhận `i-have-adhd` có trong danh sách lệnh.

### Cập nhật

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

Với cách cài bằng sao chép, cập nhật kho mã rồi sao chép lại hai tệp.

### Gỡ cài đặt

Xóa `~/.config/opencode/plugins/i-have-adhd.js`. Với cách cài bằng sao chép, xóa `~/.config/opencode/skills/i-have-adhd/` và `~/.config/opencode/commands/i-have-adhd.md`. Với cài đặt V1 dùng cấu hình hiện có, xóa mục `plugin` tương ứng.

### Luôn bật (không bắt buộc)

Cần plugin. Khi tạo tệp cờ, toàn bộ quy tắc được thêm vào lời nhắc hệ thống ở mỗi lượt:

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

`stop adhd mode` hoặc `normal mode` yêu cầu agent trở lại cách trả lời mặc định trong phiên hiện tại. Xóa tệp cờ để ngừng tự động thêm quy tắc:

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

Nếu có đặt `XDG_CONFIG_HOME`, thay `~/.config` trong các đường dẫn này bằng thư mục đó.

</details>

<details>
<summary><strong>Pi</strong></summary>

Pi triển khai chuẩn Agent Skills nên tải trực tiếp cùng một `SKILL.md`, không cần chuyển đổi. Cách gọi của Pi khác các công cụ khác: skill được gọi bằng `/skill:<name>`.

### Cài đặt

```bash
npx skills add ayghri/i-have-adhd -a pi -y
```

Muốn dùng hệ thống tệp? Pi tìm skill trong `~/.pi/agent/skills/` và `~/.agents/skills/` (toàn cục), cùng `.pi/skills/` và `.agents/skills/` (dự án):

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.pi/agent/skills
cp -R i-have-adhd/skills/i-have-adhd ~/.pi/agent/skills/
```

Bật lệnh gạch chéo cho skill trong `settings.json` của Pi:

```json
{ "enableSkillCommands": true }
```

Bắt đầu phiên mới và gõ `/skill:i-have-adhd:i-have-adhd`.

### Xác minh

```bash
npx skills list
```

Hoặc gõ `/skill:` trong một phiên và xác nhận `i-have-adhd` có trong danh sách.

### Cập nhật

```bash
npx skills update i-have-adhd
```

Hoặc sao chép lại thư mục sau `git pull`.

### Gỡ cài đặt

```bash
npx skills remove i-have-adhd
```

Hoặc xóa `~/.pi/agent/skills/i-have-adhd`.

### Luôn bật (không bắt buộc)

Thêm vào `AGENTS.md` của dự án:

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```

</details>


<details>
<summary><strong>Qwen Code</strong></summary>

### Cài đặt

```bash
qwen extensions install ayghri/i-have-adhd
```

Qwen Code hỗ trợ dạng viết tắt GitHub và cài kho lưu trữ này dưới dạng extension gốc. Extension sẽ phát hiện skill trong `skills/`.

Gõ `/i-have-adhd` để gọi skill một cách rõ ràng. Chỉ cài extension sẽ không thay đổi đầu ra cho đến khi skill được gọi.

### Xác minh

```bash
qwen extensions list
```

Sau đó, bắt đầu một phiên Qwen Code mới và chạy:

```text
/skills
```

Xác nhận `i-have-adhd` xuất hiện trong danh sách.

### Cập nhật

```bash
qwen extensions update i-have-adhd
```

### Gỡ cài đặt

```bash
qwen extensions uninstall i-have-adhd
```

</details>

<details>
<summary><strong>Zed</strong></summary>

Agent của Zed đọc Agent Skills trực tiếp: cùng một `SKILL.md`, không cần chuyển đổi. ("Rules" cũ của Zed đã được thay bằng Skills cùng hướng dẫn trong `AGENTS.md`.)

### Cài đặt

Trong Agent Panel, mở trình quản lý Skills, chọn **Create skill from URL** (cũng có trong bảng lệnh dưới tên `agent: create skill from url`), rồi dán:

```
https://github.com/ayghri/i-have-adhd/blob/main/skills/i-have-adhd/SKILL.md
```

Lưu ở phạm vi **User** cho mọi dự án hoặc **Project** cho một dự án. Sau đó gõ `/i-have-adhd` trong Agent Panel.

Muốn dùng hệ thống tệp? Clone repo và đặt thư mục skill vào thư mục skills của người dùng:

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.agents/skills
cp -R i-have-adhd/skills/i-have-adhd ~/.agents/skills/
```

### Xác minh

Mở trình quản lý Skills trong Agent Panel và xác nhận `i-have-adhd` có trong danh sách. Hoặc gõ `/` và xác nhận nó xuất hiện.

### Cập nhật

Nhập lại từ cùng URL (ghi đè), hoặc sao chép lại thư mục sau `git pull`.

### Gỡ cài đặt

Xóa `i-have-adhd` khỏi trình quản lý Skills, hoặc xóa `~/.agents/skills/i-have-adhd`.

### Luôn bật (không bắt buộc)

Thêm vào `~/.config/zed/AGENTS.md` cá nhân:

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```

</details>

<details>
<summary><strong>Cursor, Amp và mọi môi trường agent-skills khác</strong></summary>

Hoạt động với mọi môi trường đọc Agent Skills. Thay `-a <agent>` bằng agent của bạn.

### Cài đặt

```bash
npx skills add ayghri/i-have-adhd                  # this workspace
npx skills add ayghri/i-have-adhd -g               # mọi dự án
npx skills add ayghri/i-have-adhd -a cursor -y     # one agent only
npx skills add ayghri/i-have-adhd -a opencode -y
```

Mở cuộc chat agent mới và gõ `/i-have-adhd`.

Nếu không dùng CLI, sao chép thư mục skill vào đường dẫn mà agent quét:

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.cursor/skills     # Cursor. Dùng .agents/skills cho OpenCode hoặc đường dẫn riêng của agent
cp -R i-have-adhd/skills/i-have-adhd ~/.cursor/skills/
```

### Xác minh

```bash
npx skills list
npx skills ls -g    # nếu đã cài toàn cục
```

### Cập nhật

```bash
npx skills update i-have-adhd
npx skills update -g    # nếu đã cài toàn cục
```

### Gỡ cài đặt

```bash
npx skills remove i-have-adhd
npx skills remove i-have-adhd -g    # nếu đã cài toàn cục
```

### Luôn bật (không bắt buộc)

Dán nội dung này vào tệp quy tắc lâu dài của agent. Cursor: **Settings → Rules → User Rules**, hoặc quy tắc dự án trong `.cursor/rules/` với `alwaysApply: true`. OpenCode: `~/.config/opencode/AGENTS.md`.

```markdown
## Phong cách đầu ra

Người đọc có ADHD. Hãy định dạng mọi phản hồi để họ có thể hành động ngay:

1. Bắt đầu bằng câu trả lời hoặc hành động tiếp theo: ưu tiên lệnh, đường dẫn hoặc đoạn mã.
2. Đánh số công việc nhiều bước; mỗi bước chỉ có một hành động rõ ràng.
3. Kết thúc bằng một hành động tiếp theo có thể làm trong chưa đến hai phút.
4. Hoàn tất vấn đề hiện tại trước khi nêu vấn đề mới.
5. Nhắc lại tiến độ ở mỗi lượt ("đã xong bước 3/5").
6. Ước tính thời gian bằng đơn vị cụ thể, không nói "một chút".
7. Sau khi thay đổi, hãy cho biết điều gì hiện đã hoạt động.
8. Với lỗi, nêu vị trí, nguyên nhân và cách sửa một cách khách quan.
9. Giới hạn danh sách ở 5 mục.
10. Không mở đầu, không tóm tắt lại, không lời kết.

Ngoại lệ: giải thích đầy đủ khi được yêu cầu. Xác nhận trước thao tác phá hủy dữ liệu. Sau ba lần sửa thất bại, dừng lại và nêu giả định đáng ngờ. Nếu yêu cầu mơ hồ, hãy hỏi một câu ngắn.
```
</details>


## Cơ chế kích hoạt

1. **Đã cài nhưng chưa gọi.** Trong Claude Code, Qwen Code và Codex, không có gì xảy ra cho đến khi gọi rõ ràng. Claude Code và Qwen Code tuân theo `disable-model-invocation: true`; Codex tuân theo `policy.allow_implicit_invocation: false`. Qoder và các môi trường khác có thể tự chọn Skill đã cài dựa trên mô tả.
2. **Bạn gọi skill một cách rõ ràng.** Gõ `/i-have-adhd` trong Claude Code, Qwen Code hoặc Qoder, hoặc `$i-have-adhd` trong Codex. Quy tắc bật trong phiên đó. "stop adhd mode" hoặc "normal mode" sẽ tắt chúng.
3. **Bạn tạo `~/.claude/.i-have-adhd-always`** (Claude Code). Hook `SessionStart` tải toàn bộ quy tắc từ tin nhắn đầu tiên trong mọi phiên.
4. **Bạn thêm đoạn luôn bật ở trên** (các môi trường khác). Điều này giữ quy tắc cốt lõi trong ngữ cảnh lâu dài của agent.

Trong Claude Code, Qwen Code và Codex không có trạng thái trung gian: nếu bạn chưa bật thì nó đang tắt.

## Khắc phục sự cố

**`/i-have-adhd` không có trong tự động hoàn thành.** Khởi động lại agent. Chỉ mục plugin được đọc khi khởi động.

**Cờ luôn bật không có tác dụng.** Cập nhật plugin (`claude plugin marketplace update i-have-adhd`, sau đó `claude plugin update i-have-adhd@i-have-adhd`) và khởi động lại. Hook được đọc khi khởi động, và cờ cần phiên bản plugin có `hooks/hooks.json`.

**`claude plugin marketplace add` thất bại.** Dùng dạng `owner/repo`. Đường dẫn cục bộ phải trỏ đến thư mục gốc repo, không phải `.claude-plugin/`.

**Đã cài nhưng phản hồi vẫn có lời mở đầu.** Mở phiên mới. Nếu vẫn lệch, hãy làm chặt hơn cách diễn đạt trong `skills/i-have-adhd/SKILL.md`.

**Muốn quy tắc khác.** Fork repo, sửa `skills/i-have-adhd/SKILL.md`, rồi chuyển sang bản của bạn:

```bash
claude plugin uninstall i-have-adhd            # gỡ bản upstream trước:
claude plugin marketplace remove i-have-adhd   # fork và upstream dùng cùng tên
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

Khởi động lại rồi gọi `/i-have-adhd` lần nữa.

**Thiếu skill sau `npx skills add`.** Mở cuộc chat agent mới. Skill được lập chỉ mục khi bắt đầu phiên. Xác nhận thư mục nằm ở nơi agent quét (`~/.cursor/skills/` cho Cursor, `.agents/skills/` cho OpenCode) và `name` trong frontmatter khớp tên thư mục.
