;
,
:
)
(

0
9
8
7
6
5
4
3
2
1

;
,
:
)
(

0
9
8
7
6
5
4
3
2
1

Article

https://doi.org/10.1038/s41467-026-79558-7

Genome-wide  analysis  reveals  deaminase-
specific  genotoxicity  of  base  editors

Received: 8 June 2026

Accepted: 22 October 2026

Check for updates

Manuel Rhiel]]]1,2, Masako M. Kaufmann1,2,10, Kerstin Geiger1,2,3,10,
Rosemary H. C. Wilson]]]4,5, Julia Klermund1,2, Melissa Whitehead1,2,3,
Jose Francisco Villena Ossa1,2, Viviane Dettmer-Monaco1,2, Patrick van Eijk]]]4,5,
Kierney O’Dare4,5, Julia Wittwer1,2, Ala Dibas1,2,9, Carla Fuster-Garcia]]]1,2,
Geoffroy Andrieux]]]6,7, Claudio Mussolino]]]1,2,7, Melanie Boerries]]]6,7,8,
Simon H. Reed]]]4,5, Tatjana I. Cornu]]]1,2,7 & Toni Cathomen]]]1,2,7,8

Adenine  base  editors  (ABEs)  and  cytosine  base  editors  (CBEs)  are  transfor-
mative  genome  editing  tools  under  clinical  evaluation,  yet  their  potential  to
induce  off-target  mutagenesis  and  chromosomal  rearrangements remains
incompletely  understood.  Here,  we systematically  profile  widely used  base
editors  across clinically  relevant  human  cell  types  using  CAST-seq,  INDUCE-
seq  and  the  base  editor-adapted  INDUCE-seq  BE  method. We  show  that  base
editors  can  induce  DNA  double-strand  breaks  at  genomic  sites  with  sub-
stantial  sequence  divergence  from  the  intended  target,  resulting  in  deami-
nase-  and  cell  type-dependent  off-target  editing  and  chromosomal
translocations. These events are poorly predicted by current in silico tools or
by Cas9 nuclease activity using the same guide RNAs. Whereas ABEs primarily
induce  widespread  off-target  base  substitutions,  a  hyperactive  CBE  induces
extensive  off-target  editing  and  chromosomal  translocations  at  sites  con-
taining  up  to  seven  mismatches.  CBEs  with  attenuated  deaminase  domains
markedly  reduce  these  genotoxic  effects  while  preserving  on-target  editing.
Mechanistically,  our  data  support  a  model  in  which  cytosine  deamination,
incomplete suppression of base excision repair and nickase activity converge
to  generate  double-strand  breaks  that  can  drive  sequence  level  mutagenesis
as well as chromosomal rearrangements. Our findings reveal underestimated
genotoxic risks of hyperactive base editors and provide actionable insights for
safer  therapeutic  applications.

Point mutations account for a large fraction of disease-causing genetic
variation1,2. Consequently, a major goal in the field of genome editing
is  to  precisely  convert  a  pathogenic  mutation  into  the  correct
sequence  without  introducing  a  DNA  double-strand  break  (DSB)  or
requiring  a  DNA  repair  template.  The  development  of  cytosine  base
editors (CBEs), which combine a CRISPR-Cas9 nickase with a cytidine
deaminase to enable C-to-T conversion, was an important step toward
this  goal3,4.  CBEs  can,  in  principle,  install  approximately  one-seventh

of  the  nucleotide  changes  required  to  correct  disease-causing  point
mutations1,2.  Conversely,  the  conversion  of  an  A  to  a  G  has  the  theo-
retical  potential  to  revert  nearly  half  of  pathogenic  substitutions1,2.
Adenine  base  editors  (ABEs),  which  enable  this  transition  through
adenine  deamination,  were  reported  one  year  after  the  first  CBEs5.
Since  then,  both  platforms  have  been  extensively  engineered  to
increase their efficiency and applicability6–13. Less than a decade after
their  first  description,  base  editors  have  entered  clinical  evaluation.

A full list of affiliations appears at the end of the paper.

e-mail: toni.cathomen@uniklinik-freiburg.de

Nature Communications |        (2026) 17:12239

1

Article

https://doi.org/10.1038/s41467-026-79558-7

These  include  in  vivo  approaches  for  the  treatment  of  familial
hypercholesterolemia  (NCT05398029,  NCT0645801014),  glycogen
storage  disease  type  Ia  (NCT06735755)  and  alpha-1  antitrypsin  defi-
ciency  (NCT06389877),  as  well  as  ex  vivo  applications,  such  as  the
treatment  of  hemoglobinopathies  (NCT0545688015,  NCT0602487616,
NCT06065189)  or  hematological  malignancies
(NCT05885464,
NCT05942599). In addition, multiplexed base editing was successfully
used to engineer CD7-targeting CAR T cells (NCT05397184), achieving
complete  remission  in  a  pediatric  patient  with  relapsed  T-cell  acute
lymphoblastic  leukemia17.

The  clinical  translation  of  base  editing  depends  not  only  on
clinical  efficacy,  but  also  on  product  safety,  including  genotoxicity.
For  CRISPR-Cas  nucleases,  it  is  well  established  that  DSBs  in  human
cells  can  cause  gross  chromosomal  aberrations,  such  as  large  dele-
tions  and  inversions,  chromosomal  translocations,  chromosomal
truncations  and  chromothripsis18–22.  Recent  studies  have  shown  that
base  editors  can  also  induce  structural  variants,  including  chromo-
somal  translocations,  inversions,  and  large  deletions23–26.  Unlike  a
CRISPR-Cas nuclease, a CRISPR-Cas base editor consists of two active
enzymatic  domains:  a  Cas9  nickase  domain  and  a  deamination
domain3–5,  which  act  independently  of  each  other.  Accordingly,  off-
target  (OT)  effects  of  base  editors  may  arise  through  both  gRNA-
dependent and gRNA-independent mechanisms. Current approaches
to  nominate  gRNA-dependent  base  editor  off-target  sites  include  in
silico  prediction  and  in  vitro  assays,  such  as  Digenome-seq  and
CHANGE-seq-BE10,27–30,  as  well  as  cell-based  methods  such  as  Detect-
seq31 and  Tracking-seq32.  By  contrast,  R-loop  assays,  whole-genome
sequencing  and  RNA-seq33–35 are  used  to  assess  guide-independent
DNA  or  RNA  editing.  However,  sensitive  cell-based  approaches  that
comprehensively  capture  genome-wide  structural  rearrangements
induced  by  base editors  remain  limited.

Thus, the genome-wide genotoxicity of widely used base editors,
and  the  parameters  that  determine  OT  editing  and  chromosomal
rearrangements  at  on-  and  off-target  sites,  remain  incompletely
understood. To address this gap, we systematically applied sensitive,
genome-wide  high-throughput  methods  to  identify  DSBs,  off-target
mutagenesis  and  chromosomal  rearrangements  induced  by  diverse
base  editors  targeting  four  well-characterized  model  target  sites:
CCR5, COL7A1, EMX1 and FANCF. We find that ABEs induce widespread
off-target  base  substitutions,  including  at  sites  not  modified  by  the
corresponding  CRISPR-Cas9  nuclease.  By  contrast,  the  hyperactive
CBE  evoCDA1-BE4max9 induces  the  most  pronounced  DNA  damage
response together with extensive off-target editing and chromosomal
translocations, including at sites containing up to seven mismatches.
These  effects  are  mitigated  by  improved  CBEs  with  attenuated  dea-
minase  domains,  including  AncBE4max  and  TadA-derived  CBEs13,28,29.
Finally,  we  show  that  base  editor-induced  genotoxicity  is  both  dea-
minase- and cell type-dependent and can be linked to DSB formation.
Together,  our  data  provide  mechanistic  insights  into  base  editor-
induced genotoxicity, identify mitigation strategies and demonstrate
that  CRISPR-Cas9  nuclease  activity  cannot  be  used  as  a  surrogate  to
predict  the  off-target  activity  of  base  editors.

Results
Base  editors  efficiently  modify  model  loci  of  genome  editing
To evaluate the genotoxic profiles of diverse base editing variants, we
selected four well-characterized target sites in the FANCF, EMX1, CCR5
and  COL7A1  genes  (Fig.  1a).  Target  sites  were  chosen  according  to
three  criteria:  i)  the  presence  of  both  adenines  and  cytosines  within
the  putative  editing  window,  spanning  positions  1–11  of  the  proto-
spacer;  ii)  robust  editing  in  primary  human  cells;  and  iii)  prior  char-
acterization in off-target studies21,36–38. The FANCF-targeting gRNA was
predicted  to  be  highly  specific,  with  a  high  cutting  frequency  deter-
mination  (CFD)  specificity  score  of  7921,37,39,40.  By  contrast,  the  EMX1-,
CCR5- and COL7A1-targeting gRNAs, with CFD specificity scores of 72,

66 and 65, respectively, have previously been associated with multiple
off-target  events21,37,39,40.  To  ensure  comparable  experimental  condi-
tions  across  nuclease,  nickase  (Cas9-D10A)  and  base  editor  samples,
all editing tools were delivered as in vitro-transcribed mRNA together
with  synthetic  gRNAs.

Primary  human  T  cells  were  selected  as  the  initial  model  system
because  of  their  clinical  relevance  for  nuclease-  and  base  editor-
engineered  cell  therapies17,41.  Following  72 h  of  activation,  cells  were
nucleofected and bulk cell populations were collected after 6–7 days.
Targeted short-read amplicon sequencing confirmed efficient editing
at  all  four  loci  (Fig.  1b).  Cas9  nuclease  induced  high  editing  fre-
quencies at the FANCF, EMX1 and CCR5 target sites, with an average of
69–78%  of  alleles  carrying  insertions  or  deletions  (indels),  whereas
activity was lower at COL7A1, reaching 56%. As previously reported42,43,
transfer  of  Cas9-D10A  nickase  (nCas9)  did  not  result  in  substantial
indel formation, with a maximum of 0.19% indels at the FANCF target
site.  By  contrast,  ABE8e,  ABE8.20,  evoCDA1-BE4max  (eCBE4),
AncBE4max  (AncBE4),  TadCBEd  (tCBEd)  and  CBE-T1.52  (CBEt1)  all
induced detectable indels. Mean indel  frequencies ranged  from 1–6%
for ABEs and from 0–9% for AncBE4, tCBEd and CBEt1, and reached up
to  22%  at  the  FANCF  target  site  in  eCBE4-edited  samples  (Fig.  1b).

Deamination  was  the  predominant  editing  outcome  for  all  base
editors.  ABEs
induced  average  A-to-G  editing  of  68–80%  of
target alleles, except for ABE8.20 at EMX1, where editing reached 23%
(Fig.  1b).  For  both  ABEs,  base  conversion  was  largely  confined  to  the
expected  editing  window  (Supplementary  Fig.  1).  In  contrast,  eCBE4
induced mean C-to-T editing frequencies of 28–61% and displayed an
unusually broad activity window, with C-to-T conversions of up to 17%
detected  5 bp  upstream  of  the  protospacer  (Supplementary  Fig.  1).
AncBE4  showed  a  narrower  editing  window  than  eCBE4,  with  mean
editing  frequencies  of  2–48%,  and  showed  little  or  no  editing  of
cytosines  at  positions  8  and  11  of  the  EMX1  and  CCR5  target  sites,
respectively  (Supplementary  Fig.  1b,  c).  At  FANCF  and  EMX1,  tCBEd
and CBEt1 achieved overall editing efficiencies of 53–68%, comparable
to the 57–61% observed with eCBE4 (Fig. 1b and Supplementary Fig. 1a,
b). Consistent with their narrower editing windows, CBEt1 showed no
detectable  C-to-T  conversion  at  the  cytosine  in  position  11  in  CCR5,
whereas  tCBEd  edited  this  position  in  7.4%  of  alleles  (Supplementary
Fig.  1c).  In  addition,  up  to  11%  of  FANCF  and  EMX1  target  alleles  con-
tained  A-to-G  conversions  in  tCBEd-  or  CBEt1-edited  T  cells  (Supple-
mentary  Fig.  1a,  b),  confirming  that  these  TadA-derived  CBEs  retain
residual  adenine  deamination  activity28,29.

Although this initial dataset confirmed efficient on-target activity
across  all  four  target  sites,  indel  patterns  differed  markedly  between
editor  platforms.  In  Cas9-edited  cells,  the  predominant  indels  at  all
four  loci  were  +1 bp  insertions  or  -1/-2  bp  deletions  (Supplementary
Fig. 2). By contrast, deletions in eCBE4-treated samples were generally
larger  and  typically  extended  from  the  nicking  site  toward  the  PAM-
distal  end  of  the  protospacer  (Supplementary  Fig.  2).  Accordingly,
46%  of  indel-containing  reads  in  eCBE4-edited  samples  carried  dele-
tions  larger  than  15 bp,  compared  with  17%  in  Cas9-edited  samples
(Fig.  1c).  Other  base  editors  showed  intermediate  levels  of  extended
deletions, ranging from 23% for ABE8.20 to 34% for AncBE4. To assess
larger  on-target  aberrations,  we  performed  CAST-seq,  a  sensitive
method for detecting chromosomal rearrangements at the target site
as  well  as  translocations  between  on-  and  off-target  sites21,44.  Cas9-
edited  samples  showed  the  highest  levels  of  large  deletions  and
inversions, as determined by CAST-seq read coverage 200 bp to 10 kb
from the cut site (Fig. 1d and Supplementary Fig. 3). On average, 45%
of  CAST-seq  reads  in  Cas9-treated  samples  represented  deletions  or
inversions  more  extensive  than  200 bp,  compared  with  0.5%  after
nCas9  delivery.  T  cells  edited  with  ABE8.20,  AncBE4,  tCBEd  or
CBEt1  showed  lower  but  detectable  levels  of  gross  chromosomal
aberrations, with mean frequencies of 1.2–2.3% of CAST-seq reads. The
hyperactive variants ABE8e and eCBE4 showed higher levels, with 5.1%

