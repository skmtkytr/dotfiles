# $ZDOTDIR/path.zsh — PATH (deduped, highest priority first).
# Sourced from .zshenv (every zsh) and again from .zprofile, because login
# shells run /etc/zprofile in between and macOS path_helper there moves the
# system dirs back in front of everything set here.
#
# mise shims first so starship/zoxide/etc resolve; `mise activate` in .zshrc
# layers the full per-directory env on top for interactive shells.
typeset -U path PATH
path=(
  $HOME/.local/share/mise/shims
  $HOME/.local/bin
  $XDG_DATA_HOME/cargo/bin
  $XDG_DATA_HOME/go/bin
  /usr/local/bin
  $path
)
# macOS (Homebrew) — only dirs that exist are added
for d in /opt/homebrew/bin /opt/homebrew/sbin /opt/homebrew/opt/llvm/bin; do
  [[ -d $d ]] && path=($d $path)
done
