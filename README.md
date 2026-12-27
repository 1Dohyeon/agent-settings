# agent-settings

Claude Code(`~/.claude/`)와 Gemini / Antigravity(`~/.gemini/`)의 규칙, 스킬, 에이전트, 훅, 설정을 한 저장소에서 관리하고 심링크로 동기화한다.

## Install

Claude 또는 Gemini(Antigravity)에게 아래 한 줄을 그대로 전달한다.

```
https://github.com/1Dohyeon/agent-settings 읽고 설치해줘
```

설치 절차는 에이전트가 [SETTING_GUIDE.md](SETTING_GUIDE.md)를 따라 진행한다.

## 구조

공용 원본을 한 벌 두고, 스키마가 다른 항목만 `gemini/` 어댑터로 분리한다.

```text
agent-settings
├── CLAUDE.md           # 항상 로드되는 최소 지시 (Claude: CLAUDE.md, Gemini: GEMINI.md)
├── settings.json       # Claude 권한과 훅 등록
├── .env.example        # 기기별 경로 값의 기본값 (.env로 복사해 이 기기 값을 적음)
├── SETTING_GUIDE.md    # Claude / Gemini 설치 절차
├── rules/              # Claude 작업 규칙 원본
├── skills/             # 공용 진입점 스킬과 도구 스킬
├── agents/             # Claude 서브에이전트 원본
├── hooks/              # 훅 스크립트 (Claude / Gemini 입출력 분기)
├── templates/          # 공용 계획 문서 틀
├── mods/               # Claude 전용 화면 mod
├── ci/                 # PR 멘션 리뷰 CI의 스크립트, 지시, 설명
├── .github/workflows/  # PR 멘션 리뷰 워크플로 (재사용 워크플로와 호출 파일)
├── scripts/
│   └── build-gemini.py # rules/, agents/ 원본에서 gemini/ 어댑터 자동 생성
└── gemini/             # Gemini(Antigravity) 어댑터
    ├── settings.json   # ~/.gemini/antigravity-cli/settings.json
    ├── hooks.json      # ~/.gemini/config/hooks.json (hooks/를 --gemini 모드로 호출)
    ├── mcp_config.json # ~/.gemini/config/mcp_config.json (선택)
    ├── rules/          # frontmatter 변환된 규칙 → ~/.gemini/config/rules
    └── agents/         # frontmatter 변환된 에이전트 → ~/.gemini/config/agents
```

## 지원 범위 (Claude vs Gemini / Antigravity)

| 영역 | Claude (`~/.claude/`) | Gemini / Antigravity (`~/.gemini/`) | 비고 |
| --- | --- | --- | --- |
| 진입 지시문 | `CLAUDE.md` | `config/GEMINI.md` | 동일 파일 공용 |
| 스킬 · 템플릿 | `skills/`, `templates/` | `config/skills/` (또는 `config/skills.json`) | Claude 전용 스킬 전처리(`!`...``) 제외 |
| 규칙 | `rules/` (`paths:`) | `config/rules/` (`trigger` / `globs`) | 본문 공용, `scripts/build-gemini.py`로 변환 |
| 서브에이전트 | `agents/` | `config/agents/` | 본문 공용, `scripts/build-gemini.py`로 변환 |
| 훅 (`SessionStart`, `PreToolUse`) | `settings.json`, `hooks/` | `config/hooks.json`, `config/hooks/` | `hooks/*.sh --gemini` 입출력 분기 |
| CLI 설정 · 권한 | `settings.json` | `antigravity-cli/settings.json` | 권한 문법 분리 관리 |
| `SessionEnd` 자동 저장 | 지원 | 미지원 | `/save-docs` 수동 실행으로 대체 |
| 화면 mod (`mods/`) | 지원 | 미지원 | Claude 전용 |

## 참고

- **v1.0**: Claude Code 전용 설정만 제공하며, 이 저장소의 [v1.0 브랜치](https://github.com/1Dohyeon/agent-settings/tree/v1.0)에서 확인할 수 있다.