Nature Communications |        (2026) 17:12239

2

Article

https://doi.org/10.1038/s41467-026-79558-7

Fig. 1 | Activity of gene editing tools at four target sites. a Target site sequences.
Shown  are  protospacer  in  bold/underlined, PAM  in  italics,  and  editable  A  and  C
nucleotides  in red  and  blue, respectively,  in  the  predicted  editing  window. Pre-
dicted CFD specificity scores are indicated. b On-target activity. Targeted amplicon
sequencing was performed to determine the percentage of indels (dark blue) and
base  editing  (light  blue).  Graph  is  based  on  multiple  biological  replicates  done  in
T  cells.  Data  are  presented  as  mean  values ± SD  (n = 3–7).  c  Fraction  of  extended
deletions  in  indel-containing  events.  Shown  is  the  percentage  of  deletions  larger
than 15 bp out of all indel-containing reads within the 2 × 150 bp sequencing reads.

Graph is based on biologically independent experiments performed in T cells. Data
are  presented  as  mean  values ± SD  (n = 3-4).  d  Fraction  of  large  on-target  aberra-
tions. Indicated is the percentage of CAST-seq reads representing large (0.2–10 kb)
deletions and inversions. Graph is based on biologically independent experiments
performed  in  T  cells.  Data  are  presented as  mean  values  +/-SD  (n = 3-4).  UT,
untreated.  Statistics:  ns=not  significant,  **=p < 0.01, ***=p < 0.001,  two-sided
unpaired t-test. Source data including exact n per sample are provided as a Source
Data file.

and  7.2%  of  reads  corresponding  to  such  events,  respectively,
although  these  levels  remained  substantially  below  those  observed
with  Cas9  nuclease.

Together,  these  data  demonstrate  the  ability  of  Cas9  nuclease,
ABEs and CBEs to efficiently modify four well-characterized model loci
in  primary  human  T  cells.  The  Cas9-D10A  nickase  scaffold  alone
exhibited  minimal  genotoxic  activity.  In  contrast,  all  base  editors
induced  detectable  indels  and  on-target  chromosomal  rearrange-
ments,  with  the  hyperactive  eCBE4  showing  the  most  pronounced
effects among the base editors tested. Notably, eCBE4 was not merely
more active but also produced qualitatively different repair outcomes
and  off-target  behavior.  These  findings  indicate  that  base  editor-
induced  on-target  editing  can  be  accompanied  by  imprecise  DNA
repair  outcomes  consistent  with  DSB formation.

Base  editors  induce  chromosomal  translocations
We  next  used  CAST-seq to  identify  genome-wide  OT-mediated  trans-
locations  (OMTs),  defined  here  as  chromosomal  translocations
between  the  intended  target  locus  and  an  OT  locus.  Such  events
require  concomitant  DNA  breakage  at  both  loci.  Mapping  of  the
translocation breakpoint at the partner locus allows nomination of the
associated  putative  OT  site.  Local  sequence  modification  at  these
nominated  sites,  which  we  refer  to  as  OT  activity,  was  subsequently
assessed  by  targeted  sequencing.

The  CRISPR-Cas9  nuclease  targeting  the  FANCF  site  has  pre-
viously  been  reported  to  be  highly  specific,  with  minimal,  if  any,  OT
activity21,36,37.  As  expected,  no  OMTs  were  detected  in  nCas9-edited

samples  (Fig.  2a).  In  Cas9-edited  T  cells,  we  identified  a  single  OMT,
nominating  a  putative  OT  site  on  chromosome  9  (OT1).  No  chromo-
somal  rearrangements  were  identified  in  T  cells  edited  with  either
ABE,  or  with  the  CBEs  AncBE4,  tCBEd  or  CBEt1.  By  contrast,  three
OMTs (but not OT1) were detected in eCBE4-edited T cells (Fig. 2a and
Supplementary  Data  1).

Consistent  with  the  FANCF  analysis,  CAST-seq  did  not  detect
OMTs  in  nCas9-treated  samples  targeting  the  EMX1, CCR5  or  COL7A1
loci  (Fig.  2b–d).  Cas9  nuclease  induced  a  higher  number  of  OMTs  at
these  target  sites,  with  five  translocations  detected  after  EMX1  tar-
geting  and  24  and  12  chromosomal  rearrangements  detected  after
CCR5  and COL7A1  targeting, respectively. In contrast, only two  OMTs
were identified across the three ABE8e-edited samples. The number of
chromosomal  rearrangements  increased  markedly  in  eCBE4-edited
T cells, reaching up to 63 OMTs after CCR5 targeting. No chromosomal
rearrangements  were  identified  in  cells  edited  with  ABE8.20  or  with
any  of  the  three  additional  CBEs  (AncBE4,  tCBEd  or  CBEt1)  at  EMX1,
CCR5  or  COL7A1  (Fig.  2b–d and  Supplementary  Data  2–4).  Of  note,
although eCBE4 produced the highest overall number of translocation
sites,  CAST-seq  hit  counts,  used  as  a  proxy  for  translocation
frequency21,  showed  a  trend  toward  a  higher  overall  translocation
burden  in  Cas9-edited  compared  with  eCBE4-edited  cells  (Fig.  2e).
These  observations  suggest  that  Cas9  nuclease  may  generate  fewer
but more frequent dominant OMTs, whereas hyperactive eCBE4 may
induce  a  broader  and  more  dispersed  translocation  landscape.

In  summary,  these  results  show  that  CAST-seq  can  nominate
OMT-associated  OT  sites  in  base-edited  T  cells.  Among  the  six  base

Nature Communications |        (2026) 17:12239

3

Article

https://doi.org/10.1038/s41467-026-79558-7

Fig.  2  |  Chromosomal  aberrations  in  base-edited  T  cells.  a–d  Chromosomal
rearrangements in T cells edited at the FANCF (a), EMX1 (b), CCR5 (c), and COL7A1
(d) target  sites.  Circos  plots  show  on-target  aberrations  (green)  and  OMT  events
(red),  identified  in  samples  edited  with  nCas9,  Cas9, ABE8e,  ABE8.20,  eCBE4,
AncBE4, tCBEd, and CBEt1. Note that some additional intrachromosomal OMTs are
not  resolved  at  this  scale  and  are  listed  in  Supplementary Data  2.  e  Translocation
frequencies. Number  of  CAST-seq hits  identified  for  all  OMTs  in  a  single

experiment induced by editing of the CCR5 and COL7A1 target sites using Cas9 and
eCBE4. Number of detected OMTs in COL7A1-targeted editing  were 12 (Cas9) and
32  (eCBE4),  for  CCR5  targeting  24  (Cas9)  and  63  (eCBE4).  Data  are  presented  as
mean values +/-SD. OMT, OT-mediated translocation. Statistics: ns not significant,
two-sided  unpaired  t-test. Source  data  including exact  n per  sample  are  provided
as  a  Source Data file.

editors  tested,  only  eCBE4  induced  extensive  chromosomal  rearran-
gements. Importantly, when using the highly specific FANCF-targeting
gRNA,  eCBE4  induced  three  chromosomal  translocations  at  sites  not
nominated  by  the  corresponding  Cas9  nuclease.  Across  all  four  loci,
we  observed  a  trend  toward  more  eCBE4-associated  translocation
sites at target sites with lower gRNA specificity, with an approximately
3-fold  higher  number  of  chromosomal  translocation  sites  in  eCBE4-
edited  compared  with  Cas9-edited  T  cells.

eCBE4  and  ABEs  elicit  widespread  off-target  editing
To confirm OT sites nominated by CAST-seq, we designed rhAmpSeq
panels to quantify indels and base substitutions at putative OT sites in
FANCF-, EMX1- and CCR5-edited T cells. The panels included CAST-seq-
nominated  OT  sites  with  high  target-site  similarity,  additional  sites
with  preserved  seed-region  complementarity,  and  sites  with  high
CAST-seq  hit  counts  despite  lower  sequence  similarity.  Details  of  the
inclusion  criteria  are  provided  in  the  Methods  and  Supplementary
Data  1–4.

For  FANCF,  the  three  putative  OT  sites  associated  with  eCBE4
editing,  OT2–4,  each  harbored  five  mismatches  relative  to  the  target
site,  whereas  the  Cas9-associated  OT1  contained  three  mismatches
and  a  two-base-pair  insertion  (Fig.  2a and  Supplementary  Fig.  4a).
Multiplexed  rhAmpSeq  did  not  detect  indels  at  OT1  in  any  of  the
samples  tested,  possibly  reflecting  the  lower  sensitivity  of  targeted
amplicon  sequencing  compared  with  CAST-seq  for  detecting  rare
translocation  events.  In  contrast,  eCBE4-edited  T  cells  showed
extensive  C-to-T  editing  at  OT2,  OT3,  and  OT4,  with  editing  fre-
quencies  reaching  up  to  44%  of  alleles  (Supplementary  Fig.  4b).
Detectable  indel  formation  was  also  observed  at  these  three  sites,
reaching up to 4% (Supplementary Fig. 4b and Supplementary Data 5).
Notably, these OT sites were not edited by any other base editor or by
Cas9  nuclease  (Supplementary  Fig.  4b).

In  line  with  the  absence  of  CAST-seq-identified  translocation
events, no OT activity was detected in nCas9-edited T cells after EMX1
or  CCR5  targeting  (Fig.  3a,  b).  In  EMX1-targeted  Cas9  samples,  five
OMTs  were  detected.  Two  nominated  OT  sites  with  two  mismatches
showed  indel  formation,  with  32%  of  reads  modified  at  HCN1  on
chromosome  5  and  2.1%  at  MFAP1  on  chromosome  15  (Fig.  3a and
Supplementary Data 2, 5). The remaining three sites, which had lower
CAST-seq alignment scores of 10.5–12.5, did not show indel formation
above  background,  suggesting  either  false-positive  CAST-seq  nomi-
nation or lower sensitivity of rhAmpSeq compared with CAST-seq45. In
EMX1-edited ABE8e samples, 55% and 19% of HCN1 and MFAP1 alleles,
respectively,  harbored  A-to-G  substitutions,  accompanied  by  indel
formation  in  the  range  of  1%.  ABE8.20  showed  lower  OT  activity  at
these  sites,  with  16%  and  0.6%  base  substitutions  at  OT1  and  OT2,
respectively. A-to-G substitution levels above 1% were detected at two
additional OT sites upon ABE8e, but not ABE8.20, editing. These sites
had  been  nominated  in  Cas9-  and  eCBE4-treated  samples,  indicating
that  ABE-associated  OT  activity  does  not  necessarily  lead  to  translo-
cations.  AncBE4  and  tCBEd  showed  only  minor  OT  base  editing
activity  at  OT1,  below  2%,  whereas  no  OT  activity  was  detected  for
CBEt1.  The  highest  OT  activity  in  EMX1-edited  T  cells,  both  in  the
number of affected sites and in editing frequency, was observed after
eCBE4 editing, with mutated OT allele frequencies ranging from 0.8%
to 41%  (Fig.  3a and  Supplementary  Data  5). The overlap  of  confirmed
OT sites among the different editors is summarized in Supplementary
Fig.  5a.  CRISPECTOR  analysis46 of  the  rhAmpSeq  data  further  indi-
cated  that  translocations  can  also  occur  between  two  OT  sites  (Sup-
plementary  Data  6).

A  similar  pattern  was  observed  in  CCR5-edited  T  cells.  Cas9
nuclease  induced  indel  formation  above  0.2%  at  20  OT  sites  (Fig.  3b,
Supplementary  Data  5).  In  ABE8e-edited  samples,  OT  activity  was
confirmed at 33 sites, with OT base substitutions ranging from 0.5% to

Nature Communications |        (2026) 17:12239

4

FCNAFOT1OT2OT3aCas9ABE8eeCBE4EMX1CCR5bcAncBE4ABE8.20ONOMTnCas9tCBEdCBEt1OT4dCas9eCBE4COL7A1CCR5eCAST-Seq hits1A7LOC0204060801002004006008001000nsnsCas9eCBE4Article

https://doi.org/10.1038/s41467-026-79558-7

