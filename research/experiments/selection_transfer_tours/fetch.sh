set -e
cd /tmp/rrl-pomo-selection
base=https://raw.githubusercontent.com/yd-kwon/POMO/d7c3d6ea580499a53e874fe9e065f69e799a8551/NEW_py_ver/TSP
for f in POMO/TSPEnv.py POMO/TSPModel.py POMO/test_n100.py TSProblemDef.py POMO/result/saved_tsp50_model/checkpoint-1000.pt; do curl -fsSL "$base/$f" -o "${f##*/}"; done
