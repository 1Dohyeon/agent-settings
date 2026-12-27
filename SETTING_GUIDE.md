# SETTING_GUIDE

Claude Code 또는 Gemini(Antigravity)가 읽고 그대로 실행하는 설치 절차다.

- **핵심 원칙**: 경로는 추측하지 않고 묻는다 · 삭제 대신 `mv`로 백업한다 · 다른 곳을 가리키는 심링크는 승인 후 덮어쓴다 · 저장소에 아직 없는 항목은 건너뛴다 · 마지막에 결과를 보고한다.
- **경로 개념**: `~/.claude/`와 `~/.gemini/`는 각 도구가 고정으로 읽는 경로다. 이 문서의 `$SYNC`는 **이 기기에 clone된 `agent-settings` 저장소의 절대 경로**를 뜻하는 자리표시자이며, 셸 환경변수가 아니므로 모든 명령에서 실제 경로 문자열로 치환해 실행한다.
- **셸 주의**: 큰따옴표 안의 `~`는 확장되지 않으므로 명령에는 항상 `$HOME`이나 절대 경로를 쓴다.
- **원격 실행 시**: URL 내용만 요약해서 실행하지 않는다. 1단계에서 clone한 뒤 로컬 `SETTING_GUIDE.md`를 다시 읽고 2단계부터 진행한다.

---

## 연결 대상

### Claude (`~/.claude/`)

| 링크 경로 (`$HOME/.claude/...`) | 원본 (`$SYNC/...`) | 비고 |
| --- | --- | --- |
| `CLAUDE.md`, `settings.json` | 동명 파일 | |
| `agents`, `hooks`, `mods`, `rules`, `skills`, `templates` | 동명 디렉터리 | |
| `CLAUDE.local.md`, `settings.local.json` | 동명 파일 | gitignore, 3단계에서 생성 |

건드리지 않음: `sessions/`, `projects/`, `plugins/`, `backups/`, `history.jsonl`, `.credentials.json`

### Gemini / Antigravity (`~/.gemini/`)

| 링크 경로 (`$HOME/.gemini/...`) | 원본 (`$SYNC/...`) | 비고 |
| --- | --- | --- |
| `config/GEMINI.md` | `CLAUDE.md` | 공용 진입 지시문 |
| `config/skills.json` | `gemini/skills.json` | 없을 때만 `config/skills` → `$SYNC/skills`로 폴백 (둘 다 걸지 않음) |
| `config/rules` | `gemini/rules` | |
| `config/agents` | `gemini/agents` | |
| `config/hooks` | `hooks` | `hooks.json`에서 호출하는 공용 훅 스크립트 |
| `config/hooks.json` | `gemini/hooks.json` | |
| `config/mcp_config.json` | `gemini/mcp_config.json` | 원본이 있을 때만 |
| `antigravity-cli/settings.json` | `gemini/settings.json` | CLI 설정 |

건드리지 않음: `antigravity-cli/brain/` 및 인증·캐시·로그 파일

---

## 1. 저장소 확보 (`$SYNC` 확정)

fork는 필요 없고 로컬 clone만 있으면 된다. 아래 순서대로 찾고, 후보가 나오면 매번 **검증**을 통과해야 `$SYNC`로 확정한다.

**후보 검증 (세 조건 모두 통과 필수)**

```sh
git -C "<후보>" rev-parse --show-toplevel
git -C "<후보>" remote get-url origin
ls "<루트>/SETTING_GUIDE.md"
```

1. git 저장소일 것
2. `origin` URL에 `agent-settings`가 포함될 것 (`claude-sync` 등 다른 sync 저장소와 구분)
3. 루트에 `SETTING_GUIDE.md`가 있을 것

**탐색 순서**

1. **기존 심링크 확인**:
   ```sh
   readlink "$HOME/.claude/CLAUDE.md"
   readlink "$HOME/.gemini/config/GEMINI.md"
   ```
   경로가 나오면 각 상위 디렉터리를 검증한다. 둘 다 통과했는데 서로 다른 경로면 사용자에게 어느 쪽을 쓸지 묻는다.
