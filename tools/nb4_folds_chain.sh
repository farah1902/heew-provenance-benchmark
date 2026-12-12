#!/bin/bash
# Reference copy of data/interim/nb4_folds/chain.sh (the copy the D51 run uses; git-ignored there).
# Placeholders: <repo> = this repository, <user profile>/<home> = the Windows user folder (Windows/POSIX form).
# D51/D57 chain: (1) seasonal naives, Ridge (D57) and LightGBM V0-V2: every unit's dev fold (reproduction check), then
# test folds 2018-2022, per fold in the order naive, ridge, lgbm; (2) LightGBM V3 development search; (3) LightGBM V3
# dev fold then test folds. Stops at the first failure. Time stamps: local time of this machine.
export PATH="/c/Python312:/c/Python312/Scripts:/usr/bin:$PATH"
export APPDATA='<user profile>\AppData\Roaming' LOCALAPPDATA='<user profile>\AppData\Local' USERPROFILE='<user profile>' HOME=<home>
cd "<repo>" || exit 1
L=data/interim/nb4_folds/run.log
echo "chain start $(date +%FT%T) (local; D57: Ridge added to step 1)" >> $L
/c/Python312/python -E -P -X utf8 -W ignore tools/nb4_fold_run.py --families naive,ridge,lgbm --versions V0,V1,V2 >> $L 2>&1 && \
echo "step 1 done $(date +%FT%T)" >> $L && \
/c/Python312/python -E -P -X utf8 -W ignore tools/nb4_dev_run.py --families lgbm --versions V3 >> data/interim/nb4_dev/run.log 2>&1 && \
echo "step 2 done $(date +%FT%T)" >> $L && \
/c/Python312/python -E -P -X utf8 -W ignore tools/nb4_fold_run.py --families lgbm --versions V3 >> $L 2>&1 && \
echo "step 3 done $(date +%FT%T)" >> $L
echo "chain end $(date +%FT%T) exit $?" >> $L
