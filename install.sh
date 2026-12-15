#!/usr/bin/env bash
# install.sh — Cài plugin "research-apps" (bộ skill research app) cho Claude Code,
# Codex, Gemini CLI, Cursor; và khởi tạo workspace research.
#
#   bash install.sh                          # hỏi từng bước (dễ nhất)
#   bash install.sh --tool claude            # chỉ cài plugin Claude Code
#   bash install.sh --tool all --workspace ~/research
#   curl -fsSL https://raw.githubusercontent.com/xuanthebui/research-apps/main/install.sh | bash -s -- --tool claude
#
# Tuỳ chọn:
#   --tool claude|codex|gemini|cursor|all|none   (nhiều tool: --tool claude,gemini)
#   --workspace DIR     thư mục workspace research (mặc định: thư mục hiện tại)
#   --scope user|project   phạm vi plugin Claude Code (mặc định: user)
#   --no-tools          không tải apktool/jadx (~150MB)
#   --uninstall         gỡ plugin + lệnh đã cài (không đụng apps/ knowledge/)
#   -y                  không hỏi, dùng mặc định
set -euo pipefail

PLUGIN=research-apps
MARKET=research-apps-marketplace
REPO_URL=https://github.com/xuanthebui/research-apps.git
SKILLS=(apk-research guide clone-spec apk-fetch apk-evidence remote-config runtime-probe app-survey
        research-brief brief-audit spec-build apk-spec-research spec-check
        ui-redesign research-memory ui-ux-pro-max)

TOOLS=""; WS=""; SCOPE=user; GET_TOOLS=1; YES=0; UNINSTALL=0
while [ $# -gt 0 ]; do
  case "$1" in
    --tool|--tools) TOOLS="$2"; shift 2 ;;
    --workspace) WS="$2"; shift 2 ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --no-tools) GET_TOOLS=0; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    -y|--yes) YES=1; shift ;;
    -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
    *) echo "Tuỳ chọn lạ: $1 (xem --help)"; exit 1 ;;
  esac
done

c_ok(){ printf '  \033[32m✔\033[0m %s\n' "$*"; }
c_warn(){ printf '  \033[33m!\033[0m %s\n' "$*"; }
step(){ printf '\n\033[1;36m▶ %s\033[0m\n' "$*"; }
has(){ command -v "$1" >/dev/null 2>&1; }
ask(){ # ask "câu hỏi" "mặc định"
  local a=""
  if [ "$YES" = 1 ] || ! { : </dev/tty; } 2>/dev/null; then echo "$2"; return; fi
  read -r -p "  $1 [$2]: " a </dev/tty || true; echo "${a:-$2}"
}

# ---------- 1. Tìm mã nguồn plugin ----------
SRC="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -z "$SRC" ] || [ ! -f "$SRC/.claude-plugin/plugin.json" ]; then
  SRC="$HOME/.research-apps"
  step "Tải mã nguồn plugin về $SRC"
  has git || { echo "Cần git: https://git-scm.com/downloads"; exit 1; }
  if [ -d "$SRC/.git" ]; then git -C "$SRC" pull --ff-only -q; else git clone -q --depth 1 "$REPO_URL" "$SRC"; fi
  c_ok "đã có mã nguồn"
fi

# ---------- 2. Hỏi (chế độ tương tác) ----------
if [ -z "$TOOLS" ]; then
  echo "Cài plugin research-apps cho công cụ nào?"
  echo "  claude · codex · gemini · cursor · all · none (chỉ tạo workspace)"
  TOOLS="$(ask 'Công cụ (phân tách bằng dấu phẩy)' claude)"
fi
[ "$TOOLS" = all ] && TOOLS="claude,codex,gemini,cursor"
if [ -z "$WS" ]; then
  if [ "$UNINSTALL" = 1 ]; then WS="$(pwd)"; else WS="$(ask 'Thư mục workspace research' "$(pwd)")"; fi
fi
mkdir -p "$WS"; WS="$(cd "$WS" && pwd)"
want(){ case ",$TOOLS," in *",$1,"*) return 0 ;; *) return 1 ;; esac; }

