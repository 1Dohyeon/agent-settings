---
name: save-docs
description: 'plans와 worklog 저장소의 현재 상태를 커밋하고 push한다. 사용자가 문서 저장이나 push를 요청할 때만 쓴다. 예: "/save-docs", "save-docs 해줘", "plans 푸시해줘"'
allowed-tools: Bash(sh:*)
---

# save-docs

plans와 worklog 저장소의 현재 상태를 커밋하고 push한다.
세션 종료 훅(`hooks/save-docs.sh`)이 돌지 않았을 때 수동으로 쓴다.

!`sh ~/.claude/hooks/save-docs.sh`

위 전처리 명령이 자동 실행되지 않은 환경(Gemini / Antigravity 등)에서는 `sh ~/.gemini/config/hooks/save-docs.sh`(또는 `sh ~/.claude/hooks/save-docs.sh`)를 직접 실행한다.

위 실행 결과(커밋과 push 여부, "변경 없음" 등)를 사용자에게 요약해 보고한다. 그 외 작업은 하지 않는다.