Fig.  3  |  Off-target  activity  of  ABEs  and  CBEs.  a,b Qualitative  and  quantitative
comparison  of  genome-wide  OT  activity.  Multi-Circos  plots  indicate  OT  muta-
genesis  (indels  &  base  substitutions)  associated  with  editing  of  EMX1  (a) or CCR5
(b). All  sites  were probed  in  nCas9-,  Cas9-,  ABE8e-,  ABE8.20-,  eCBE4-,  AncBE4-,
tCBEd-,  and  CBEt1-edited T  cells.  Red  triangles  indicate  respective  positions  of
target  loci.  c  Representative  sequences  of  eCBE4  OT  sites.  Presented  are  three
examples  of  confirmed  OT  sites:  protospacer  in  bold/underlined, PAM  in  italics,
mismatches  to CCR5-targeting gRNA  in  red.  d,e Consensus  OT  sequence  in  CCR5-
edited T cells. Sequence logos disclose conservation levels of nucleotides based on
all OT sites found in Cas9- (d) and eCBE4-edited (e) samples. The graph is based on
sequences  identified  at  21  (Cas9)  and  65  (eCBE4)  sites  in  a  single  experiment

performed  in  T  cells.  Error  bars  indicate  the  estimated  uncertainty  in  the
information-content  estimate  resulting  from  the  finite  number of  sequences.
f  Base  distribution  in  OT  sites  in  CCR5-edited T  cells.  Displayed  is  the  fraction  of
each base in positions 1-7 of OT sites of Cas9, eCBE4, or eCBE4#  (i.e., not found in
Cas9). g DNA damage response. Indicated is relative p21 expression as determined
by RT-ddPCR. Graph is based on biologically independent experiments performed
in T cells. Data are presented as mean values ± SD (n = 3-4). mock, electroporation
only. Statistics:  ns=not significant,  *=p < 0.05,  **=p < 0.01, ***=p < 0.001,  one-sided
unpaired-test. Source data including exact n per sample are provided as a Source
Data file.

68% of alleles. By comparison, ABE8.20 induced OT editing at 14 sites,
with  editing  frequency  between  0.5%  and  12%.  AncBE4,  tCBEd  and
CBEt1 induced minimal to no OT activity, which is difficult to interpret
in  the  absence  of  high  on-target  editing.  Again,  eCBE4  induced  the
highest  number  of OT  sites and  the  highest  OT  activity,  with  64 sites
showing  indels  and/or  base  substitutions  (Supplementary  Fig.  5b).
With  the  exception  of  OT4,  which  was  edited  only  by  Cas9,  OT10,
which was detected with Cas9 and ABE8e, and OT55/OT63, which were
detected  with  ABE8.20,  all  previously  confirmed  OT  sites  were  also
edited by eCBE4 (Supplementary Fig. 5b, Supplementary Data 5). At 18
OT  sites,  editing  activity  exceeded  that  observed  at  the  CCR5  target
site,  reaching  up  to  100%  at  OT80  (Supplementary  Fig.  6a–c,  Sup-
plementary  Data  5).

The  mismatch  tolerance  of  eCBE4  appeared  to  exceed  that  of
Cas9 nuclease and all other base editors tested. Whereas none of the
OT  sites  detected  in  CCR5-targeted  Cas9  samples  had  CAST-seq
alignment  scores  below  10,  corresponding  to  more  than  five  mis-
matches,  16  of  the  64  OT  sites  in  eCBE4-edited  samples  contained
more than five mismatches (Fig. 3c, Supplementary Data 3, 5). Despite
harboring  six  to  seven  mismatches,  several  of  these  sites  showed
substantial  OT  mutagenesis  within  a  wide  editing  window  (Supple-
mentary  Fig.  6a–c).  Sequence  analysis  revealed  that  seed-region
conservation  was  comparable  between  Cas9  and  eCBE4  OT  sites,
whereas  sequence  conservation  at  PAM-distal  positions  1–7  was
reduced  among  eCBE4  OT  sites  (Fig.  3d,  e).  This  suggests  that  PAM-
distal  mismatches  are  better  tolerated  by  eCBE4  than  by  Cas9  nucle-
ase.  Moreover,  cytosine  mismatches  were  enriched  at  these  PAM-
distal  positions:  63%  of  mismatches  at  positions  1–7  in  the  64  eCBE4

OT  sites  were  cytosines,  compared  with  41%  in  the  20  Cas9  OT  sites.
This  trend was even  more pronounced among  the  43  OT  sites edited
by eCBE4 but not by Cas9, where 69% of PAM-distal mismatches were
cytosines  (Fig.  3f).  Despite  the  high  number  of  validated  OT  sites,
CRISPECTOR  confirmed  only  three  translocations  in  Cas9-edited  and
two  translocations  in  eCBE4-edited  T  cells  (Supplementary  Data  6),
consistent  with  the
limited  sensitivity  of  targeted  amplicon
sequencing-based approaches for detecting rare translocation events.
In  line  with  the  extent  of  OT  activity  and  chromosomal  rearran-
gements,  the  strongest  DNA  damage  response,  measured  by  p21
transcript  expression, was  observed  in eCBE4-edited  T cells  (Fig. 3g).
The  highest  p21  induction,  reaching  approximately  5-fold  over  base-
line, was detected in COL7A1- and CCR5-edited eCBE4 samples, which
also showed the highest number of translocation sites and OT editing
events  (Fig.  2,  3).

We  next  used  the  CCR5  CAST-seq  dataset  to  compare  the  geno-
mic  extent  of  chromosomal  aberrations  at  OT  sites  after  Cas9  nucle-
ase  or  eCBE4  editing.  Broad  CAST-seq  read  coverage  around  an  OT
site  may  indicate  extensive  end  resection  before  translocation  for-
mation.  The  average  covered  region  was  369 bp  in  Cas9-edited  sam-
ples  and  283 bp  in  eCBE4-edited  samples,  with  no  significant
difference  between  the  two  conditions  (Supplementary  Fig.  6d).  We
further  assessed  whether  confirmed  OT  sites  were  associated  with
transcriptional  activity  or  chromatin  accessibility  by  integrating
publicly  available  RNA-seq  and  ATAC-seq  datasets  from  activated
T  cells.  Of  the  82  confirmed  OT  sites  identified  after  FANCF,  EMX1  or
CCR5 targeting, 59 were located in expressed genes and/or accessible
that
chromatin  regions

(Supplementary  Data  7),  suggesting

Nature Communications |        (2026) 17:12239

5

0246nsnsnsabcCCR5ON (chr3)OT66(chr17)OT70 (chr16)OT80 (chr2)grelativep21expressionfractionpos.1-712345678910111213141516171819201234567891011121314151617181920Cas9eCBE4defCCR5EMX1=editingFANCFEMX1CCR5COL7A1020406080ONdeletions>15bp[%]nsnsFANCFEMX1CCR5COL7A1FANCFEMX1CCR5COL7A1CTAG0.00.51.0fractionpos.1-7PAMPAMnCas9Cas9ABE8eABE8.20AncBE4tCBEdeCBE4CBEt1Article

https://doi.org/10.1038/s41467-026-79558-7

transcriptional activity and chromatin accessibility may contribute to
OT  editing  and  chromosomal  rearrangements.

In  brief,  these  data  confirm  sequence  modifications  at  the
majority  of  CAST-seq-nominated  OT  sites  and  identify  eCBE4  as  the
editor with the most extensive OT editing and DNA damage response.
Approximately  one  quarter  of  eCBE4  OT  sites  contained  more  than
five  mismatches,  with  cytosine  mismatches  enriched  at  PAM-distal
positions.  Although  ABEs  induced  few  chromosomal  translocations,
ABE8e  caused  widespread  OT  base  editing,  including  at  sites  not
edited  by  CRISPR-Cas9  nuclease.  Finally,  confirmed  OT  sites  were
enriched  in  expressed  genes  and/or  accessible  chromatin  regions,
suggesting that chromatin context contributes to base editor-induced
OT  activity.

INDUCE-seq  links  cytosine  deamination  to  DSB  formation
The  formation  of  indels  at  on-  and  off-target  sites,  together  with
chromosomal  translocations  detected  by  CAST-seq  and  rhAmpSeq,
suggested that base editors can induce DSBs. To test this directly, we
performed  INDUCE-seq,  a  genome-wide  in  situ  method  for  DSB
detection47.  We  delivered  nCas9,  Cas9,  the  highly  active  base  editors
ABE8e and eCBE4, as well as tCBEd and CBEt1 into T cells together with
the  EMX1-targeted  gRNA.  Four  hours  after  delivery  of  the  Cas9
nuclease  mRNA,  we  detected  195  breaks  at  the  EMX1  target  site,  15
breaks  at  OT1  and  0–1  breaks  at  the  other  previously  confirmed  OT
sites (Fig. 4a). By contrast, eCBE4-edited cells showed 6 DSBs at EMX1
and  0–3  DSBs  across  the  19  previously  identified  OT  sites.  ABE8e-,
tCBEd-,  and  CBEt1-edited  cells  showed  fewer  DSBs  both  at  the  on-
target site and genome-wide. Eight hours after RNA delivery, INDUCE-
seq  revealed  a  marked  reduction  in  breaks  in  Cas9-edited  T  cells,
whereas  the  number  of  DSBs  increased  approximately  2-fold  in  all
CBE-edited samples (Fig. 4a). These data indicate that DSB formation
and/or  persistence  differ  between  Cas9  nuclease-  and  CBE-
edited  cells.

To  directly  capture  CBE-associated  deamination  events,  we
developed INDUCE-seq BE, an adaptation of INDUCE-seq designed to
nominate  CBE-edited  sites  by  enzymatically  converting  deaminated
cytosines into DNA breaks and capturing these in addition to DSBs. At
4 h after nucleofection, INDUCE-seq BE detected 61 breaks at the EMX1
target  site  in  eCBE4-edited  cells,  compared  with  8  and  28  breaks  in
tCBEd-  and  CBEt1-edited  samples,  respectively  (Fig.  4b).  This  repre-
sented a marked signal increase over conventional INDUCE-seq for all
three CBEs. INDUCE-seq BE also confirmed widespread eCBE4 activity
at  previously  validated  OT  sites,  with  12  of  19  sites  displaying  two  or
more  breaks,  compared  with  two  sites  in  CBEt1-edited  samples  and
one site in tCBEd-edited samples. At 8 h, INDUCE-seq BE detected 126
breaks at the EMX1 target site in eCBE4-edited samples and more than
10  breaks  each  at  10  confirmed  OT  sites  (Fig.  4b).  CBEt1-  and  tCBEd-
edited samples also showed increased on-target break counts, ranging
from 22 to 42 breaks. Among confirmed OT sites, however, only OT2,
the  sole  site  at  which  tCBEd  activity  was  confirmed  by  rhAmpSeq,
showed  increased  break  counts  in  tCBEd-edited  samples  (7  breaks;
Fig.  4b and  Supplementary  Data  5).  Thus,  INDUCE-seq  BE  sensitively
detects  CBE  activity  at  both  on-  and  off-target  sites  and  confirms  the
broader OT activity of eCBE4 compared with the TadA-derived CBEs.
We  next  asked  whether  INDUCE-seq  BE-nominated  sites  shared
sequence  features  with  OT  sites  identified  by  CAST-seq.  Similar  to
CAST-seq-nominated  sites,  INDUCE-seq  BE-nominated  putative  OT
sites  showed  limited  sequence  conservation  at  PAM-distal  positions
1–7 (Fig. 4c), indicating that both assays capture a relaxed PAM-distal
sequence  requirement  for  eCBE4  activity.

To determine where base editor-induced DSBs arise at nucleotide
resolution, we analyzed INDUCE-seq reads at the EMX1 target site and
CAST-seq  reads  spanning  junctions  between  EMX1  and  OT1–OT3  in
greater detail. Cas9-induced breaks clustered at the expected cut site,
and  Cas9-induced  translocations  typically  originated  at  the  nuclease

cut  site  with  minimal  end  resection  at  both  breakpoints.  In  eCBE4-
edited  cells,  by  contrast,  INDUCE-seq  detected  breaks  at  the  nicking
site  and  more  frequently  near  cytosines  within  the  target  region
(Fig.  4d and  Supplementary  Fig.  7a).  Consistently,  eCBE4-associated
translocation  junctions  preferentially  mapped  near  cytosines  within
the  editing  windows  at  both  on-  and  off-target  sites,  suggesting  that
DSBs  arise  in  part  from  processing  of  deaminated  bases  (Fig.  4e and
Supplementary  Fig.  7b).  INDUCE-seq  BE  break  patterns  further
revealed  editor-specific  differences  among  the  three  tested  CBEs.  In
eCBE4-edited  cells,  breaks  frequently  originated  near  position  11,
whereas breaks after tCBEd and CBEt1 editing predominantly mapped
near  the  cytosine  at  position  6,  which  was  converted  to  thymine  in
most  reads  (Supplementary  Fig.  8a,  b).  The  observed  patterns  are
consistent  with  editing  intermediates  at  positions  10  and  5,  respec-
tively, being converted to DSBs. Moreover, closer inspection of eCBE4
OT  sites  revealed  some  break  patterns  that  did  not  align  with  cyto-
sines on the non-target strand, but instead mapped to cytosines on the
target strand upstream of the protospacer (Supplementary Fig. 8c, d).
This  suggests  that,  where  accessible,  the  deaminase  can  act  not  only
on  the  intended  strand  but  also  on  the  opposite  strand,  consistent
with  G-to-A  conversions  observed  at  multiple  OT  sites  (Supplemen-
tary  Fig.  6a–c).

