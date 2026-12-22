mkdir -p results/compare

six=()
two=()
limit=()
deep_six=()
deep_two=()

for stake in 25 50 100 200 400 600 1000; do
	six+=(results/tally/6max-${stake}nl.tsv)
	two+=(results/tally/hu-${stake}nl.tsv)
	deep_six+=(results/tally/6max-${stake}nl-100bb.tsv)
	deep_two+=(results/tally/hu-${stake}nl-200bb.tsv)
done

six+=(results/tally/professionals.tsv results/tally/pluribus.tsv)
deep_six+=(results/tally/professionals.tsv results/tally/pluribus.tsv)

for year in 2009 2010 2011 2012 2013 2014 2016 2017; do
	two+=(results/tally/hunl-$year.tsv)
	deep_two+=(results/tally/hunl-$year.tsv)
done

for year in 2009 2010 2011 2012 2013 2014; do
	limit+=(results/tally/hulhe-$year.tsv)
done

for fold in 0 1 2 3 4; do
	scripts/compare.py --fold $fold ${six[@]} > results/compare/six-$fold.tsv
	scripts/compare.py --fold $fold ${two[@]} > results/compare/two-$fold.tsv
	scripts/compare.py --fold $fold ${limit[@]} > results/compare/limit-$fold.tsv
	scripts/compare.py --fold $fold ${deep_six[@]} > results/compare/deep-six-$fold.tsv
	scripts/compare.py --fold $fold ${deep_two[@]} > results/compare/deep-two-$fold.tsv
	scripts/compare.py --fold $fold --distance ${six[@]} > results/compare/distance-six-$fold.tsv
	scripts/compare.py --fold $fold --distance ${two[@]} > results/compare/distance-two-$fold.tsv

	for strength in 1 100; do
		scripts/compare.py --fold $fold --strength $strength ${six[@]} > results/compare/six-beta$strength-$fold.tsv
		scripts/compare.py --fold $fold --strength $strength ${two[@]} > results/compare/two-beta$strength-$fold.tsv
	done

	# Before the flop (street 0) and after it (streets 1 to 3)
	for streets in 0 123; do
		scripts/compare.py --fold $fold --streets $streets ${six[@]} > results/compare/six-streets$streets-$fold.tsv
		scripts/compare.py --fold $fold --streets $streets ${deep_six[@]} > results/compare/deep-six-streets$streets-$fold.tsv
		scripts/compare.py --fold $fold --streets $streets --distance ${six[@]} > results/compare/distance-six-streets$streets-$fold.tsv

		for strength in 1 100; do
			scripts/compare.py --fold $fold --streets $streets --strength $strength ${six[@]} > results/compare/six-streets$streets-beta$strength-$fold.tsv
		done
	done
done

bots=(hunl-2009 hunl-2010 hunl-2011 hunl-2012 hunl-2013 hunl-2014 hunl-2016 hunl-2017 hu-1000nl)

scripts/heatmap.py results/figures/six.pdf results/compare/six-?.tsv
scripts/heatmap.py results/figures/two.pdf results/compare/two-?.tsv --rows ${bots[@]} --columns ${bots[@]}
