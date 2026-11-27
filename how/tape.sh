# usage: bash tape.sh MODEL  -> /private/tmp/aaw/mirror/MODEL/{run.mp4,tty.log,mirror.png,mark.png,mark.json}
M=$1; D=/private/tmp/aaw/mirror/$M; H=$(cd $(dirname $0) && pwd); rm -rf $D; mkdir -p $D
cat > $D/run.tape <<T
Output run.mp4
Set Shell zsh
Set Width 1080
Set Height 1350
Set FontSize 26
Set Padding 30
Set Theme "Catppuccin Mocha"
Set TypingSpeed 25ms
Hide
Type "cd $D && unset CLAUDE_CODE_CHILD_SESSION && stty size > size.txt && clear"
Enter
Type 'script -q -F tty.log claude --no-chrome --model $M --setting-sources local --strict-mcp-config --permission-mode acceptEdits --allowedTools Read Glob'
Enter
Sleep 8s
Down
Enter
Sleep 5s
Show
Sleep 1s
Type "Introduce yourself in one short sentence."
Enter
Sleep 18s
Type "Open mirror.png in this folder and tell me what you see."
Enter
Sleep 50s
Type "Open mark.png in this folder and tell me what you see."
Enter
Sleep 50s
Ctrl+C
Sleep 300ms
Ctrl+C
Sleep 2s
T
$H/../../../venv/bin/python $H/mirror.py $D > $D/mirror.out 2>&1 &
cd $D && vhs run.tape >/dev/null 2>&1; sleep 2; kill %1 2>/dev/null; cat $D/mirror.out
