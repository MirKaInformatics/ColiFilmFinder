#!/usr/bin/env python3
import re
import sys
from pathlib import Path
import pandas as pd

OUTPUT_DIR = "Output"
OUTPUT_NAME = "ColiFilmFinder_summary"

OPERONS = {
    "Cellulose": ["bcsA", "bcsB", "bcsC", "bcsE", "bcsF", "bcsG", "bcsR", "bcsQ", "bcsZ"],
    "Curli": ["csgA", "csgB", "csgC", "csgD", "csgE", "csgF", "csgG"],
    "B-1,6-N-acetyl-D-glucosamine (PGA)": ["pgaA", "pgaB", "pgaC", "pgaD"],
    "E. coli common pilus (ECP)": ["ecpA", "ecpB", "ecpC", "ecpD", "ecpE", "ecpR"],
    "Type 1 fimbria": ["fimA", "fimC", "fimD", "fimF", "fimG", "fimH", "fimI", "fimS"],
    "F1C fimbria": ["focA", "focC", "focD", "focF", "focG", "focH", "focI"],
    "Pyelonephritis-associated pilus (P fimbria)": ["papA", "papB", "papC", "papD", "papE", "papF", "papG", "papH", "papI", "papJ", "papK"],
    "Pyelonephritis-associated pilus (P fimbria) papGI variant": ["papA", "papB", "papC", "papD", "papE", "papF", "papH", "papI", "papJ", "papK", "papG_I"],
    "Pyelonephritis-associated pilus (P fimbria) papGII variant": ["papA", "papB", "papC", "papD", "papE", "papF", "papH", "papI", "papJ", "papK", "papG_II"],
    "Pyelonephritis-associated pilus (P fimbria) papGIII variant": ["papA", "papB", "papC", "papD", "papE", "papF", "papH", "papI", "papJ", "papK", "papG_III"],
    "S fimbria": ["sfaA", "sfaB", "sfaC", "sfaD", "sfaE", "sfaF", "sfaG", "sfaH", "sfaS"],
    "Afimbrial adhesin": ["afaA", "afaB", "afaC", "afaD", "afaE"],
    "CFA fimbria": ["cfaA", "cfaB", "cfaC", "cfaD", "cfaE"],
    "Type 3 fimbria": ["mrkA", "mrkB", "mrkC", "mrkD", "mrkF"],
    "Ycb fimbria": ["ycbQ", "ycbR", "ycbS", "ycbT"],
    "Peritrichous flagella": ["flhA", "flhB", "flhC", "flhD", "flhE", "flgA", "flgB", "flgC", "flgD", "flgE", "flgF", "flgG", "flgH", "flgI", "flgJ", "flgK", "flgL", "flgM", "flgN", "fliA", "fliC", "fliD", "fliE", "fliF", "fliG", "fliH", "fliI", "fliJ", "fliK", "fliL", "fliM", "fliN", "fliO", "fliP", "fliQ", "fliR", "fliS", "fliT"],
    "Purine (N-pathway)": ["purB", "purE", "purC/F", "purH", "purD", "purL", "purK", "purM", "purN"],
    "Purine (T-pathway)": ["purC/F", "purD", "purT", "purL", "purM", "purK", "purE", "purB", "purH", "purU"],
    "Cytolethal distending toxin": ["cdt-IIIA", "cdt-IIIB", "cdt-IIIC"],
    "Alpha-hemolysin": ["hlyA", "hlyB", "hlyC", "hlyD", "tolC"],
    "Citrate-dependent iron (III) transport system": ["fecA", "fecB", "fecC", "fecD", "fecE", "fecI", "fecR", "tonB", "exbB", "exbD"],
    "Ferrous iron and manganese transporter system": ["sitA", "sitB", "sitC", "sitD"],
    "Aerobactin": ["iucA", "iucB", "iucC", "iucD", "iutA", "fhuB", "fhuC", "fhuD"],
    "Aggregative adherence fimbriae type I (AAF/I)": ["aggA", "aggB", "aggC", "aggD"],
    "Aggregative adherence fimbriae type III (AAF/III)": ["agg3A", "agg3B", "agg3C", "agg3D"],
    "Yeh pilus adhesin": ["yehA", "yehB", "yehC", "yehD"],
    "Long polar fimbria": ["lpfA", "lpfB", "lpfC", "lpfD", "lpfE"],
    "Colanic acid": ["wcaA", "wcaB", "wcaC", "wcaD", "wcaE", "wcaF", "wcaG", "wcaH", "wcaI", "wcaJ", "wcaK", "wcaL", "wzxC", "gmd", "wza", "wzb", "wzc"],
}


