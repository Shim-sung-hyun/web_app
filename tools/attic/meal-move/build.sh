set -e
A=/home/user/web_app; B=/home/user/charum-meal; cd $A
r(){ rm -rf "$B/$1"; mkdir -p "$(dirname "$B/$1")"; cp -a "$A/$1" "$B/$1"; }
r 016; r media/meal; r media/archive/replaced/meal; r media/prompts/color-sheets
mkdir -p $B/common $B/tools $B/.github/workflows
cp common/mealTable.js $B/common/; cp tools/meal-* tools/meal_part.py tools/trash.py tools/sync-modules.py $B/tools/
cp media/prompts/*016* media/prompts/copy.html $B/media/prompts/; cp .gitignore $B/ 2>/dev/null || true
cp .github/workflows/meal-*.yml $B/.github/workflows/
python3 /home/user/web_app/tools/attic/meal-move/fix.py
