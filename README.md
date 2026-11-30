ColiFilmFinder

ColiFilmFinder is a curated database of biofilm-associated genes in Escherichia coli, formatted for screening genome assemblies with ABRicate.
Presence of 28 defined genetic operons/clusters can be assembled in addition to a core-genome estimate based on our research: LINK

Requirements:
    • ColiFilmDatabase (https://github.com/MirKaInformatics/ColiFilmDatabase ) output from ABRicate 
    • Python 3 with pandas
      
1. Download:
Download the ColiFilmFinder.py script

2. Summarise hits from ColiFilmDatabase output into operons with ColiFilmFinder.py
ABRicate reports single genes. ColiFilmFinder.py turns the gene-level --summary table into a presence/absence table of complete biofilm-associated operons and gene clusters (curli, cellulose, type 1 fimbriae, P fimbriae and its papG variants, colanic acid, flagella and others), and flags whether each genome carries the full core set.

Run it:
The script takes exactly one input, the table from abricate --summary:

python ColiFilmFinder.py ColiFilmDatabase_summary.tsv

The results are written to a folder called Output/, created in the directory you run the command from:
Output/ColiFilmFinder_summary.tsv
Output/ColiFilmFinder_summary.csv
Both files contain the same table. The script prints the full paths of the files when it finishes.
How genes and operons are called
Level	Called present (1) when…
Gene	ABRicate reported any hit for it in that genome
Operon / gene cluster	all genes listed for it in OPERONS are present
Core genome	every gene and operon listed in CORE_GENOME is present
The script does not filter on identity or coverage. A gene counts as present if ABRicate reported a hit for it at all, so set your thresholds when you run ABRicate (--minid, --mincov).
The output table
One row per genome (#FILE), with these columns:
    • NUM_FOUND: number of ColiFilmDatabase genes ABRicate found in the genome, before they are grouped into operons 
    • Individual genes (0/1): genes that are not part of any operon, plus genes listed in CORE_GENOME. A gene only gets a column if ABRicate found it in at least one genome. 
    • Operons (0/1): one column per entry in OPERONS, named as it is written there (for example, Curli, Type 1 fimbria, Colanic acid) 
    • Core genome (0/1) 
Genes that only belong to operons are removed once the operon columns are built, so the table shows each system once rather than as dozens of separate gene columns.


Editing the operon definitions:
The operon and core-set definitions are the two lists at the top of ColiFilmFinder.py:
OPERONS = {
    "Curli": ["csgA", "csgB", "csgC", "csgD", "csgE", "csgF", "csgG"],
    ...
}

CORE_GENOME = ["aer", "aspU", ..., "Curli", "Colanic acid"]
    • Gene names must match the gene names in the ColiFilmFinder database exactly, including case. 
    • CORE_GENOME can hold genes and operon names. An operon name must be written exactly as it appears in OPERONS. 
      
Citation
If you use ColiFilmFinder, please cite:
To be updated 
Please also cite ABRicate:
Seemann T. ABRicate. GitHub: https://github.com/tseemann/abricate
