mkdir -p results/tally

acpc=data/annual-computer-poker-competition/competitions

declare -A populations=(
	["hunl-2009"]="$acpc/2009/logs/nolimit2009logs/nolimitFINAL/*.phhs"
	["hunl-2010"]="$acpc/2010/logs/acpc_2010_2PNOLIMIT/**/*.phhs"
	["hunl-2011"]="$acpc/2011/logs/acpc_2011_2p_nolimit/**/*.phhs"
	["hunl-2012"]="$acpc/2012/logs/acpc_2012_2p_nolimit/**/*.phhs"
	["hunl-2013"]="$acpc/2013/logs/2pn_logs/**/*.phhs"
	["hunl-2014"]="$acpc/2014/logs/2pn_logs/**/*.phhs"
	["hunl-2016"]="$acpc/2016/logs/logs_2pn_2016_*/**/*.phhs"
	["hunl-2017"]="$acpc/2017/logs/logs_2pn_2017/**/*.phhs"
	["hulhe-2009"]="$acpc/2009/logs/limit2009logs/limitFINAL/*.phhs"
	["hulhe-2010"]="$acpc/2010/logs/acpc_2010_2PLIMIT/**/*.phhs"
	["hulhe-2011"]="$acpc/2011/logs/acpc_2011_2p_limit/**/*.phhs"
	["hulhe-2012"]="$acpc/2012/logs/acpc_2012_2p_limit/**/*.phhs"
	["hulhe-2013"]="$acpc/2013/logs/2pl_logs/**/*.phhs"
	["hulhe-2014"]="$acpc/2014/logs/2pl_logs/**/*.phhs"
)

for name in ${!populations[@]}; do
	scripts/tally.py "${populations[$name]}" > results/tally/$name.tsv
done

scripts/tally.py 'data/pluribus/**/*.phh' --only Pluribus > results/tally/pluribus.tsv
scripts/tally.py 'data/pluribus/**/*.phh' --but Pluribus > results/tally/professionals.tsv

for stake in 25 50 100 200 400 600 1000; do
	patterns=()

	for room in ABS FTP ONG PS PTY; do
		patterns+=("data/handhq/$room-*_${stake}NLH_OBFU/**/*.phhs")
	done

	scripts/tally.py "${patterns[@]}" --player-count 6 > results/tally/6max-${stake}nl.tsv
	scripts/tally.py "${patterns[@]}" --player-count 2 > results/tally/hu-${stake}nl.tsv
	scripts/tally.py "${patterns[@]}" --player-count 6 --depth 75 125 > results/tally/6max-${stake}nl-100bb.tsv
	scripts/tally.py "${patterns[@]}" --player-count 2 --depth 150 250 > results/tally/hu-${stake}nl-200bb.tsv
done
