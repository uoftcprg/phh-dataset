mkdir -p results/style

six=()
two=()
limit=()
deep=()

for stake in 25 50 100 200 400 600 1000; do
	six+=(results/tally/6max-${stake}nl.tsv)
	two+=(results/tally/hu-${stake}nl.tsv)
	deep+=(results/tally/6max-${stake}nl-100bb.tsv results/tally/hu-${stake}nl-200bb.tsv)
done

six+=(results/tally/professionals.tsv results/tally/pluribus.tsv)

for year in 2009 2010 2011 2012 2013 2014 2016 2017; do
	two+=(results/tally/hunl-$year.tsv)
done

for year in 2009 2010 2011 2012 2013 2014; do
	limit+=(results/tally/hulhe-$year.tsv)
done

scripts/style.py ${six[@]} > results/style/six.tsv
scripts/style.py ${two[@]} > results/style/two.tsv
scripts/style.py ${limit[@]} > results/style/limit.tsv
scripts/style.py ${deep[@]} > results/style/deep.tsv
