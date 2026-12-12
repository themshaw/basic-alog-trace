#!/bin/zsh -l
cd -- "${0:A:h}"
./scripts/docker.sh start --open
if [ $? -ne 0 ]; then printf '\n按回车关闭窗口…'; read; fi
