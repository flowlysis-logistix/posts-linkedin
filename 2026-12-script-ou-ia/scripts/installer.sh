#!/bin/bash
# Sur la machine louée (RTX PRO 6000 x64 ou DGX Spark arm64) : moteur llama.cpp b13077 et notre version de Qwen4, en parallèle, puis serveur local (8080).
set -e; D=${1:-$HOME/deux-outils}; mkdir -p $D/ll; cd $D
B=https://github.com/ggml-org/llama.cpp/releases/download/b13077
case $(uname -m) in aarch64) A=cuda-13.5-arm64;; *) A=cuda-12.8-x64;; esac
F=Qwen4-35B-A3B-Abliterated-Q4_K_M.gguf
(for a in llama cudart-llama; do curl -sSfL $B/$a-b13077-bin-ubuntu-$A.tar.gz | tar xz -C ll; done; echo moteur prêt) &
[ -f $F.ok ] || { for i in $(seq 0 7); do s=$((i*4600000000)); e=$((s+4599999999)); curl -sSfL --retry 5 -r $s-$e -o p$i https://huggingface.co/satellitedown/Qwen4-35B-A3B-Abliterated-GGUF/resolve/main/$F & P="$P $!"; done; for p in $P; do wait $p; done; cat p0 p1 p2 p3 p4 p5 p6 p7 > $F; rm p?; echo "983435d73b20d91960bcc538cc9a29c5d91c2a1890c6700359adbd55efc325bf  $F" | sha256sum -c && touch $F.ok; }
wait; X=$(find ll -name llama-server -type f | head -1); export LD_LIBRARY_PATH=$(find $PWD/ll -name '*.so*' -printf '%h\n' | sort -u | paste -sd:)
(lscpu; free -g; nvidia-smi; $X --version) > machine.txt 2>&1 || true
nohup nvidia-smi --query-gpu=timestamp,power.draw,memory.used,utilization.gpu --format=csv -l 5 > energie.csv 2>/dev/null &
nohup $X -m $F --host 127.0.0.1 --port 8080 -ngl 99 -c 262144 -np 8 --jinja > serveur.log 2>&1 &
for i in $(seq 1 120); do curl -s http://127.0.0.1:8080/health | grep -q ok && echo PRET && exit 0; sleep 2; done; tail -20 serveur.log; exit 1
