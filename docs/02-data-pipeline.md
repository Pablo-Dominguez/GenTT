# 2. Data pipeline: from ITC2019 XML to a modelling instance

The pipeline has two stages, both in [`ETL/`](../ETL):

```
agh-fis-spr17.xml  ──parse_problem_instance()──▶  Problem  ──transform_problem_instance()──▶  Schedule
   (15 MB XML)          (ETL/problem.py)            (object graph)      (ETL/etl.py)        (model input)
```

Stage 1 is a faithful, structure-preserving parse: nothing is interpreted, everything the
format declares gets a Python object. Stage 2 is a *modelling decision*: it collapses that
rich structure onto the reduced sets that model 0 needs. Keeping the two stages apart is what
allows later models (the genetic algorithm of [04](04-ga-approach.md), the matheuristic of
[05](05-roadmap.md)) to reuse stage 1 unchanged.

## 2.1 Stage 1 — parsing the instance

`ETL.problem.parse_problem_instance(path)` walks the XML once with
`xml.etree.ElementTree` and returns a `Problem`:

| Parsed object | Attributes | Children |
| --- | --- | --- |
| `Optimization` | `time_weight`, `room_weight`, `distribution_weight`, `student_weight` | — |
| `Room` | `room_id`, `capacity` | `travel_times{room→slots}`, `unavailable_times[]` |
| `Course` | `course_id` | `configs[]` |
| `Config` | `config_id` | `subparts[]` |
| `Subpart` | `subpart_id` | `classes{id→Class}` |
| `Class` | `id`, `limit`, `parent?` | `available_slots[]` (`TimeSlot`), `candidate_rooms{}` (`Room`) |
| `Student` | `student_id` | `courses[]` (requested course ids) |
| `Problem` | `name`, `nr_days`, `nr_weeks`, `slots_per_day` | `rooms[]`, `courses[]`, `students[]`, `optimization` |

```text
Algorithm 1 — parse_problem_instance(xml_path) → Problem
  root ← XML.parse(xml_path).root
  optim ← Optimization(time, room, distribution, student) from root/optimization
  rooms ← [ Room(id, capacity,
                 travel_times = {(room, value)} from <travel>,
                 unavailable  = [(days, start, length, weeks)] from <unavailable>) ]
  for each <course>:
      for each <config>:                      # alternative realisations of the course
          for each <subpart>:                 # group of classes that coexist
              for each <class>:               # the schedulable unit, has a student limit
                  allocate Class(id, limit, parent?)
                  for each <room>:  class.add_room(Room(id))
                  for each <time>:  class.add_slot(TimeSlot(days, start, length, weeks))
  students ← [ Student(id, requested courses) ]
  return Problem(name, nr_days, nr_weeks, slots_per_day, optim, rooms, courses, students)
```

What the parser deliberately does **not** do: interpret `<distributions>`, expand `<config>`
alternatives, or validate against the DTD. Both omissions are listed in
[06-limitations](06-limitations.md) and are the first item of the roadmap.

## 2.2 Stage 2 — collapsing onto the model's sets

`ETL.etl.transform_problem_instance(path, seed)` returns `(Schedule, Problem)`. Its job is to
answer three questions: *how many instructors?*, *how many timeslots?* and *which sections?*

```text
Algorithm 2 — transform_problem_instance(xml_path, seed) → (Schedule, Problem)
  random.seed(seed); np.random.seed(seed)
  P ← parse_problem_instance(xml_path)

  # (a) sections: flatten course → config → subpart → class into one list per course
  L_c ← |classes of course c|                     for every course c          # Σ L_c = 1239
  sections ← [ Section(index = i, course = c)  for c, i in L_c ]

  # (b) instructors: staff the total teaching load with a random stress factor
  ρ ← round( U(1.05, 1.25), 4 )                    # faculty stress ratio
  credits ← ρ · Σ_{l ∈ sections} λ_l               # λ_l = credit units of l's course (3 or 5)
  J ← ⌈credits / σ_max⌉ + 1                        # σ_max = 9 units per instructor

  # (c) timeslots: one classroom per room, as many slots as that room can fit
  K_r ← count_slots(room = r, slots_per_day = P.slots_per_day)   for every room r
  return Schedule(j_instructors = J, k_timeslots = [K_r], raw_sections = sections)
```