# ---------- Gỡ cài đặt ----------
if [ "$UNINSTALL" = 1 ]; then
  step "Gỡ research-apps"
  if has claude; then claude plugin uninstall "$PLUGIN@$MARKET" 2>/dev/null || true
    claude plugin marketplace remove "$MARKET" 2>/dev/null || true; c_ok "Claude Code"; fi
  rm -rf "$WS/.gemini/commands/$PLUGIN" "$WS"/.cursor/commands/$PLUGIN-*.md "$WS/.cursor/rules/$PLUGIN.mdc" \
         "${CODEX_HOME:-$HOME/.codex}"/prompts/$PLUGIN-*.md
  c_ok "đã gỡ lệnh Gemini/Cursor/Codex (giữ nguyên apps/, knowledge/)"; exit 0
fi

# ---------- 3. Khởi tạo workspace ----------
copy_nc(){ # copy_nc <src> <dst>  — không ghi đè file đã có
  [ -e "$1" ] || return 0
  if [ -d "$1" ]; then mkdir -p "$2"; (cd "$1" && tar --exclude='jadx' --exclude='apktool.jar' --exclude='__pycache__' -cf - .) \
       | (cd "$2" && tar --skip-old-files -xf - 2>/dev/null || tar -xkf - 2>/dev/null || true)
  elif [ ! -e "$2" ]; then mkdir -p "$(dirname "$2")"; cp "$1" "$2"; fi
}
step "Workspace: $WS"
if [ "$WS" = "$SRC" ]; then
  c_ok "đang ở chính repo plugin — bỏ qua bước copy"
else
  copy_nc "$SRC/.claude/rules"     "$WS/.claude/rules"
  copy_nc "$SRC/templates"         "$WS/templates"
  copy_nc "$SRC/assets"            "$WS/assets"
  for f in CLAUDE.md AGENTS.md GEMINI.md requirements.txt server.py; do copy_nc "$SRC/$f" "$WS/$f"; done
  for f in po-profile.md feedback-log.md decisions.md glossary.md; do copy_nc "$SRC/knowledge/$f" "$WS/knowledge/$f"; done
  copy_nc "$SRC/knowledge/patterns/_template.md"   "$WS/knowledge/patterns/_template.md"
  copy_nc "$SRC/knowledge/categories/_template.md" "$WS/knowledge/categories/_template.md"
  mkdir -p "$WS/apps"
  [ -e "$WS/INDEX.md" ] || { sed -n '1,7p' "$SRC/INDEX.md"; echo '| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |'; } > "$WS/INDEX.md"
  # Skill trỏ tới công cụ bằng đường dẫn tương đối .claude/skills/apk-research/tools/ → copy tools vào workspace.
  copy_nc "$SRC/.claude/skills/apk-research/tools" "$WS/.claude/skills/apk-research/tools"
  c_ok "rules · knowledge · templates · assets · tools (không ghi đè file sẵn có)"
fi

# Agent khác Claude cần SKILL.md nằm ngay trong workspace (Claude dùng bản trong plugin).
if want codex || want gemini || want cursor; then
  if [ "$WS" != "$SRC" ]; then
    for s in "${SKILLS[@]}"; do copy_nc "$SRC/.claude/skills/$s" "$WS/.claude/skills/$s"; done
    c_ok "SKILL.md cho Codex/Gemini/Cursor → .claude/skills/"
  fi
fi

