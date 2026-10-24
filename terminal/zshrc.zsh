source <(fzf --zsh)
# fzf Ctrl+R only sees what is saved; zsh default SAVEHIST was 10000 vs HISTSIZE 50000
SAVEHIST=50000
export BAT_THEME="Monokai Extended"
alias lg='lazygit'

# Claude Code snapshots aliases into its shell, so keep ls/cat/cd stock there
if [[ -z $CLAUDECODE ]]; then
  eval "$(zoxide init zsh --cmd cd)"
  alias ls='eza'
  alias cat='bat'
else
  eval "$(zoxide init zsh)"
fi