2. **현재 작업 폴더 확인**: `git rev-parse --show-toplevel` 결과를 검증한다. 통과하면 그 경로를 쓸지 사용자에게 확인받는다.
3. **사용자에게 묻기**: 이미 clone해 둔 경로가 있는지 묻고, 있으면 검증한다. 없으면 clone 위치를 확인받는다(권장: `$HOME/agent-settings`). **경로를 추측하지 않는다.**
4. **clone**:
   ```sh
   git clone https://github.com/1Dohyeon/agent-settings.git "<확정 경로>"
   ```
   clone 직후 로컬 `SETTING_GUIDE.md`를 다시 읽고 2단계로 간다.

---

## 2. 대상 선택과 상태 점검 (읽기 전용)

1. **설치 대상 확정**: 사용자에게 Claude만 / Gemini만 / 둘 다 중 무엇을 세팅할지 확인한다(요청에 이미 명시돼 있으면 그대로 진행).
2. **원본 존재 확인**: 선택한 대상의 연결 표에서 `$SYNC` 안에 실제로 존재하는 원본만 추린다. 없는 항목은 끊어진 링크를 만들지 않고 건너뛸 목록에 기록한다.
3. **기존 상태 조회**:
   ```sh
   ls -l "$HOME/.claude"                                         # Claude 대상 시
   ls -l "$HOME/.gemini/config" "$HOME/.gemini/antigravity-cli"  # Gemini 대상 시
   ```

| 기존 상태 | 처리 |
| --- | --- |
| 없음 | 바로 링크 |
| `$SYNC` 안의 같은 원본을 가리키는 심링크 | 바로 링크 (변경 없음) |
| 다른 곳을 가리키는 심링크 (예: `claude-sync`, stow 등) | 원래 타깃을 보고하고 승인받은 뒤 덮어씀. 거절 시 해당 항목만 건너뜀 |
| 실제 파일·디렉터리 | 삭제하지 않고 백업 폴더로 `mv` 후 링크 |

백업 대상이나 덮어쓰기 승인 대상이 있으면 **링크 전에 한꺼번에 보고하고 확인받는다.**

---

## 3. 로컬 파일 준비

대상과 저장소 상태에 따라 gitignore된 기기별 파일을 만든다.

```sh
# Claude 대상 시
[ -e "$SYNC/CLAUDE.local.md" ] || : > "$SYNC/CLAUDE.local.md"
[ -e "$SYNC/settings.local.json" ] || printf '{}\n' > "$SYNC/settings.local.json"

# .env.example이 있을 때 (공통)
[ -e "$SYNC/.env" ] || cp "$SYNC/.env.example" "$SYNC/.env"
```

존재하는 로컬 파일이 모두 gitignore에 걸려 있는지 확인한다:

```sh
git -C "$SYNC" check-ignore -v <확인할 로컬 파일들>
```

ignore에서 빠진 파일이 있으면 커밋 사고를 막기 위해 사용자에게 알린다. `.env`를 이번에 새로 만들었으면 `.env.example`의 항목과 기본값을 보이고 이 기기에서 쓸 경로를 하나씩 물어 채운다(**추측 금지**). 이미 있던 `.env`는 고치지 않고 현재 값만 보고한다.

---

## 4. 백업과 심링크 생성

### 백업 (2단계에서 백업 대상이 있을 때만)

백업 폴더는 런타임 폴더와 섞이지 않도록 바깥에 둔다: Claude는 `$HOME/claude-backup`, Gemini는 `$HOME/gemini-backup`.

```sh
ls -d "$HOME/claude-backup" "$HOME/gemini-backup"
```

이미 존재하는 백업 폴더에는 **절대 옮기지 않는다**(`mv`가 이전 백업을 덮어씀). 안의 목록을 보여 주고 다른 백업 폴더 이름을 받는다. 백업하지 못한 항목은 링크도 걸지 않는다.

```sh
# Claude 백업
mkdir -p "$HOME/claude-backup"
mv "$HOME/.claude/<이름>" "$HOME/claude-backup/"

# Gemini 백업 (하위 경로 유지: config/, antigravity-cli/)
mkdir -p "$HOME/gemini-backup/config" "$HOME/gemini-backup/antigravity-cli"
mv "$HOME/.gemini/<하위경로>" "$HOME/gemini-backup/<하위경로>"
```

### 대상 폴더 준비

선택한 대상에 해당하는 폴더만 만든다.

