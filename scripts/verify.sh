mkdir -p results/verify

for directory in data/annual-computer-poker-competition/competitions/* data/handhq/* data/pluribus data/wsop; do
	scripts/verify.py "$directory/**/*.phh*"
done > results/verify/verify.tsv 2> results/verify/anomalies.tsv

scripts/verify.py 'data/*.phh' >> results/verify/verify.tsv 2>> results/verify/anomalies.tsv