desc(){ sed -n 's/^description: *//p' "$SRC/.claude/skills/$1/SKILL.md" | head -1 | cut -c1-150 | tr -d '"'; }
body(){ cat <<EOF
Đọc và làm theo đúng skill trong \`.claude/skills/$1/SKILL.md\` (kèm các file references/ nó trỏ tới).
Trước đó đọc 4 rule trong \`.claude/rules/\` (research-workflow, evidence-standard, knowledge-base, spec-standard).
Luật số 1: không bịa — không truy được về artifact thì ghi \`CẦN XÁC MINH\` (cái gì · vì sao · ai trả lời).
Tham số người dùng đưa: $2
EOF
}

# ---------- 4. Claude Code ----------
if want claude; then
  step "Claude Code — plugin $PLUGIN"
  if has claude; then
    claude plugin marketplace add "$SRC" >/dev/null 2>&1 || claude plugin marketplace update "$MARKET" >/dev/null 2>&1 || true
    if claude plugin install "$PLUGIN@$MARKET" --scope "$SCOPE" >/dev/null 2>&1; then
      c_ok "đã cài — gõ /research-apps:help trong Claude Code"
    else c_warn "lệnh CLI lỗi — cài tay trong Claude Code (xem bên dưới)"; fi
  else
    c_warn "không thấy lệnh 'claude' (đang dùng app Desktop?). Dán 2 lệnh này vào ô chat Claude Code:"
  fi
  echo "      /plugin marketplace add $SRC"
  echo "      /plugin install $PLUGIN@$MARKET"
fi

# ---------- 5. Gemini CLI: .gemini/commands/research-apps/*.toml → /research-apps:<skill> ----------
if want gemini; then
  step "Gemini CLI"
  d="$WS/.gemini/commands/$PLUGIN"; mkdir -p "$d"
  for s in "${SKILLS[@]}"; do
    { echo "description = \"$(desc "$s")\""; echo 'prompt = """'; body "$s" '{{args}}'; echo '"""'; } > "$d/$s.toml"
  done
  c_ok "${#SKILLS[@]} lệnh → gõ /research-apps:apk-research trong gemini"
fi

# ---------- 6. Cursor: .cursor/commands + rule luôn bật ----------
if want cursor; then
  step "Cursor"
  mkdir -p "$WS/.cursor/commands" "$WS/.cursor/rules"
  for s in "${SKILLS[@]}"; do body "$s" '(phần chữ gõ sau lệnh)' > "$WS/.cursor/commands/$PLUGIN-$s.md"; done
  cat > "$WS/.cursor/rules/$PLUGIN.mdc" <<'EOF'
---
description: Luật research app (không bịa, CẦN XÁC MINH)
alwaysApply: true
---
Đọc AGENTS.md và 4 rule trong .claude/rules/ trước khi làm việc. Quy trình từng bước ở .claude/skills/<tên>/SKILL.md.
EOF
  c_ok "${#SKILLS[@]} lệnh → gõ /research-apps-apk-research trong Cursor Agent"
fi

# ---------- 7. Codex CLI: prompts + đọc AGENTS.md ----------
if want codex; then
  step "Codex CLI"
  d="${CODEX_HOME:-$HOME/.codex}/prompts"; mkdir -p "$d"
  for s in "${SKILLS[@]}"; do
    { echo "---"; echo "description: $(desc "$s")"; echo "argument-hint: [APK | link | tên app]"; echo "---"; body "$s" '$ARGUMENTS'; } > "$d/$PLUGIN-$s.md"
  done
  c_ok "${#SKILLS[@]} lệnh → gõ /prompts:research-apps-apk-research trong codex (AGENTS.md tự nạp)"
fi

# ---------- 8. Công cụ nặng (apktool, jadx, openpyxl) ----------
if [ "$GET_TOOLS" = 1 ]; then
  step "Công cụ phân tích APK (apktool + jadx ~150MB, openpyxl)"
  PY="$(command -v python3 || command -v python || true)"
  if [ -z "$PY" ]; then c_warn "chưa có Python 3 — cài rồi chạy: python .claude/skills/apk-research/tools/setup_tools.py"
  elif [ "$(ask 'Tải ngay? (y/n)' y)" = y ]; then
    (cd "$WS" && "$PY" .claude/skills/apk-research/tools/setup_tools.py) || c_warn "setup_tools lỗi — chạy lại sau bằng /research-apps:setup"
  else c_warn "bỏ qua — chạy sau bằng /research-apps:setup"; fi
fi

step "Xong 🎉"
echo "  Mở thư mục $WS bằng công cụ bạn chọn, rồi gõ lệnh 'apk-research' (xem docs/PLUGIN.md để biết cú pháp từng tool)."