Finally,  we  asked  whether  breaks  detected  during  active  editing
predicted mutational outcomes observed several days later. Using the
eCBE4 INDUCE-seq BE dataset, we found that break counts correlated
strongly  with  both  indel  frequencies  and  base  substitution  fre-
quencies  measured  by  targeted  sequencing  (Supplementary  Fig.  8e,
f).  These  findings  support  the  ability  of  INDUCE-seq  BE  to  nominate
functionally  relevant  CBE  OT  sites.  Notably,  CAST-seq  and  INDUCE-
seq BE nominated largely distinct sets of potential OT sites, with only
10  overlapping  sites  (Supplementary  Fig.  8g).  This  limited  overlap
likely reflects the distinct biological endpoints and temporal windows
captured  by  the  two  assays.  Whereas  CAST-seq  nominates  OT  loci
involved  in  chromosomal  translocations,  INDUCE-seq  BE  nominates
sites  displaying  deamination-associated  break  signals.  Thus,  both
approaches  provide  complementary  views  of  CBE-induced  off-target
activity  and  genotoxicity.

In  summary,  these  data  provide  direct  cell-based  evidence  that
base  editors  can  induce  DSBs  at  on-  and  off-target  sites.  The  kinetics
and  genomic distribution of  these  breaks differed markedly  between
nuclease-  and  CBE-edited  cells.  Notably,  translocation  breakpoints  in
CBE-edited  cells  preferentially  aligned  with  deamination  sites  rather
than with the nicking site, supporting a model in which processing of
deaminated  bases  contributes  to  DSB  formation  and  chromosomal
rearrangements.

Base editing-induced off-target effects are cell type-dependent
To  determine  whether  base  editor-induced  genotoxicity  is  cell  type-
dependent, we edited the EMX1 and CCR5 loci with ABE8e, eCBE4 and
tCBEd  in  two  additional  clinically  relevant  human  cell  types:  CD34-
positive  hematopoietic  stem  and  progenitor  cells  (HSPCs)  and  pri-
mary  fibroblasts  (NuFF,  for  newborn  foreskin  fibroblasts).  On-target
editing  efficiencies  were  generally  high,  with  editing  patterns  similar
to those observed in T cells (Fig. 5a). As  in T cells, tCBEd  showed low
editing efficiency at the CCR5 locus, likely reflecting its narrow editing
window  (Supplementary  Fig.  9).

At  the  CCR5  locus,  ABE8e  and  tCBEd  induced  only  one  chromo-
somal  translocation,  detected  in  ABE8e-edited  NuFFs.  By  contrast,
CCR5-targeted  eCBE4  displayed  pronounced  genotoxicity  across  cell
types.  In  HSPCs,  this  condition  markedly  reduced  cell  viability,
necessitating  cell  harvest  after  48 h.  At  this  time  point,  CAST-seq
identified  87  OMTs  (Fig.  5b and  Supplementary  Data  3).  Comparison
of  the  CAST-seq-detected  translocation  landscapes  revealed  both
recurrent  and  cell  type-specific  events.  Thirty-one  translocation
events  were  detected  in  all  three  cell  types,  while  43  were  shared

Nature Communications |        (2026) 17:12239

6

Article

https://doi.org/10.1038/s41467-026-79558-7

Fig.  4  |  All  editors  induce  DSBs.  a,b Quantification  of  DSBs. Quantification  of
break  counts  detected  by INDUCE-seq  (a) or INDUCE-seq  BE  (b) within  the  EMX1
target  site and  the  indicated  confirmed  OT  sites  at  4  and  8 h  after  nucleofection.
Sites with break numbers higher than expected by random distribution are marked
(†).  ‘mock’,  electroporation  only.  The  graphs  are  based  on  three  technical  repli-
cates  derived from  a  single  experiment  performed  in  T  cells.  c  Consensus  OT
sequence  in  EMX1-edited T  cells.  Sequence logo  of  the  32  INDUCE-seq BE-nomi-
nated  sites  containing  at  least  one  break  position  with  a  recurrency  score  above
that  expected by  chance  in  eCBE4-edited  samples  4 h  post  editing. The  graph  is
based on three technical replicates derived from a single experiment performed in

T  cells.  Error  bars  indicate  the  estimated  uncertainty  in the  information-content
estimate  resulting  from  the  finite  number of  sequences.  d  Break  positions.  Com-
piled  number  of  breaks found  after  4 h and  8 h  by  INDUCE-seq. Shown  are  the
number of breaks at each position after editing with Cas9 or eCBE4. Protospacer is
highlighted in bold, PAM in bold and italic. The graphs are based on three technical
replicates derived from  a single  experiment performed in T  cells.  e  Translocation
junctions. Shown are the junctions between the target site in EMX1 and OT1 (HCN1)
in samples edited with Cas9 or eCBE4. Positions of the protospacers and PAMs are
indicated.

between  T  cells  and  HSPCs,  six  between  T  cells  and  NuFFs,  and  16
between  HSPCs  and  NuFFs  (Supplementary  Fig.  10a).  In  addition,
substantial numbers of translocation  events were unique to each cell
type,  indicating  that  the  chromosomal  rearrangement  landscape  is
strongly  influenced  by  cellular  context.  Several  recurrent  OMT-
associated  OT  sites  contained  a  high  number  of  mismatches,  includ-
ing OT66, which harbors six mismatches and was detected in all three
cell  types  (Fig.  3c and  Supplementary  Data  3).  At  the  EMX1  locus,
ABE8e  and  tCBEd  did  not  induce  OMTs  in  HSPCs  or  NuFFs,  whereas
eCBE4 induced three chromosomal rearrangements on chromosome
2  in  NuFFs  and  one  additional  OMT  involving  chromosome  15  in
HSPCs  (Fig.  5b and  Supplementary  Data  2).  Together,  these  findings
indicate that eCBE4-induced translocations include recurrent OT sites
but  show distinct  cell  type-specific patterns.

Subsequent rhAmpSeq analysis  of nominated  OT sites in  EMX1-
edited  cells  showed  that  the  overall  OT  site  spectrum  was  largely
conserved  across  T  cells,  HSPCs  and  NuFFs  (Fig.  5c and  Supple-
mentary  Data  5).  Of  the  30  OT  loci  analyzed,  24  showed  confirmed
OT activity in at least one cell type. Of these, 22 were confirmed in all
three  cell  types,  one  additional  site  was  shared  between  HSPCs  and
NuFFs,  and  one  was  detected  only  in  HSPCs.  Thus,  most  OT  sites
identified  in  T  cells  were  also  confirmed  in  the  other  two  cell  types,
indicating  that  OT  site  activity  was  primarily  determined  by  the
editor–gRNA  combination  rather  than  by  cell  type.  Despite  sub-
stantial  overlap  in  the  OT  profiles  across  tissues,  a  few  cell  type-
specific differences were observed. For example, OT4 showed up to

4%  ABE8e-mediated  editing  in  fibroblasts  but  no  detectable  editing
in HSPCs, whereas OT8 was edited by eCBE4 in HSPCs and NuFFs but
not  in  T  cells  (Fig.  5c and  Supplementary  Data  5).  By  contrast,  the
magnitude  and  outcome  of  OT  activity  differed  substantially
between  cell  types,  with  the  highest  OT  editing  frequencies  gen-
erally  observed  in  fibroblasts.

Consistent  with  these  quantitative  differences,  the  ratio  of
indels to base substitutions was comparable in T cells and HSPCs but
lower in fibroblasts (Supplementary Fig. 10b), likely reflecting higher
base substitution frequencies in NuFFs (Supplementary Data 5). This
coincided  with  reduced  expression  of  the  BER-initiating  enzyme
uracil-DNA  glycosylase
(Supplementary
Fig.  10c).  Conversely,  CAST-seq  hit  counts,  reflecting  translocation
events, positively correlated with the proportion of indel-containing
alleles  (r²  =  0.82;  Supplementary  Fig.  10d),  supporting  the  link
between  editor-induced  DSBs,  small  indels  and  large  chromosomal
rearrangements.

in  fibroblasts

(UNG)

Together, these data show that base editor-induced genotoxicity
is  primarily  shaped  by  the  deaminase  variant,  with  eCBE4  displaying
the broadest genotoxic profile across cell types. While the overall OT
site  spectrum  was  largely  conserved  between  T  cells,  HSPCs  and
fibroblasts,  OT  editing  frequencies,  repair  outcomes  (the  balance
between  base  substitutions  and  indels)  and  chromosomal  transloca-
tion  patterns  differed  between  cell  types.  Thus,  cellular  context
modulates  the  genotoxic  outcome  of  base  editing  beyond  OT  site
selection  alone.

Nature Communications |        (2026) 17:12239

7

01000000001001000000100010000200152100000210000100010001000010000000000001002000611041776410080212342001262612632518192151961210121391280200000000000100010420710000013000101100280300000000101200100220300012011001000000mock-4hmock-8hnCas9-4hnCas9-8heCBE4-4heCBE4-8htCBEd-4htCBEd-8hCBET1-4hCBET1-8hONOT1OT2OT3OT4OT5OT6OT7OT8OT9OT10OT12OT13OT15OT22OT23OT24OT27OT29OT30050100110000000001000001100000000000000101100200010000000011100000200001000020000110001951510000001000111101095721002101200220000141201001000002000010800010010100000010006113101100000210001110214322000613220000020100112000000101000600000000201022120012010000000100310100050120111002012313010mock-4hmock-8hnCas9-4hnCas9-8hCas9-4hCas9-8hABE8e-4hABE8e-8heCBE4-4heCBE4-8htCBEd-4htCBEd-8hCBET1-4hCBET1-8hONOT1OT2OT3OT4OT5OT6OT7OT8OT9OT10OT12OT13OT15OT22OT23OT24OT27OT29OT30050100150OT1(HCN1)Cas9a#DNA breaksINDUCE-seqd-200-1000100200Cas9strandstrand+-#DNA breaks-4-202468#DNAbreakseCBE4strandstrand+-e1234567891011121314151617181920eCBE4cPAM48484848484848h55472171161212193891792431364132372125736314848484848hINDUCE-seqBE#DNA breaksbEMX1EMX1OT1(HCN1)eCBE4EMX1Article

https://doi.org/10.1038/s41467-026-79558-7

Fig. 5 | Off-target effects in HSPCs, T cells, and fibroblasts. a On-target activity.
Targeted  amplicon sequencing  was  performed  to determine  the  proportion  of
indels  (dark  blue)  and  base  editing  (light  blue)  in  HSPCs,  T  cells,  and  fibroblasts
(NuFF). Graph is based on multiple biological replicates done in the indicated cell
type.  Data  are  presented  as  mean  values ± SD  (n = 3-6).  b  Chromosomal  rearran-
gements.  Circos  plots  show  on-target  aberrations  (green)  and  OMT  events  (red).

Cells  were  edited  with  ABE8e/eCBE4/tCBEd  at  EMX1  and  CCR5  target  sites.
c  Qualitative  and  quantitative  comparison  of  genome-wide OT  activity.  Multi-
Circos  plots  indicate  OT  mutagenesis  (indels  &  base  substitutions)  identified  in
ABE8e-,  eCBE4-,  and  tCBEd-edited  HSPCs,  T  cells,  and  NuFFs,  respectively.  Red
triangles indicate the respective positions of the EMX1 target locus. UT, untreated.
Source  data  including  exact  n  per sample  are  provided  as  a  Source  Data file.

BER  inhibition  reduces  CBE-associated  genotoxicity
Having observed extensive chromosomal rearrangements induced by
eCBE4 (Fig. 2), we next investigated the mechanisms underlying these
genotoxic  outcomes.  Indel  patterns  and  translocation  breakpoints
aligned  with  two  characteristic  features  of  CBE  activity:  the  nick
introduced  by  nCas9  and  cytosine  residues  within  reach  of  the  dea-
minase (Supplementary Figs. 2, 7, and 8). We therefore  hypothesized
that  incomplete  suppression  of  base  excision  repair  (BER)  by  the
uracil  glycosylase  inhibitor  (UGI)  domain  of  eCBE4  contributes  to
indel formation and, ultimately, chromosomal translocations. To test
this,  we  treated  EMX1-edited  T  cells  with  methoxyamine  (MX)  after
delivery of eCBE4 or ABE8e, the two hyperactive base editors with the
broadest  OT  activity  in  our  study.  MX  inhibits  BER  by  covalently
binding  aldehydes  at  apurinic/apyrimidinic  (AP)  sites,  thereby  pre-
venting  downstream  incision  of  the  DNA  backbone  by  AP  endonu-
clease  1  (APE1)48.

MX treatment had two main effects in eCBE4-edited T cells. First,
average  indel  formation  at  on-  and  off-target  sites  was  significantly
reduced  (35%)  compared  with  untreated  control  cells  (Fig.  6a).  Sec-
ond,  average  base  editing  increased  significantly  by  approximately
25%  (Fig.  6b).  Together,  these  changes  resulted  in  a  significant
increase  ( ~ 30%)  in  the  base  editing-to-indel  ratio  (Fig.  6c).  By  con-
trast, neither indel formation nor base editing was significantly altered
by MX treatment in ABE8e-edited cells (Fig. 6a-c). Consistent with the

