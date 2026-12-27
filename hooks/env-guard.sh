#!/bin/sh
# Gemini가 비밀 env 파일을 읽지 못하게 막는다(PreToolUse). Gemini 전용이다.
#   - 비밀 env 파일은 이름이 .env이거나 .env.<무엇>인 파일이다. .env.example, .env.sample, .env.template은 뺀다.
#   - 읽기 도구(read_file, view_file, grep_search)의 인자가 그런 파일을 가리키면 거부(deny)한다.
#   - run_command의 명령에 그런 파일이 나오면 항상 묻는다(force_ask). worktree를 만들 때 .env를 복사하는 작업이 있어 막지는 않는다.
#   - 파일 이름이 명령이나 인자에 드러나지 않는 경우(grep -r로 폴더째 읽기, 변수나 와일드카드 .en*, 스크립트 안에서 읽기)는 막지 못한다.
# jq 없이 sh, sed, grep만 쓴다. 그 밖에는 {}를 출력한다.

export LC_ALL=C

input=$({ command -p cat 2>/dev/null || cat; } 2>/dev/null)

ph=$(printf '\001')

# JSON 문자열의 흔한 이스케이프를 푼다. 줄바꿈(\n)과 \u00XX(&, <, > 등)는 명령 구분자로 본다.
unesc() {
    sed "s/\\\\\\\\/$ph/g; s/\\\\\"/\"/g; s/\\\\\\//\\//g; s/\\\\n/;/g; s/\\\\t/ /g; s/\\\\u00[0-9a-fA-F][0-9a-fA-F]/;/g; s/$ph/\\\\/g"
}

# 한 줄에 하나씩 받은 경로나 단어 중에 비밀 env 파일이 있는지 본다. macOS는 대소문자를 구분하지 않아 -i로 본다.
has_secret() {
    grep -i -E '(^|/)\.env(\.[^/]*|[*?[][^/]*)?$' | grep -q -i -v -E '(^|/)\.env\.(example|sample|template)$'
}

# lastUserInput 같은 다른 필드에 적힌 .env에 걸리지 않게 toolCall의 args 객체만 본다(중첩 한 단계까지).
str='"([^"\\]|\\.)*"'
args=$(printf '%s' "$input" \
    | sed -n -E 's/.*"args"[[:space:]]*:[[:space:]]*(\{([^{}"]|'"$str"'|\{([^{}"]|'"$str"')*\})*\}).*/\1/p')

cmd=$(printf '%s' "$args" \
    | sed -n -E 's/.*"CommandLine"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' \
    | unesc)

if [ -n "$cmd" ]; then
    # 명령은 공백, 따옴표, 셸 기호, =, :(git show HEAD:.env) 자리에서 단어로 나눈다.
    if printf '%s\n' "$cmd" | grep -o -E "[^][:space:];&|()<>=:,{}\"'\`]+" | has_secret; then
        printf '%s' '{"decision":"force_ask","reason":"명령에 비밀 env 파일(.env)이 있습니다. 값이 출력되지 않는지 확인하세요."}'
        exit 0
    fi
elif printf '%s' "$args" | grep -o -E "$str" | sed 's/^"//; s/"$//' | unesc | has_secret; then
    printf '%s' '{"decision":"deny","reason":"비밀 env 파일(.env)은 읽지 않습니다. 필요한 변수 이름은 .env.example을 보거나 사용자에게 물으세요."}'
    exit 0
fi

printf '{}'
