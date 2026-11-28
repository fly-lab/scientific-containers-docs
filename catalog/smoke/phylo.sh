#!/usr/bin/env bash
# phylo smoke test (core and hmmer variants): cluster, align, build a tree; HMMER when present.
set -eu
mkdir -p /tmp/smk && cd /tmp/smk
mmseqs version; mafft --version 2>&1 | head -1; iqtree2 --version 2>&1 | head -1
cat > seqs.fa <<'FA'
>a
MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQVKVKALPDAQFEVV
>b
MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQVKVKALPDAQFEVV
>c
MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQVKVKALPDAQFEVI
>d
GSSHHHHHHSSGLVPRGSHMASMTGGQQMGRGSEFELRRQACGRTRAPPPPPLRSGC
FA
mmseqs easy-cluster seqs.fa clu tmp --min-seq-id 0.9 -c 0.8 --threads 1 > mm.log 2>&1
[ "$(cut -f1 clu_cluster.tsv | sort -u | wc -l)" = 2 ]
mafft --quiet --thread 1 seqs.fa > aln.fa
[ "$(grep -c '^>' aln.fa)" = 4 ]
cat > dna.fa <<'FA'
>t1
ACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGT
>t2
ACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGA
>t3
ACGTACGTACGTACGAACGTACGTACGTACGAACGTACGTACGA
>t4
ACGAACGTACGTACGAACGTACGAACGTACGAACGTACGTACGA
FA
iqtree2 -s dna.fa -m JC -T 1 -seed 1 -pre iq --quiet > iq.out 2>&1
[ "$(grep -o 't[1-4]' iq.treefile | sort -u | wc -l)" = 4 ]
if command -v hmmsearch > /dev/null; then
  hmmbuild --amino --cpu 1 q.hmm aln.fa > /dev/null
  hmmsearch --cpu 1 --tblout hit.tbl q.hmm seqs.fa > /dev/null
  grep -q '^a ' hit.tbl
  echo "hmmer ok"
fi
echo SMOKE-OK