reduction in indel formation, MX treatment also reduced the number
of translocation  events  detected  by rhAmpSeq/CRISPECTOR  analysis
(Supplementary  Data  6).

Together,  these  data  indicate  that  BER  contributes  to  CBE-
associated  indel  formation  and  chromosomal  translocations.  Addi-
tional inhibition of BER shifted the outcome of eCBE4 editing toward
base  substitution  and  away  from  indel  formation,  whereas  no  com-
parable  effect  was  observed  after  ABE editing.

Discussion
The  therapeutic  potential  of  base  editors  is  currently  being  explored
in  several  clinical  trials,  both  in  vivo  and  ex  vivo.  In  this  study,  we
systematically  evaluated  the  genotoxic  potential  of  a  diverse  set  of
widely  used  adenine  base  editors  (ABE8e,  ABE8.206,7)  and  cytosine
base  editors  (evoCDA1-BE4max,  AncBE4max,  TadCBEd  and  CBE-
T1.529,13,28,29)  across  clinically  relevant  human  cell  types,  including
T  cells,  HSPCs  and  fibroblasts.  Although  all  tested  editors  showed
efficient  on-target  editing  at  one  or  more  target  sites,  they  differed
substantially in their genotoxic profiles. ABE8e and, to a lesser extent,
ABE8.20  induced  widespread  off-target  base  substitutions,  whereas
the  hyperactive  CBE  evoCDA1-BE4max  induced  extensive  off-target
editing  that  was  frequently  associated  with  DSB  formation  and  chro-
mosomal  translocations.  In  contrast,  CBEs  with  attenuated  or  alter-
native  deaminase  domains  showed  markedly  reduced  off-target

Nature Communications |        (2026) 17:12239

8

EMX1EMX1020406080100= editingABE8ecNuFFT cellsHSPCeCBE4bEMX1ABE8eeCBE4tCBEdCCR5T cellsONOMTHSPCT cellsHSPCaHSPCT cellsEMX1NuFFNuFFEMX1CCR5modified alleles [%]EMX1CCR5modified alleles [%]EMX1CCR5modified alleles [%]NuFFtCBEd0204060801000204060801000204060801000204060801000204060801000510152025406080100IndelsBaseeditingindelsbase editing020020406080Article

https://doi.org/10.1038/s41467-026-79558-7

Fig.  6  |  BER  drives  indel  formation  by  CBEs.  a–c  BER  inhibition  alters  editing
outcome.  Indel  frequency  (a), base editing  (b) and  base  editing/indel ratios  (c)
observed  by targeted  amplicon sequencing  at on-  and  off-target sites  edited  with
either  ABE8e  or eCBE4  targeting  the  EMX1  locus.  Where indicated,  BER  was
inhibited  by  the  small  molecule  methoxyamine  (MX).  The  graph  is  based  on  a
single experiment performed in T cells with 8-31 sites being analyzed with regards
to  the  indicated  parameter.  Data  are  presented  as  mean  values  +/-SD.  d  Working
model of genotoxic side effects observed in this study. (1) ABE8e/ABE8.20 induce
base  substitutions  through deamination  and  single-strand  nicking. Replication  or
transcription at these sites can convert the ABE-induced single-strand break (SSB)
into  a  double-strand  break  (DSB),  prompting  different DNA  repair  mechanisms

that  can  lead  to  indels. (2)  AncBE4,  CBEt1,  and  tCBEd  exhibit  slow  deamination
kinetics  and  a  narrow  editing  window.  Inhibition  of  base  excision  repair  (BER)
pathway by UGI domains (green) prevents BER-induced nicks, thereby limiting DSB
formation  and  genotoxicity. (3)  The  hyperactive  eCBE4  causes  widespread  cyto-
sine deamination resulting in massive activation of the BER pathway, which cannot
be  entirely  suppressed  by  the  UGIs.  Incomplete  BER  inhibition  leads to  BER-
induced  nicks  that,  together  with  the  CBE-induced SSB,  are  converted  into  stag-
gered  DSBs,  potentially  inducing  chromosomal  translocations  between on-  and
off-target  sites.  Created  in  BioRender. Cornu,  T.  (2026)  https://BioRender.com/
qp7q2bi. Statistics: ns=not significant, *=p < 0.05, ***=p < 0.001, two-sided paired t-
test. Source  data  including  exact  n per  sample  are  provided  as  a  Source Data file.

activity and genotoxicity, indicating that base editor-associated safety
risks  are  strongly  editor-  and  deaminase-dependent.

Chromosomal  rearrangements  are  a  major  form  of  genomic
instability  and  can  have  deleterious  consequences,  particularly  in
hematopoietic  cells49.  Using  CAST-seq,  a  sensitive  method  for
detecting  gross  chromosomal  rearrangements21,26,44,45,50–54,  we  found
that  base  editors  can  induce  OT-mediated  chromosomal  transloca-
tions  but  also  large  deletions  and  inversions  at  on-target  loci.  Such
events are often missed by standard short-read amplicon sequencing,
which  primarily  captures  small  indels  and  base  substitutions54,55.
Although  Cas9 nuclease  induced the  highest  levels  of large  on-target
deletions and inversions, eCBE4 generated the broadest translocation
landscape  among  the  editors  tested.  In  line  with  recent  observations
in  a  mouse  model26,  eCBE4-associated  translocation  sites  were  more
numerous  than  those  detected  after  Cas9  editing  with  the  same

gRNAs,  whereas  Cas9  tended  to  generate  fewer  but  more  frequent
dominant OMTs. These findings indicate that the genotoxic profile of
hyperactive  CBEs  is qualitatively  distinct  from  that  of Cas9  nuclease.
A  key  implication  of  our  study  is  that  Cas9  nuclease  activity
cannot be used as a reliable surrogate to predict base editor off-target
activity. Several OT sites modified by ABEs or CBEs were not identified
by Cas9 nuclease activity using the same gRNAs. This was particularly
evident  for  eCBE4,  which  tolerated  extensive  sequence  divergence,
including  up  to  seven  mismatches  at  some  OT  sites.  Consistent  with
previous  reports56,57,  the  reduced  sequence  conservation  at  PAM-
distal positions suggests that transient or imperfect DNA binding may
be sufficient to permit deamination, even when the same site does not
support efficient Cas9 cleavage. Thus, base editor off-target activity is
not  simply  a  derivative  of  Cas9  nuclease  specificity,  but  reflects  the
combined  properties  of  DNA  binding,  nicking,  deaminase  activity,

Nature Communications |        (2026) 17:12239

9

02040608010002468a050100100150200nseCBE4ratiobaseediting/indelsABE8e-+-+MX24.428.525.236.8ABE8e-+MXeCBE4-+indels[%]ABE8e-+MXeCBE4-+baseediting[%]020406080100ns02468nsbcON-targetOFF-targetON-targetSSBDSBreplication/transcriptionindelsDNArepairDSBreplication/transcriptionindelsSSBON-target(1)d(2)(3)DSSBSSBOFF-targetArticle

https://doi.org/10.1038/s41467-026-79558-7

editing  window,  substrate  availability,  local  chromatin  context,  and
DNA  repair  response.  These  findings  underscore  the  need  for  base
editor-specific  prediction  tools  and  experimental  safety  assays.  The
data presented here could serve as a seed for the development of base
editor-specific  prediction  tools;  however,  more  data  and  in-depth
bioinformatic  assessment  will  be  required  to  reliably  forecast  off-
target  effects of  specific  editing  tools.

Our  data  further  support  a  mechanistic  model  in  which  CBE-
associated  genotoxicity  arises  from  the  convergence  of  cytosine
deamination, nickase activity, and  base excision repair.  CBEs convert
cytosines to uracils, which are canonical substrates for BER. Although
UGI  domains  are  designed  to  inhibit  uracil-DNA  glycosylase  activity,
our  data  suggest  that  this  inhibition  can  be  incomplete,  particularly
for  hyperactive  CBEs.  Under  these  conditions,  a  nick  introduced  by
the  Cas9  nickase  on  one  strand  may  coincide  with  BER-mediated
processing of a deaminated cytosine on the opposite strand, resulting
in  a  staggered  DSB  (Fig.  6d).  Consistent  with  this  model,  eCBE4-
associated  indels,  INDUCE-seq  breakpoints  and  translocation  junc-
tions  frequently  mapped  not  only  to  the  nicking  site  but  also  near
cytosines  within  the  editing  window  of  the  CBE.  Moreover,
methoxyamine-mediated inhibition of downstream BER reduced indel
formation  and  translocation  events while  increasing  base editing  fre-
quencies.  These  observations  indicate  that  BER  contributes  to  CBE-
associated  DSB formation  and  genotoxicity.

The  different  genotoxic  profiles  of  CBEs  and  ABEs  likely  reflect
fundamental  differences  in  the  cellular  processing  of  deaminated
cytosines  and  adenines.  Whereas  uracils  generated  by  CBEs  are  effi-
ciently recognized by BER, deaminated adenines are not known to be
processed  by  an  analogous  DNA  repair  pathway  in  human  cells.  This
may  explain  why  ABE8e  induced  widespread  off-target  base  sub-
stitutions but comparatively fewer DSB-associated outcomes, such as
indels  and  chromosomal  translocations.  The  rare  DSB-associated
events  observed  after  ABE  editing  may  instead  arise  from  nickase-
induced  single-strand  breaks  that  are  converted  into  DSBs  during
replication, transcription or repair (Fig. 6d)58–60. Importantly, ABE8.20
generally showed less off-target editing than ABE8e while maintaining
comparable  on-target  activity  at  most  target  sites,  highlighting  that
improved  editor  variants  can  reduce  genotoxic  liabilities.

The  comparison  of  different  CBE  variants  further  demonstrates
that  genotoxicity  can  be  mitigated  through  editor  engineering.
AncBE4max,  TadCBEd  and  CBE-T1.52  showed  substantially  fewer  off-
target  effects  and  chromosomal  rearrangements  than  eCBE4
(evoCDA1-BE4max),  while  retaining  efficient  on-target  editing  at
compatible  target  sites.  This  improved  safety  profile  may  reflect  nar-
rower  editing  windows,  reduced  processivity  or  altered  substrate
preferences9,13,28,29, which could limit the burden of deaminated bases
and thereby reduce the probability of BER-associated DSB formation.
Our findings should therefore not be interpreted as a general liability
of all CBEs, but rather as evidence that excessive or poorly constrained
deaminase  activity  can  increase  genotoxic  risk.  Conversely,  careful
tuning  of  deaminase  activity  provides  a  feasible  strategy  to  improve
the  therapeutic  safety  of  base  editing.

Cellular  context  also  influenced  base  editor-induced  genotoxi-
city.  Across  T  cells,  HSPCs  and  fibroblasts,  the  overall  OT  site  spec-
trum  was  largely  conserved,  suggesting  that  OT  site  selection  is
primarily  shaped  by  the  editor–gRNA  combination.  However,  OT
editing  frequencies,  the  balance  between  base  substitutions  and
indels, and chromosomal translocation patterns differed between cell
types. These differences may be influenced by chromatin accessibility,
transcriptional  activity,  cell  cycle  state  and  DNA  repair  pathway
activity.  Consistent  with  this  possibility,  many  confirmed  OT  sites
localized  to  expressed  genes  and/or  accessible  chromatin  regions,
and  the  lower  indel-to-base-substitution  ratio  observed  in  fibroblasts
coincided with reduced expression of the BER-initiating enzyme UNG.
Although  these  associations  do  not  establish  causality,  they  support

the notion that target-cell context modulates the genotoxic outcome
of  base editing  beyond  OT  site  selection  alone.

Our  study  also  highlights  the  importance  of  combining  com-
plementary  assays  for  base  editor  safety  assessment.  CAST-seq  is
highly  sensitive  for  detecting  chromosomal  rearrangements  and
translocation-competent  DSBs21,44,52,61–66,  but  it  is  less  suited  to
nominate OT sites of editors that primarily induce base substitutions
without frequent DSB formation, such as ABEs. Conversely, INDUCE-
seq  detects  DSBs  in  situ47,  whereas  INDUCE-seq  BE  captures  CBE
activity by converting deaminated  cytosines into detectable breaks.
The  limited  overlap  among  CAST-seq-,  INDUCE-seq-,  and  INDUCE-
seq  BE-nominated  sites  likely  reflects  the  distinct  biological  end-
points  and  temporal  windows  captured  by  these  assays.  Whereas
INDUCE-seq  provides  an  early  snapshot  of  DSB  formation  and
INDUCE-seq  BE  additionally  captures  deamination-associated  break
signals  at  4  and  8 h  after  editing,  CAST-seq  detects  chromosomal
translocations  arising  from  DNA  break  events  that  are  recovered
several days after editing. Thus, the expected biological relationship
between  deamination,  DNA  breakage,  and  translocation  formation
does not necessarily translate into a strict subset relationship among
the  sites  nominated  by  the  three  assays.  CAST-seq-nominated  sites
may  arise  from  rare  deamination  and  DNA  break  events  that  occur
outside  the  sampled  INDUCE-seq  time  points  or  remain  below  the
respective  nomination  thresholds.  Conversely,  many  early  events
detected  by  INDUCE-seq  or  INDUCE-seq  BE  may  subsequently  be
repaired  without  generating  a  persistent  mutation  or  chromosomal
translocation.  Although  assay-specific  false-positive  nominations
cannot  be  excluded  completely,  the  limited  overlap  may  also  indi-
cate that each assay captures only a subset of the broader off-target
landscape,  particularly  when  highly  promiscuous  base  editors  are
combined  with  low-specificity  gRNAs.  Together,  these  considera-
tions  indicate  that  CAST-seq,  INDUCE-seq,  and  INDUCE-seq  BE  pro-
vide  complementary  rather  than  directly  interchangeable  views  of
CBE-induced  genotoxicity.  Future  safety  assessment  should  there-
fore  not  rely  on  a  single  assay,  Cas9  nuclease  surrogates  or  in  silico
prediction  alone.  For  therapeutic  applications,  such  integrated
profiling  should  be  performed  in  the  clinically  relevant  target  cell
type  and  with  the  final  editor–gRNA  configuration.