Three derivations are worth spelling out, because they are where the modelling opinions
live.

**(a) Sections.** A course's configs/subparts are flattened into an unordered list of classes;
each class becomes one `Section` whose identity is `(course, index)`. Alternative configs are
therefore treated as if they coexisted — harmless for `agh-fis-spr17` (one config per course),
wrong in general.

**(b) Instructors.** The instance never says how many teachers exist, so staffing is *synthetic*:
take the real teaching load (`Σ` credit units of all sections), inflate it by a random factor
in [1.05, 1.25] to model slack, and divide by the maximum load per instructor (9 units). The
`+1` accounts for rounding. Consequences: the instructor count is a modelled quantity, not
data; and because the factor is random with a fixed seed, the instance is reproducible — but
its meaning is a "what if we had this many teachers" experiment.

**(c) Timeslots.** `count_slots` measures how many one-hour blocks fit into the *least*
obstructed day of a room:

```python
n_slots = [(slots_per_day - Σ {length of unavailable blocks on day d}) // 12 for d in range(7)]
count_slots = max(n_slots)        # 12 fifteen-minute slots = 1 hour
```

so a room's capacity is expressed in hours, and the flattened `Schedule.timeslots` is the
multiset of `(classroom, index)` pairs — 1 005 of them for the bundled instance, against
1 239 sections that need a slot. The prototype resolves that overflow by trimming the section
set to `⌊0.8 · K⌋ = 804` ([03](03-milp-model0.md) explains why that makes model 0 infeasible
on the real instance).

## 2.3 The resulting domain model

`custom_schedule` (installable: `pip install ./custom_schedule`) holds the classes shared by
the ETL, the exact model and the GA draft:

| Class | Fields | Note |
| --- | --- | --- |
| [`Schedule`](../custom_schedule/custom_schedule/schedule.py) | `instructors[]`, `classrooms[]`, `timeslots[]`, `courses[]`, `sections[]`, `seed`, `uuid` | the instance container; seeds `random` and mints a deterministic-looking uuid |
| `Instructor` | `instructor_id`, `max_units = 9` | full-time/part-time distinction is *not* modelled |
| `Classroom` | `classroom_id`, `equipment`, `room_type`, `size` | last three unused; capacity is not carried over from `Room` |
| `TimeSlot` | `classroom`, `timeslot_id = f"{classroom_id}_{index}"` | a room–slot pair |
| `Course` | `course_id`, `credit_units ∈ {3, 5}` | sampled with weights 7:3 when not given |
| `Section` | `course`, `section_id = f"{course_id}_{index}"` | one class to be scheduled |

Because a `TimeSlot` already names a classroom, the assignment decision of model 0 is: *which
instructor teaches which section in which room–slot pair* — a triple that the genetic
algorithm of [04](04-ga-approach.md) keeps, since a search operator that only ever produces
valid triples is much cheaper than repairing room clashes afterwards.

## 2.4 Instance sizes, measured

`python scripts/describe_instance.py ETL/agh-fis-spr17.xml` reproduces these numbers:

| Stage-1 quantity | Value | Stage-2 quantity | Value |
| --- | --- | --- | --- |
| rooms | 80 | instructors `J` | 569 |
| courses / configs / subparts | 340 / 340 / 665 | timeslots `K` | 1 005 |
| classes (sections) | 1 239 | sections `L` | 1 239 → trimmed 804 |
| students / requests | 1 641 / 13 415 | binary variables `J·K·L` | 459 763 380 |

---

Previous: [01 — the problem](01-the-problem.md) · Next: [03 — model 0 (MILP)](03-milp-model0.md) · Back to [README](../README.md)