```sh
mkdir -p "$HOME/.claude"
mkdir -p "$HOME/.gemini/config" "$HOME/.gemini/antigravity-cli"
```

### Windows 심링크 권한 확인 (Windows만)

권한이 없으면 `ln -s`가 에러 없이 복사본을 만든다. 먼저 확인한다:

```sh
MSYS=winsymlinks:nativestrict ln -sfn "$SYNC/README.md" "$SYNC/_symlink_test"
stat "$SYNC/_symlink_test"
rm -f "$SYNC/_symlink_test"
```

`symbolic link`가 아니면 중단하고 **설정 → 개인정보 및 보안 → 개발자용 → 개발자 모드** 활성화를 안내한다. 통과하면 아래 링크 명령 앞에 `MSYS=winsymlinks:nativestrict`를 붙여 실행한다.

### 심링크 생성

2단계에서 추린 **원본이 존재하고 건너뛰지 않기로 한 항목만** 실행한다.

```sh
# Claude
ln -sfn "$SYNC/agents" "$HOME/.claude/agents"
ln -sfn "$SYNC/hooks" "$HOME/.claude/hooks"
ln -sfn "$SYNC/mods" "$HOME/.claude/mods"
ln -sfn "$SYNC/rules" "$HOME/.claude/rules"
ln -sfn "$SYNC/skills" "$HOME/.claude/skills"
ln -sfn "$SYNC/templates" "$HOME/.claude/templates"
ln -sfn "$SYNC/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
ln -sfn "$SYNC/settings.json" "$HOME/.claude/settings.json"
ln -sfn "$SYNC/CLAUDE.local.md" "$HOME/.claude/CLAUDE.local.md"
ln -sfn "$SYNC/settings.local.json" "$HOME/.claude/settings.local.json"

# Gemini / Antigravity
ln -sfn "$SYNC/CLAUDE.md" "$HOME/.gemini/config/GEMINI.md"
# skills.json이 있으면 skills.json을, 없고 skills/만 있으면 config/skills를 링크 (택1)
ln -sfn "$SYNC/gemini/skills.json" "$HOME/.gemini/config/skills.json"
# (폴백) ln -sfn "$SYNC/skills" "$HOME/.gemini/config/skills"
ln -sfn "$SYNC/gemini/rules" "$HOME/.gemini/config/rules"
ln -sfn "$SYNC/gemini/agents" "$HOME/.gemini/config/agents"
ln -sfn "$SYNC/hooks" "$HOME/.gemini/config/hooks"
ln -sfn "$SYNC/gemini/hooks.json" "$HOME/.gemini/config/hooks.json"
ln -sfn "$SYNC/gemini/mcp_config.json" "$HOME/.gemini/config/mcp_config.json"
ln -sfn "$SYNC/gemini/settings.json" "$HOME/.gemini/antigravity-cli/settings.json"
```

---

## 5. 검증과 보고

### 검증

```sh
# Claude 대상 시
ls -l "$HOME/.claude"
find "$HOME/.claude" -maxdepth 1 -type l -exec test ! -e {} \; -print

# Gemini 대상 시
ls -l "$HOME/.gemini/config" "$HOME/.gemini/antigravity-cli"
find "$HOME/.gemini/config" "$HOME/.gemini/antigravity-cli" -maxdepth 1 -type l -exec test ! -e {} \; -print
```

- 방금 링크한 항목이 모두 `->`로 보이고 끊어진 링크 목록에 나오지 않아야 한다.
- 연결 표에 없는데 `$SYNC` 아래를 가리키는 기존 끊어진 링크는 다른 브랜치용일 수 있으므로 지우거나 옮기지 않고 그대로 둔다.

### 보고

- 확정한 `$SYNC` 경로와 대상별 연결된 링크 목록
- 백업 발생 시: 백업 폴더 경로, 옮긴 항목, 원복 명령(`mv`)
- 덮어쓴 기존 심링크가 있으면: 항목, 원래 타깃, 원복 명령(`ln -sfn`)
- 건너뛴 항목(원본 미존재 / 승인 거절)과 이유
- 새 세션부터 설정이 반영되므로 재시작 필요 안내 (Gemini는 `/mcp`로 MCP 상태 확인)