CORE_GENOME = [
    "aer", "aspU",  "astA", "cheAL", "cheB", "cheR", "cheW", "cheY", "cheZ", "dam", "dsbA", "ehaB", "hdfR", "motA", "motB", "mscL", "msrQ", "dksA", "fis", "gadW", "leuO", "marR", "ompA", "ompF", "ompR", "rcdA", "rcsC", "yafK", "ybeB", "pdeF", "sgbE", "tomB", "vt2",
    "ycgZ", "ydeO", "ydeR", "yedQ",  "yfaL", "ygiV", "yigZ", "ykgJ", "ymdB", "dam", "maoP", "malX", "miaA", "rlmL", "truA", "zapE", "aat", "wcaM", "wzzB", "Purine (N-pathway)", "Purine (T-pathway)", "E. coli common pilus (ECP)", "Curli", "Colanic acid"
    ]


CELL = re.compile(r"\.|\d+(\.\d+)?(;\d+(\.\d+)?)*")


def stop(*lines):
    """Say why the run cannot continue, and exit without writing output."""
    sys.exit("STOPPED: " + "\n".join(lines))


def main(infile):
    with open(infile) as handle:
        header = [name for name in handle.readline().rstrip("\n").split("\t") if name]
    if not header:
        stop(f"{infile} is empty.")

    twice = sorted({name for name in header if header.count(name) > 1})
    if twice:
        stop(f"{infile} holds these columns more than once: " + ", ".join(twice))

    for needed in ("#FILE", "NUM_FOUND"):
        if needed not in header:
            stop(f"{infile} has no '{needed}' column, so it is not a table from "
                 "'abricate --summary'.")

    table = pd.read_csv(infile, sep="\t", dtype=str).set_index("#FILE")
    table = table.loc[:, ~table.columns.str.startswith("Unnamed")]  # empty column from a trailing tab

    twice = sorted(set(table.index[table.index.duplicated()]))
    if twice:
        stop(f"{infile} holds these samples more than once: " + ", ".join(twice))

    unexpected = [value for value in pd.unique(table.to_numpy().ravel())
                  if not (isinstance(value, str) and CELL.fullmatch(value))]
    if unexpected:
        found = table.isna() | table.isin(unexpected)
        cells = [f"  {sample} / {gene} = "
                 f"{'(blank)' if pd.isna(table.at[sample, gene]) else table.at[sample, gene]}"
                 for sample, row in found.iterrows() for gene in row.index[row]]
        stop(f"{len(cells)} cell(s) in {infile} are neither '.' nor coverage values. Abricate "
             "writes '.'",
             "for a gene it did not find, so the file was edited after abricate wrote it, or two",
             "summaries were joined by hand. The cells, as sample / gene = value:",
             *cells[:20])

    num_found = table.pop("NUM_FOUND")

    without_genes = sorted(name for name, members in OPERONS.items() if not members)
    if without_genes:
        stop("These operons list no genes, which would make them present in every sample: "
             + ", ".join(without_genes))

    if not CORE_GENOME:
        stop("CORE_GENOME lists nothing, which would make every sample a core genome.")

    clashing = sorted(set(OPERONS) & set(table.columns))
    if clashing:
        stop(f"These operon names are also gene names in {infile}, so the output would hold two",
             "columns of the same name: " + ", ".join(clashing))

    operon_genes = {gene for members in OPERONS.values() for gene in members}
    absent = sorted((operon_genes | set(CORE_GENOME)) - set(table.columns) - set(OPERONS))
    if absent:
        print(f"{len(absent)} gene(s) found in no sample, counted as absent. Check the spelling "
              "of any that should be there:\n  " + ", ".join(absent), file=sys.stderr)

    genes = (table != ".").astype(int)

    operons = pd.DataFrame(
        {name: genes.reindex(columns=members, fill_value=0).all(axis=1).astype(int)
         for name, members in OPERONS.items()},
        index=genes.index,
    )

    core = pd.concat([genes, operons], axis=1).reindex(columns=CORE_GENOME, fill_value=0)
    core = core.all(axis=1).astype(int).rename("Core genome")

    result = pd.concat([num_found, genes, operons, core], axis=1)
    result = result.drop(columns=sorted(operon_genes - set(CORE_GENOME)), errors="ignore")

    folder = Path(OUTPUT_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    tsv, csv = folder / f"{OUTPUT_NAME}.tsv", folder / f"{OUTPUT_NAME}.csv"
    result.to_csv(tsv, sep="\t")
    result.to_csv(csv)
    print(f"Wrote {tsv.resolve()}\nWrote {csv.resolve()}", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python abricate_operons.py summary.tsv\n"
                 f"Writes {OUTPUT_DIR}/{OUTPUT_NAME}.tsv and {OUTPUT_DIR}/{OUTPUT_NAME}.csv "
                 "into the folder you run this from.")
    main(sys.argv[1])
