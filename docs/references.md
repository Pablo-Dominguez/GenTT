# References

Annotated, grouped by role. DOIs are given where verified against the publisher record;
entries without a DOI are standard references in the field that were not re-verified for this
document — check them before citing in a publication.

## Directly used by this repository

**Rappos, E., Thiémard, E., Robert, S., Hêche, J.-F. (2022).** *A mixed-integer programming
approach for solving university course timetabling problems.* Journal of Scheduling 25,
391–404. [doi:10.1007/s10951-021-00715-5](https://doi.org/10.1007/s10951-021-00715-5) —
open access.
The reference design for this project's next step: an MIP for the full ITC2019 problem with
variable-reduction tricks, embedded in a two-stage scheme — a first MIP stage to reach
feasibility, then a local search that repeatedly re-optimises a sub-MIP over a freed
neighbourhood of classes. Placed second at ITC2019. The authors report where it breaks:
instances with tens of thousands of students, and the need to group students. Read it before
implementing [docs/04 §4.7](../docs/04-ga-approach.md) (fix-and-optimise) and milestone M4.

**Müller, T., Rudová, H., Müllerová, Z. (2024).** *Real-world university course timetabling at
the International Timetabling Competition 2019.* Journal of Scheduling 28(2), 247–267.
[doi:10.1007/s10951-023-00801-w](https://doi.org/10.1007/s10951-023-00801-w).
The definitive description of the ITC2019 problem format, the dataset, the scoring, and the
best-known solutions. Everything about constraints and penalties in
[docs/01](../docs/01-the-problem.md) is a summary of this material; use it for authoritative
detail and for the numbers a solver should be compared against.

**ITC 2019 — International Timetabling Competition.** <https://www.itc2019.org/>.
Competition site: problem format, DTD, instance sets and results. The XML in
`ETL/agh-fis-spr17.xml` validates against the format described here.

## Foundations of timetabling

**de Werra, D. (1985).** *An introduction to timetabling.* European Journal of Operational
Research 19(2), 151–162.
The classical formal treatment: timetabling as graph colouring, the distinction between
class–teacher and class–room models, and why feasibility alone is a hard problem.

**Even, S., Itai, A., Shamir, A. (1976).** *On the complexity of timetable and multicommodity
flow problems.* SIAM Journal on Computing 5(4), 691–703.
Source of the NP-completeness results quoted in [docs/01 §1.1](../docs/01-the-problem.md).

**Schaerf, A. (1999).** *A survey of automated timetabling.* Artificial Intelligence Review 13,
87–127.
The survey to read first: taxonomy of the problem, of the constraints, and of the solution
methods (graph-based, local search, evolutionary, constraint programming).

**Burke, E. K., Petrovic, S. (2002).** *Recent research directions in automated timetabling.*
European Journal of Operational Research 140(2), 266–280.
Positions metaheuristics and hyper-heuristics against exact methods; useful framing for why
this project moved from model 0 to a GA.

## Metaheuristics and genetic algorithms for timetabling

**Lewis, R. (2008).** *A survey of metaheuristic-based techniques for university timetabling
problems.* OR Spectrum 30(1), 167–190.
The most directly relevant survey for [docs/04](../docs/04-ga-approach.md): neighbourhood
structures, penalty handling, and the empirical case for swap-style moves that preserve
occupancy.

**Colorni, A., Dorigo, M., Maniezzo, V. (1991).** *Genetic algorithms and highly constrained
problems: the time-table case.* In: Parallel Problem Solving from Nature (PPSN I), LNCS 496,
55–59.
The original demonstration that a GA with a repair/penalty hybrid can build lecture
timetables; the ancestor of the encoding proposed here.

**Babaei, H., Karimpour, J., Hadidi, A. (2015).** *A survey of approaches for university
course timetabling problem.* Computers & Industrial Engineering 86, 43–59.
Broad, recent-ish survey including constraint taxonomies and hybrid methods.

**Alkan, A., Özcan, E. (2003).** *Memetic algorithms for timetabling.* In: Proceedings of the
Congress on Evolutionary Computation (CEC 2003).
Evidence that a GA plus local improvement (the "memetic" pattern of Algorithm 7) beats a plain
GA on this problem — the same reason this design ends with fix-and-optimise.

## Integer programming for timetabling

**Boland, N., Hughes, B. D., Merlot, L. T. G., Stuckey, P. J. (2008).** *New integer linear
programming approaches for course timetabling.* Computers & Operations Research 35(7),
2209–2233.
Careful ILP formulations for timetabling with a discussion of why naive variable sets explode;
the closest classical companion to model 0's analysis in
[docs/03 §3.4](../docs/03-milp-model0.md).

**Bonutti, A., De Cesco, F., Di Gaspero, L., Schaerf, A. (2012).** *Benchmarking
curriculum-based course timetabling: formulations, solvers and methods.* European Journal of
Operational Research 218(2), 353–366.
Comparison of exact formulations against metaheuristics on a shared benchmark — the template
for milestone M5.

**Fonseca, G. H. G., Santos, H. G., Carrano, E. G., Stidsen, T. J. R. (2016).** *Integer
programming techniques for educational timetabling.* European Journal of Operational
Research 258(1), 28–39.
Decomposition and variable-fixing techniques that make ILP viable at realistic sizes; the
bridge between model 0 and the matheuristic of milestone M4.

## How to cite this repository

See [`CITATION.cff`](../CITATION.cff). If you build on the design in
[docs/04](../docs/04-ga-approach.md), please cite the two papers above as well — the approach
is theirs before it is ours.