Several  limitations  should  be  considered.  First,  our  analyses
focused  on  selected  editors,  four  target  loci  and  three  human  cell
types,  and  the  observed  genotoxic  profiles  may  not  generalize  to  all
editor–gRNA  combinations.  Second,  all  editors  were  delivered  as
mRNA together with synthetic gRNAs; alternative delivery modalities
that alter editor expression level or exposure time may influence both
efficacy  and  genotoxicity.  Third,  while  CAST-seq,  INDUCE-seq,
INDUCE-seq  BE  and  rhAmpSeq  provide  high  sensitivity  for  specific
classes of events, additional approaches such as CHANGE-seq BE30 or
long-read  sequencing45,53,54 may  reveal  further  rare  mutations  or
structural  variants.  Finally,  the  biological  consequences  of  individual
OT edits and chromosomal rearrangements remain difficult to predict
and  will  depend  on  the  affected  genomic  loci,  cell  type  and  selective
pressures  after  editing.

In  conclusion,  our  findings  show  that  base  editor-induced  gen-
otoxicity  is  shaped  by  the  deaminase  domain,  gRNA  sequence  and
cellular  context.  Hyperactive  base  editors  can  induce  off-target
editing  and  chromosomal  rearrangements  at  sites  that  are  not  pre-
dicted  by  Cas9  nuclease  activity,  whereas  optimized  editors  with
attenuated  deaminase  activity  markedly  reduce  these  risks.  These
results
target-cell-specific
safety  assessment  using  complementary  assays  that  capture
both  base  substitutions  and  DSB-associated  genomic  rearrange-
ments.  As  base  editing  continues  to  advance  toward  clinical  appli-
cation, continued innovation in both off-target detection and editor
design  will  be  essential  to  ensure  its  safe  and  effective  use  in
patients.

editor-,  gRNA-

argue

and

for

Nature Communications |        (2026) 17:12239

10

Article

https://doi.org/10.1038/s41467-026-79558-7

