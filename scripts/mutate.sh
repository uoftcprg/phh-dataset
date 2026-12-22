mkdir -p results/mutate

acpc=data/annual-computer-poker-competition/competitions

for pattern in \
	"$acpc/2014/logs/2pl_logs/**/*.phhs" \
	"$acpc/2014/logs/3pl_logs/**/*.phhs" \
	"$acpc/2017/logs/logs_2pn_2017/**/*.phhs" \
	'data/handhq/ABS-*/**/*.phhs' \
	'data/handhq/FTP-*/**/*.phhs' \
	'data/handhq/IPN-*/**/*.phhs' \
	'data/handhq/ONG-*/**/*.phhs' \
	'data/handhq/PS-*/**/*.phhs' \
	'data/handhq/PTY-*/**/*.phhs' \
	'data/pluribus/**/*.phh'
do
	scripts/mutate.py "$pattern"
done > results/mutate/mutate.tsv
