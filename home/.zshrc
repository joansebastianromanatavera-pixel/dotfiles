# ---- Historial
HISTFILE=~/.zsh_history
HISTSIZE=20000
SAVEHIST=20000
setopt SHARE_HISTORY HIST_IGNORE_ALL_DUPS HIST_REDUCE_BLANKS

# ---- Comportamiento
setopt AUTO_CD INTERACTIVE_COMMENTS
bindkey -e
bindkey '^[[1;5C' forward-word
bindkey '^[[1;5D' backward-word
bindkey '^[[H' beginning-of-line
bindkey '^[[F' end-of-line
bindkey '^[[3~' delete-char

# ---- Autocompletado con menú
autoload -Uz compinit && compinit
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-z}={A-Za-z}'

# ---- PATH
export PATH="$HOME/.local/bin:$PATH"
export EDITOR=nano

# ---- Alias
alias ls='eza --icons --group-directories-first'
alias ll='eza -l --icons --git --group-directories-first'
alias la='eza -la --icons --git --group-directories-first'
alias tree='eza --tree --icons'
alias cat='bat --style=plain --paging=never'
alias update='sudo dnf upgrade -y && flatpak update -y'
alias reload='hyprctl reload && pkill -x waybar; waybar >/dev/null 2>&1 & disown'

# ---- Plugins
source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh 2>/dev/null
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#55555f'
[ -f /usr/share/fzf/shell/key-bindings.zsh ] && source /usr/share/fzf/shell/key-bindings.zsh
source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh 2>/dev/null

# ---- Prompt
eval "$(starship init zsh)"

# Resaltado monocromático
typeset -A ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[default]='fg=#f5f5f7'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#ff7a7a'
ZSH_HIGHLIGHT_STYLES[command]='fg=#ffffff,bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=#ffffff,bold'
ZSH_HIGHLIGHT_STYLES[alias]='fg=#ffffff,bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=#ffffff,bold'
ZSH_HIGHLIGHT_STYLES[precommand]='fg=#ffffff,bold'
ZSH_HIGHLIGHT_STYLES[path]='fg=#f5f5f7'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#b8b8c0'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#b8b8c0'
ZSH_HIGHLIGHT_STYLES[redirection]='fg=#8a8a92'
ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=#8a8a92'

# ---- Desarrollo
[ -f ~/.cargo/env ] && source ~/.cargo/env
export PATH="$HOME/go/bin:$PATH"
alias pgstart='sudo systemctl start postgresql && echo "PostgreSQL encendido"'
alias pgstop='sudo systemctl stop postgresql && echo "PostgreSQL apagado"'
alias docker='podman'
alias py='python3'
alias venv='python3 -m venv .venv && source .venv/bin/activate'
alias consumo='tail -n 10 /var/log/consumo-suspension.log 2>/dev/null || echo "Aún no hay suspensiones medidas"'
alias energia='sudo powertop'
alias fotos='sudo snapper -c root list'
alias foto='sudo snapper -c root create -d'
alias deshacer='f(){ sudo snapper -c root undochange "$1"..0; }; f'