Methods
Inclusion  &  ethics  statement
This  study  involved  the  use  of  primary  cells  obtained  from  healthy
human  donors  and  included  analyses  of  human  genomic  data.  All
procedures were conducted in accordance with institutional, national,
and  ethical  guidelines  of  the  European  Union  (EU).  Ethical  approval
was obtained from the Ethics Committee of the University of Freiburg,
Germany (#EK22-10-05), and informed consent was obtained from all
blood  donors  prior  to  sample  collection.  Donor  age  and  sex/gender
information  was  not  available  to  the  investigators  and  was  therefore
not  considered  in  the  study  design  or  analysis.  Donors  were  not
recruited  specifically  for  this  study  and  received  no  study-specific
compensation.  Mobilized  peripheral  blood  and  fibroblasts  were
acquired  from  commercial  sources  (see  below).  Genomic  analyses
were  performed  in  compliance  with  the  Declaration  of  Helsinki  and
the  EU  General  Data  Protection  Regulation  (GDPR).  All  donor  data
were  pseudonymized  to  ensure  privacy  and  confidentiality.  No  vul-
nerable populations were involved, and all required ethical safeguards
were  strictly  followed.

Editing  of  primary  cells
T cells were isolated from peripheral blood and cultured essentially as
previously described44. Briefly, 1 x 106  cells were activated using 5 µl of
ImmunoCult™  Human  CD3/CD28/CD2  T  Cell  Activator  (Cat#  10970,
STEMCELL  Technologies,  Cologne,  Germany)  and  cultured  for  3-4
days  prior  to  nucleofection.  For  gene  editing,  1.7 pmol  of  mRNA
(coding for Cas9, D10A-Cas9 nickase, or base editors) and 100 pmol of
gRNA  (Biolegio  B.V.,  Nijmegen,  Netherlands)  were  transferred  to
1 x 106  cells  by  electroporation  using  the  P3  Primary  Cell  4D-Nucleo-
fector™  X  Kit  S  (Cat#V4XP-3032,  Lonza  AG,  Basel,  Switzerland)  on  a
Lonza 4D-Nucleofector™ with pulse code EO-115. After nucleofection,
cells  were  seeded  into  two  wells  of  a  U-shaped  96-well  plate
(Cat#353077, Corning, Inc., Corning, NY, USA), each filled with 200 µl
of  T  cell  medium.  Cells  were  harvested  after  48 h  to  extract  RNA  or
after  6-7  days  to  extract  genomic  DNA.

CD34-expressing HSPCs were isolated from mobilized peripheral
blood  (Charles  River  Laboratories,  Wilmington,  MA,  USA)  using  the
CD34 MicroBead Kit UltraPure (Cat# 130-100-453, Miltenyi Biotec B.V.
& Co. KG, Bergisch Gladbach, Germany) and stored in CryoStor® CS10
Cell  Freezing  Medium  in  liquid  nitrogen  (Cat#07930,  STEMCELL
Technologies,  Cologne,  Germany).  Prior  to  their  editing,  HSPCs  were
cultured  for  72 h  in  CellGenix®  GMP  SCGM  (Cat#20802-0500,  Cell-
Genix,  Freiburg,  Germany)  supplemented  with  recombinant  human
SCF (300 ng/ml, Cat#11343327), Flt3-L (300 ng/ml, Cat#11343307), IL-
3 (60 ng/ml, Cat#11340037) all purchased from ImmunoTools GmbH
(Friesoythe, Germany) and recombinant TPO (100 ng/ml, Cat#300-18,
PeproTech GmbH, Hamburg, Germany). 1 x 106 cells were edited using
3  pmol  of  editor-encoding  mRNA  and  100  pmol  of  gRNA  (Biolegio
B.V., Nijmegen, Netherlands) transferred using the P3 Primary Cell 4D-
Nucleofector™ X Kit S (Cat#V4XP-3032, Lonza AG, Basel, Switzerland)
on  a  Lonza  4D-Nucleofector™  with  pulse  code  CA-137.  After  nucleo-
fection,  cells  were  seeded
into  one  well  of  a  24-well  plate
(Cat#83.3922.500, Sarstedt AG & Co., Nümbrecht, Germany) pre-filled
with 1 ml medium lacking IL-3. Cells were harvested after 48 h (eCBE4
targeting CCR5) or 96 h (all other conditions) to extract genomic DNA.
Primary  newborn  foreskin  fibroblasts  (NuFFs;  Cat#GSC-3002,
GlobalStem, Gaithersburg, Maryland, U.S.) were cultured for five days
in DMEM (Cat#61965, Thermo Fisher Scientific, Freiburg im Breisgau,
Germany)  supplemented  with  10%  FBS  (Cat#FBS-HI-11A,  Capricorn
Scientific  GmbH,  Ebsdorfergrund,  Germany),  1%  sodium  pyruvate
(Cat#S8636,  Sigma-Aldrich/Merck  KGaA,  Darmstadt,  Germany)  and
1% P/S (Cat#P0781, Sigma-Aldrich/Merck KGaA, Darmstadt, Germany)
prior  to  nucleofection  using  the  P3  Primary  Cell  4D-Nucleofector™  X
Kit  S  (Cat#V4XP-3032,  Lonza  AG,  Basel,  Switzerland)  on  a  Lonza  4D-
Nucleofector™ with pulse code DT-130. 8 x 105  cells were edited using

1.7  pmol  of  mRNA  (coding  for  base  editors)  and  100  pmol  of  gRNA
(Biolegio B.V., Nijmegen, Netherlands). After nucleofection, cells were
seeded  into  a  10-cm  plate  (Cat#83.3902,  Sarstedt  AG  &  Co.,  Nüm-
brecht,  Germany)  with  10 ml  of  medium.  Cells  were  harvested  after
five  days  to  extract  genomic  DNA.

Inhibition  of  BER  post-editing
T  cells  were  edited  as  described  above.  Directly  after  nucleofection,
the 1x106  edited cells were equally split and cultured in standard T cell
medium  with  or  without  5 mM  methoxyamine  (Cat#226904,  Sigma-
Aldrich/Merck KGaA, Darmstadt, Germany). Cells were cultured in the
presence of 5 mM methoxyamine (MX) for 3 days before reducing the
concentration  to  2.5 mM.  On  day  4  post-nucleofection,  all  cells  were
washed  with  standard  medium  and  continued  to  be  cultured  in  the
absence  of  MX.  Cells  were  harvested  after  6  days  to  extract
genomic  DNA.

Expression  of  CDKN1A  (p21)
Total RNA was extracted 48 h post-nucleofection using Universal RNA
Kit  (Cat#E3598-02,  Roboklon  GmbH,  Berlin,  Germany)  or  RNeasy®
Micro Kit (Cat#74004, Qiagen N.V., Hilden, Germany). Total RNA was
reverse  transcribed  using  QuantiTect  Reverse  Transcription  Kit
(Cat#205314,  Qiagen  N.V.,  Hilden,  Germany).  ddPCR  was  performed
using QX200™ ddPCR™ EvaGreen Supermix (Cat#60137844, Bio-Rad
Laboratories  GmbH,  Feldenkirchen,  Germany)  using  primers  binding
to  CDKN1A  (p21)  or  HPRT1  (listed  in  Supplementary  Data  8).  The
number  of  CDKN1A  mRNA  copies  of treated  samples  was  normalized
to  HPRT1  mRNA  levels  and  indicated  relative  to  the  normalized
CDKN1A  mRNA  levels  of  mock-nucleofected  samples.

High-throughput  sequencing  (HTS)
HTS  libraries  of  target  sites  (primers  listed  in  Supplementary  Data  8)
were  generated  using  NEBNext®  Ultra™  II  DNA  Library  Prep  Kit  for
Illumina  (Cat#E7645L,  New  England  Biolabs  GmbH,  Frankfurt,  Ger-
many)  and  NEBNext®  Multiplex  Oligos  for  Illumina®  (Cat#E7600S,
New  England  Biolabs  GmbH,  Frankfurt,  Germany)  and  sequenced  on
an  Illumina  NovaSeq  6000  or  X  device  by  GeneWiz/Azenta  Life  Sci-
ences. The collected 2 × 150 bp paired-end reads were analyzed using
CRISPResso267.  The  proportion  of  indels  and  base  substitutions  are
reported  in  Supplementary  Data  5.

Multiplex  targeted  amplicon  sequencing  (rhAmpSeq)
IDT’s  rhAmpSeq  software  tool  was  used  for  design  of  primer  panels
(Supplementary  Data  8).  HTS  libraries  were  generated  using  the
rhAmpSeq  CRISPR  Library  Kit  (Cat#  10007317,  Integrated  DNA
Technologies,  Inc.,  Coralville,  Iowa,  USA)  and  then  sequenced  on  an
Illumina NovaSeq 6000 or X device by GeneWiz/Azenta Life Sciences.
The  collected  2×150 bp  paired-end  reads  were  analyzed  using
CRISPECTOR46 and  CRISPResso267.  First,  we  determined  the  fraction
of overall modified reads (indels and/or substitutions) within a ± 20 bp
window  (-w  20)  of  the  expected  cut  site.  Next,  we  evaluated  the
fraction  of  reads  carrying  indels  in  the  same  editing  window  by
ignoring  substitutions  (--ignore_substitutions).  To  determine  the
proportion of base substitutions, we subtracted the fraction of indel-
containing reads from all modified reads. Then, the background level
of substitutions introduced by sequencing errors (represented by the
substitution  level  observed  in  UT  samples)  was  subtracted  from  all
samples.  All  sites  with  >0.5%  of  modified  reads  above  background
were  considered  base  edited  (Supplementary  Data  5).  The  threshold
for  indels  was  set  to  0.2%.  Translocations  identified  by  CRISPECTOR
are  listed  in Supplementary  Data  6.

Production  of  mRNA
To  generate  a  linear  DNA  template  for  in  vitro  transcription  (IVT),  a
50 µl PCR reaction was performed using 0.02 U/µl of Q5® High-Fidelity

Nature Communications |        (2026) 17:12239

11

Article

https://doi.org/10.1038/s41467-026-79558-7

DNA  Polymerase  Hot  Start  (Cat#M0493L,  New  England  Biolabs
GmbH,  Frankfurt,  Germany),  Q5®  reaction  buffer,  Q5®  High  GC
Enhancer,  200 µM  of  dNTPs,  250 nM  forward  and  100 nM  reverse
primers (Supplementary Data 8) with 4 ng of plasmid DNA serving as
template. PCR program: 98 °C for 3 min, followed by 35 cycles of 10 s
at 98 °C, 30 s at 68 °C and 140 s at 72 °C, and 72 °C for 5 min. The PCR
product was purified using QIAquick PCR Purification Kit (Cat#28106,
Qiagen N.V., Hilden, Germany). IVT was performed using HiScribe® T7
High-Yield  RNA  Synthesis  Kit  (Cat#E2040S,  New  England  Biolabs
GmbH,  Frankfurt,  Germany).  A  20 µl  reaction  contained  T7  reaction
buffer,  10 mM  of  each  NTPs,  2 µl  T7  polymerase  mix,  0.5 µg  of  PCR
product  and  8.3 mM  of  CleanCap®  Reagent  AG  (Cat#N-7113,  TriLink
BioTechnologies Inc., San Diego, CA, USA). Incubation was performed
for  2 h  at  37 °C,  followed  by  DNase  I  treatment  for  15 min  at  37 °C.
Following  LiCl  precipitation  and  washing  of  the  mRNA  with  70%
ethanol, the RNA was air-dried and dissolved in 40 µl of nuclease-free
water (Cat#AM9937, Invitrogen/Life Technologies GmbH, Darmstadt,
Germany).

CAST-seq
CAST-seq  was performed  as  described  previously21 using  the  primers
listed  in  Supplementary  Data  8.  The  bioinformatic  analysis  was  per-
formed using an updated version of the original pipeline45. From each
sample,  three  CAST-seq  libraries  were  prepared  and  analyzed.  Short-
listed are sites identified  in two out  of three CAST-seq runs. Libraries
were sequenced on an Illumina NovaSeq 6000 or X device (2 × 150 bp
paired-end  reads)  by  GeneWiz/Azenta  Life  Sciences.  Circos  plots  dis-
play  OMTs  with  CAST-seq  alignment  scores  >10.  For  targeted
rhAmpSeq  validation,  sites  were  selected  based  on  CAST-seq  align-
ment score, seed-region complementarity, and CAST-seq hit count. In
brief, the panels included sites with high target-site similarity, defined
by (a) CAST-seq alignment scores >10 for EMX1 and FANCF, and >12 for
CCR5  (corresponding  to  sites  with  up  to  five  (or  four  for  CCR5)  mis-
matches and/or single-nucleotide DNA/RNA bulges), together with (b)
selected  lower-scoring  sites  that  showed  preserved  seed-region
complementarity,  and  (c)  high  CAST-seq  hit  counts  despite  low
alignment scores. Full inclusion criteria and site-level information are
provided  in  Supplementary  Data  1–4.

INDUCE-seq  and  INDUCE-seq  BE
INDUCE-seq  was  performed  as  described  previously47.  1.25 x 106  of
T cells were edited as described above. After a resting phase of 4 h and
8 h  post  nucleofection,  triplicates  of  4x105  T  cells  were  seeded  into
single wells of a PDL-coated 96-well plate (Cat# 356461, Corning, Inc.,
Corning,  NY,  USA).  INDUCE-seq  BE  is  performed  as  INDUCE-seq  but
with  the  addition  of  a  USER  enzyme  (Cat#M5505L,  New  England  Bio-
labs  GmbH,  Frankfurt,  Germany)  treatment  to  convert  deaminated
cytosines to breaks. Sequencing  of final libraries was performed on a
NextSeq  550  (Illumina).  Reads  were  processed  bioinformatically  as
previously  described,  mapping  reads  to  hg38.p14.  DNA  break  values
shown are the unnormalized number of DSBs in the indicated regions.
Lists  of  breaks  at  guide-homology  sites  from  INDUCE-seq  and
INDUCE-seq BE results are provided in Supplementary Data 9 and 10,
respectively.  Sites  nominated  by  INDUCE-seq  BE  are  listed  in  Supple-
mentary  Data  11.

Bespoke nomination of BE sites was performed using breakcount
BED files generated as previously described. Briefly, the BED files were
combined  across  timepoints,  followed  by  annotation  of  break  sites
with  in  silico  off-target  predictions  generated  by  Cas-OFFinder.  Sub-
sequently,  break  sites  were  merged  within  15 bp  (irrespective  of
strand)  to  define  broader  BE  event  regions  that  encompass  both  the
nickase and BE-associated breaks. Regions were nominated according
to the following conditions: (i) at least one individual break site within
the  event  region  must  have  a  recurrency  score  above  the  level  of
recurrency  expected  by  random,  (ii)  for  sites  lacking  sequence

homology, the break score for the entire region must be 2-fold greater
than the break score observed in the mock sample(s), and (iii) for sites
lacking sequence  homology, either at least two  individual  break sites
must have a recurrency score above random or at least one break site
must  have  a  recurrency  score  2-fold above  random.

Chromatin and transcription status at off-target sites and UNG
expression
Five  biological  replicates  of  publicly  available  RNA-seq  and
ATAC-seq  data  of  the  ENCODE  Project68 were  probed  for  gene
expression and chromatin accessibility in human activated T cells
at  82  verified  OT  sites  (Supplementary  Data  7).  A  gene  was  con-
sidered transcribed if at least three out of five RNA-seq replicates
reported  detectable  transcripts.  A  site  was  considered  accessible
if  at  least  three  out  of  five  ATAC-seq  replicates  displayed  sig-
nificant  (p < 0.05)  enrichment  within  the  OT  region  identified  by
CAST-seq.  For  the  analysis  of  UNG  expression,  fastq  reads  were
mapped  to  the  human  genome  hg38  using  STAR69 (version
2.7.10a)  and  then  assigned  to  genomic  features  using  feature
Counts70 (version  2.0.3).  Only  genes  with  at  least  three  counts  in
two  samples  were  used  for  normalization  with  DESeq271 (version
1.42.0).  The  datasets  used  to  assess  the  transcription  of  UNG  in
different  cell  types  are  listed  in  (Supplementary  Data  7).

Statistics  &  reproducibility
The  experiments  were  not  randomized.  Investigators  were  not  blin-
ded  to  allocation  during  experiments  and  outcome  assessment.
Where  indicated,  paired  or  unpaired  t-tests  were  performed  using
GraphPad  Prism  (versions  9.5.1.733  or  10.1.2(324))  on  the  indicated
number of distinct samples (n). Tests were two-sided unless explicitly
stated  otherwise  in  the  corresponding  figure  legend.  Error  bars
represent the standard deviation (SD). No statistical method was used
to  predetermine  sample  size.  No  data  were  excluded  from  the
analyses.

Reporting  summary
Further  information  on  research  design  is  available  in  the  Nature
Portfolio  Reporting Summary linked  to  this  article.

Data  availability
Data  generated  or  analyzed  during  this  study  are  included  in  this
article and its Supplementary Data files. Source data are provided with
this  paper.  Raw  data,  including  CAST-seq  and  HTS  data,  were  depos-
ited  in  the  Gene  Expression  Omnibus  repository  and  are  available
under  GEO  accession  number  GSE255316.  Source  data are  provided
with  this  paper.

Code  availability
The  bioinformatic  pipelines  used  for  CAST-seq  and  INDUCE-seq  ana-
lyses  are  publicly  available  at  https://github.com/AG-Boerries/CAST-
Seq and  https://gitlab.com/brokenstringbio/induce-seq/induce-seq-
manuscript,  respectively.  Additional  simple  scripts  used  for  data
extraction  and  visualization  in  this  study  are  available  at  https://
github.com/masako-kaufmann/ATAC_GeneExpression_Rhiel_et_al.

References
1.

Rees, H. A. & Liu, D. R. Base editing: precision chemistry on the
genome and transcriptome of living cells. Nat. Rev. Genet. 19,
770–788 (2018).
Landrum, M. J. et al. ClinVar: public archive of relationships among
sequence variation and human phenotype. Nucleic Acids Res. 42,
D980–D985 (2014).
Komor, A. C., Kim, Y. B., Packer, M. S., Zuris, J. A. & Liu, D. R. Pro-
grammable editing of a target base in genomic DNA without
double-stranded DNA cleavage. Nature 533, 420–424 (2016).

2.

3.

Nature Communications |        (2026) 17:12239

12

Article

https://doi.org/10.1038/s41467-026-79558-7

4. Nishida, K. et al. Targeted nucleotide editing using hybrid prokar-
yotic and vertebrate adaptive immune systems. Science 353,
aaf8729 (2016).

28. Neugebauer, M. E. et al. Evolution of an adenine base editor into a
small, efficient cytosine base editor with low off-target activity.
Nat. Biotechnol. 41, 673–685 (2023).

5. Gaudelli, N. M. et al. Programmable base editing of A*T to G*C in
genomic DNA without DNA cleavage. Nature 551, 464–471 (2017).

6. Richter, M. F. et al. Phage-assisted evolution of an adenine base
editor with improved Cas domain compatibility and activity. Nat.
Biotechnol. 38, 883–891 (2020).

8.

7. Gaudelli, N. M. et al. Directed evolution of adenine base editors
with increased activity and therapeutic application. Nat. Bio-
technol. 38, 892–900 (2020).
Komor, A. C. et al. Improved base excision repair inhibition and
bacteriophage Mu Gam protein yields C:G-to-T:A base editors with
higher efficiency and product purity. Sci. Adv. 3, eaao4774 (2017).
Thuronyi, B. W. et al. Continuous evolution of base editors with
expanded target compatibility and improved activity. Nat. Bio-
technol. 37, 1070–1079 (2019).

9.

10. Gehrke, J. M. et al. An APOBEC3A-Cas9 base editor with minimized

bystander and off-target activities. Nat. Biotechnol. 36, 977–982
(2018).

29. Lam, D. K. et al. Improved cytosine base editors generated from

TadA variants. Nat. Biotechnol. 41, 686–697 (2023).

30. Lazzarotto, C. R. et al. Sensitive and unbiased genome-wide pro-

filing of base-editor-induced off-target activity using CHANGE-seq-
BE. Nat. Biotechnol. 10, 02948-7 (2026).

31. Lei, Z. et al. Detect-seq reveals out-of-protospacer editing and

target-strand editing by cytosine base editors. Nat. Methods 18,
643–651 (2021).

32. Zhu, M. et al. Tracking-seq reveals the heterogeneity of off-target
effects in CRISPR-Cas9-mediated genome editing. Nat. Biotechnol.
43, 799–810 (2025).

33. Zuo, E. et al. Cytosine base editor generates substantial off-target
single-nucleotide variants in mouse embryos. Science 364,
289–292 (2019).

34. Grunewald, J. et al. Transcriptome-wide off-target RNA editing
induced by CRISPR-guided DNA base editors. Nature 569,
433–437 (2019).

11. Grunewald, J. et al. CRISPR DNA base editors with reduced RNA off-

35. Yuan, B. et al. Engineering of cytosine base editors with DNA

target and self-editing activities. Nat. Biotechnol. 37, 1041–1048
(2019).

damage minimization and editing scope diversification. Nucleic
Acids Res. 51, e105 (2023).

12. Zhou, C. et al. Off-target RNA mutation induced by DNA base

36. Tsai, S. Q. et al. CIRCLE-seq: a highly sensitive in vitro screen for

editing and its elimination by mutagenesis. Nature 571, 275–278
(2019).

genome-wide CRISPR-Cas9 nuclease off-targets. Nat. Methods 14,
607–614 (2017).

13. Koblan, L. W. et al. Improving cytidine and adenine base editors by
expression optimization and ancestral reconstruction. Nat. Bio-
technol. 36, 843–846 (2018).

37. Tsai, S. Q. et al. GUIDE-seq enables genome-wide profiling of off-
target cleavage by CRISPR-Cas nucleases. Nat. Biotechnol. 33,
187–197 (2015).

14. Wan, P. et al. In vivo base editing gene therapy for heterozygous
familial hypercholesterolemia: a phase 1 trial. Nat. Med 32,
1045–1051 (2026).

15. Gupta, A. O. et al. Base editing of HBG1 and HBG2 promoters for
sickle cell disease. N. Engl. J. Med. 394, 1824–1835 (2026).
16. Lai, Y. et al. Clinical application of base editing for treating beta-

thalassemia. Nature 653, 923–932 (2026).

17. Chiesa, R. et al. Base-edited CAR7 T cells for relapsed T-cell acute
lymphoblastic leukemia. N. Engl. J. Med. 389, 899–910 (2023).
18. Nahmad, A. D. et al. Frequent aneuploidy in primary human T cells
after CRISPR-Cas9 cleavage. Nat. Biotechnol. 40, 1807–1813
(2022).

19. Adikusuma, F. et al. Large deletions induced by Cas9 cleavage.

Nature 560, E8–E9 (2018).

20. Leibowitz, M. L. et al. Chromothripsis as an on-target consequence
of CRISPR-Cas9 genome editing. Nat. Genet. 53, 895–905 (2021).
21. Turchiano, G. et al. Quantitative evaluation of chromosomal rear-
rangements in gene-edited human stem cells by CAST-Seq. Cell
Stem Cell 28, 1136–1147 e1135 (2021).

22. Cullot, G. et al. CRISPR-Cas9 genome editing induces megabase-
scale chromosomal truncations. Nat. Commun. 10, 1136 (2019).

38. Kocher, T. et al. A non-viral and selection-free COL7A1 HDR
approach with improved safety profile for dystrophic epi-
dermolysis bullosa. Mol. Ther. Nucleic Acids 25, 237–250
(2021).

39. Doench, J. G. et al. Optimized sgRNA design to maximize activity
and minimize off-target effects of CRISPR-Cas9. Nat. Biotechnol.
34, 184–191 (2016).

40. Concordet, J. P. & Haeussler, M. CRISPOR: intuitive guide selection
for CRISPR/Cas9 genome editing experiments and screens.
Nucleic Acids Res. 46, W242–W245 (2018).

41. Qasim, W. et al. Molecular remission of infant B-ALL after infusion

of universal TALEN gene-edited CAR T cells. Sci. Transl. Med. 9,
eaaj2013 (2017).

42. Ran, F. A. et al. Double nicking by RNA-guided CRISPR Cas9 for

enhanced genome editing specificity. Cell 154, 1380–1389 (2013).
43. Lee, J. et al. Prime editing with genuine Cas9 nickases minimizes

unwanted indels. Nat. Commun. 14, 1786 (2023).

44. Rhiel, M. et al. T-CAST: An optimized CAST-Seq pipeline for TALEN

confirms superior safety and efficacy of obligate-heterodimeric
scaffolds. Front. Genome Ed. 5, 1130736 (2023).

45. Klermund, J. et al. On- and off-target effects of paired CRISPR-Cas

23. Fiumara, M. et al. Genotoxic effects of base and prime editing in

nickase in primary human cells. Mol. Ther. 32, 1298–1310 (2024).

human hematopoietic stem cells. Nat. Biotechnol. 42, 877–891
(2024).

24. Huang, M. E. et al. C-to-G editing generates double-strand breaks
causing deletion, transversion and translocation. Nat. Cell Biol. 26,
294–304 (2024).

25. Hwang, G. H. et al. Large DNA deletions occur during DNA repair at
20-fold lower frequency for base editors and prime editors than for
Cas9 nucleases. Nat. Biomed. Eng. 9, 79–92 (2025).

26. Lei, L. et al. Genotoxicity profiling reveals distinct platform-and cell
type-specific effects in therapeutic gene editing for genetic
hyperinflammation. Cell Stem Cell 33, 930–944.e5 (2026).
27. Kim, D. et al. Genome-wide target specificities of CRISPR RNA-

guided programmable deaminases. Nat. Biotechnol. 35, 475–480
(2017).

46. Amit, I. et al. CRISPECTOR provides accurate estimation of genome
editing translocation and off-target activity from comparative NGS
data. Nat. Commun. 12, 3042 (2021).

47. Dobbs, F. M. et al. Precision digital mapping of endogenous and
induced genomic DNA breaks by INDUCE-seq. Nat. Commun. 13,
3989 (2022).

48. Yudkina, A. V. & Zharkov, D. O. Miscoding and DNA polymerase
stalling by methoxyamine-adducted abasic sites. Chem. Res Tox-
icol. 35, 303–314 (2022).

49. Nussenzweig, A. & Nussenzweig, M. C. Origin of chromosomal
translocations in lymphoid cancer. Cell 141, 27–38 (2010).

50. Carusillo, A. et al. A novel Cas9 fusion protein promotes targeted
genome editing with reduced mutational burden in primary human
cells. Nucleic Acids Res. 51, 4660–4673 (2023).

Nature Communications |        (2026) 17:12239

13

Article

https://doi.org/10.1038/s41467-026-79558-7

51. Dettmer-Monaco, V. et al. Gene editing of hematopoietic stem
cells restores T-cell response in familial hemophagocytic lym-
phohistiocytosis. J. Allergy Clin. Immunol. 153, 243–255 e214
(2024).

52. Esposito, F. et al. Safe and effective liver-directed AAV-mediated
homology-independent targeted integration in mouse models of
inherited diseases. Cell Rep. Med. 5, 101619 (2024).

53. Ursch, L. T. et al. Modulation of TCR stimulation and pifithrin-alpha
improve the genomic safety profile of CRISPR-engineered human
T cells. Cell Rep. Med. 5, 101846 (2024).

54. Cullot, G. et al. Genome editing with the HDR-enhancing DNA-PKcs
inhibitor AZD7648 causes large-scale genomic alterations. Nat.
Biotechnol. 43, 1778–1782 (2025).

55. Aussel, C., Cathomen, T. & Fuster-Garcia, C. The hidden risks of
CRISPR/Cas: structural variations and genome integrity. Nat.
Commun. 16, 7208 (2025).

56. Wu, X. et al. Genome-wide binding of the CRISPR endonuclease

Cas9 in mammalian cells. Nat. Biotechnol. 32, 670–676 (2014).
57. Singh, D., Sternberg, S. H., Fei, J., Doudna, J. A. & Ha, T. Real-time
observation of DNA recognition and rejection by the RNA-guided
endonuclease Cas9. Nat. Commun. 7, 12778 (2016).

58. Cristini, A. et al. DNA-PK triggers histone ubiquitination and sig-

naling in response to DNA double-strand breaks produced during
the repair of transcription-blocking topoisomerase I lesions.
Nucleic Acids Res. 44, 1161–1178 (2016).

59. Serrano-Benitez, A. et al. Unrepaired base excision repair inter-

mediates in template DNA strands trigger replication fork collapse
and PARP inhibitor sensitivity. EMBO J. 42, e113190 (2023).
60. Pavani, R. et al. Structure and repair of replication-coupled DNA

breaks. Science 385, eado3867 (2024).

61. Torella, L. et al. Efficient and safe therapeutic use of paired Cas9-
nickases for primary hyperoxaluria type 1. EMBO Mol. Med. 16,
112–131 (2024).

62. Du, W. et al. Gene editing of CD3 epsilon to redirect regulatory
T cells for adoptive T cell transfer. Mol. Ther. 33, 997–1013
(2025).

63. Marquart, K. F. et al. Effective genome editing with an enhanced

ISDra2 TnpB system and deep learning-predicted omegaRNAs.
Nat. Methods 21, 2084–2093 (2024).

and the Lighthouse Core Facility, Medical Center–University of
Freiburg.

Author  contributions
T.C. and M.R. conceived the study. M.R., M.M.K., K.G., J.K., R.H.C.W.,
J.F.V.O., M.W., V.D.M., J.W., A.D., and C.F.G. performed experiments.
M.R., M.M.K., R.H.C.W., J.F.V.O., P.v.E., K.O.D., and G.A. analyzed and
curated data. M.R., R.H.C.W., K.O.D., and G.A. visualized data. P.v.E.,
G.A., M.B., and S.H.R. provided resources. T.C., T.I.C., M.B., C.M., G.A.,
and S.H.R. acquired funding. T.C., S.H.R., T.I.C., and M.B. supervised
experiments. T.C. served as project administrator. M.R. and T.C. wrote
the original draft of the manuscript. All authors revised the manuscript.

Funding
This work was supported by the European Union (Horizon Eur-
opean Innovation Council, X-PAND 101070950), the German
Research Foundation (Project-ID 499552394 – SFB 1597, project
A05; Project-ID 490721954 HEMOCURE), the German Federal
Ministry of Research, Technology and Space (editCCR5 01EK2205;
EkoEstMed 01ZZ2015; PM4Onco 01ZZ2322A), and the Open Access
Publication Fund of the University of Freiburg, Germany. The
Lighthouse Core Facility, which supported this work, is funded in
part by the Medical Faculty, University of Freiburg (Projects 2023/
A2-Fol; 2021/B3-Fol) and the German Research Foundation (Pro-
ject-ID 450392965). Open Access funding enabled and organized
by Projekt DEAL.

Competing  interests
TCa is a consultant for Aavigen, AstraZeneca, Excision BioTherapeutics,
and T-knife Therapeutics. CM is an advisor to CRISP-HR Therapeutics
and Lepton Pharmaceuticals. TCa, TIC, and CM have sponsored
research collaborations with Cimeio Therapeutics and Lepton Phar-
maceuticals, respectively. SHR and PvE are co-founders of Broken
String Biosciences and, with KOD and RHCW, employed by Broken
String Biosciences. SHR received Industry Research Funding from
Broken String Biosciences, which supported RHCW and KOD’s pre-
vious positions. TCa, MB and GA are inventors of CAST-seq
(US11319580B2). All other authors declare no competing interests.

64. Apaydin, D. C. et al. Lipid nanoparticle-based non-viral in situ gene
editing of congenital ichthyosis-causing mutations in human skin
models. Cell Stem Cell 33, 233–252 e212 (2026).

65. Papaioannou, N. Y. et al. Functional correction and genome

Additional  information
Supplementary information The online version contains
supplementary material available at https://doi.org/10.1038/s41467-
026-79558-7.

integrity with duplex base editing of beta-thalassemic hemato-
poietic stem cells. Genome Biol. 27, 67 (2026).

66. White, N. et al. DNA-PKcs inhibitor AZD7648 reveals sgRNA cross-

contaminants and enhanced sensitivity of genome engineering
off-target activity in HSPCs. Nucleic Acids Res. 54, gkag318 (2026).
67. Clement, K. et al. CRISPResso2 provides accurate and rapid genome
editing sequence analysis. Nat. Biotechnol. 37, 224–226 (2019).
68. Consortium, E. P. An integrated encyclopedia of DNA elements in

the human genome. Nature 489, 57–74 (2012).

69. Dobin, A. et al. STAR: ultrafast universal RNA-seq aligner. Bioin-

formatics 29, 15–21 (2013).

70. Liao, Y., Smyth, G. K. & Shi, W. featureCounts: an efficient general

purpose program for assigning sequence reads to genomic fea-
tures. Bioinformatics 30, 923–930 (2014).

71. Love, M. I., Huber, W. & Anders, S. Moderated estimation of fold
change and dispersion for RNA-seq data with DESeq2. Genome
Biol. 15, 550 (2014).

Acknowledgements
We thank the members of our laboratories for productive discussions
and suggestions, the Blood Donation Center, Medical
Center–University of Freiburg, for providing LRS chambers, and M. Selle

Correspondence and requests for materials should be addressed to
Toni Cathomen.

Peer review information Nature Communications thanks Francisco
Sánchez-Rivera and the other, anonymous, reviewer(s) for their
contribution to the peer review of this work. A peer review file is
available.

Reprints and permissions information is available at
http://www.nature.com/reprints

Publisher’s note Springer Nature remains neutral with regard to
jurisdictional claims in published maps and institutional affiliations.-
Declaration of generative AI and AI-assisted technologies During the
preparation of this manuscript, the authors used DeepL, ChatGPT and
Claude Sonnet to improve readability. ChatGPT was used to assist in
writing of code to extract RNA-seq and ATAC-seq data from OTs.
Claude Sonnet was used to produce UpSet plots for data visualization.
All suggestions and output files from these tools were reviewed by the
authors, and the authors take full responsibility for the content of this
publication.

Nature Communications |        (2026) 17:12239

14

Article

https://doi.org/10.1038/s41467-026-79558-7

Open Access This article is licensed under a Creative Commons
Attribution 4.0 International License, which permits use, sharing,
adaptation, distribution and reproduction in any medium or format, as
long as you give appropriate credit to the original author(s) and the
source, provide a link to the Creative Commons licence, and indicate if
changes were made. The images or other third party material in this
article are included in the article’s Creative Commons licence, unless
indicated otherwise in a credit line to the material. If material is not
included in the article’s Creative Commons licence and your intended
use is not permitted by statutory regulation or exceeds the permitted
use, you will need to obtain permission directly from the copyright
holder. To view a copy of this licence, visit http://
creativecommons.org/licenses/by/4.0/.

© The Author(s) 2026

1Institute for Transfusion Medicine and Gene Therapy, Medical Center – University of Freiburg, Freiburg, Germany. 2Center for Chronic Immunodeficiency
(CCI), Medical Center – University of Freiburg, Freiburg, Germany. 3Ph.D. Program, Faculty of Biology, University of Freiburg, Freiburg, Germany. 4Broken
String Biosciences Ltd, Suite 8, Sidney Sussex Building, Chesterford Research Park, Little Chesterford, Saffron Walden, UK. 5Division of Cancer & Genetics
School of Medicine, Cardiff University; Heath Park, Cardiff, UK. 6Institute of Medical Bioinformatics and Systems Medicine, Medical Center – University of
Freiburg, Freiburg, Germany. 7Faculty of Medicine – University of Freiburg, Freiburg, Germany. 8German Cancer Consortium (DKTK), Partner site Freiburg, a
partnership between DKFZ and Medical Center - University of Freiburg, Freiburg, Germany. 9Present address: Roswell Park Comprehensive Cancer Center,
Buffalo, NY, USA.x 10These authors contributed equally: Masako M. Kaufmann, Kerstin Geiger.

e-mail: toni.cathomen@uniklinik-freiburg.de

Nature Communications |        (2026) 17:12239

15

